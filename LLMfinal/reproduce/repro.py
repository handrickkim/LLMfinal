#!/usr/bin/env python3
"""Submission reproduction runner (LLMfinal). The research code under project/ is left unchanged;
this runner copies it into a separate WORK directory so new outputs never overwrite the stored results.

Steps (run from LLMfinal/):
  fetch       --release DL [--groups G,...]   download the GitHub Release assets (no login) and check each against
                                              reproduce/RELEASE_SHA256SUMS.txt (the SHA list kept in git)          (CPU)
  restore     --release DL --data DATA [--password-file F]
                                              decrypt *.enc parts (AES-256-CBC, PBKDF2-SHA256 600k; password asked
                                              if no file), check every plaintext part SHA-256, extract, verify every member
  verify-data --data DATA                     clip hashes, label schema, split overlap, JSONL hashes          (CPU)
  setup       --data DATA --work WORK [--adapters released|r1-only|none]
                                              WORK/experiments = copy of project/experiments + data, protocol,
                                              sealed labels (read-only), B/logs, empty testB/valB result dirs   (CPU)
  frames      --work WORK [--split train,val,test] [--limit N] [--compare DATA]
                                              frame extraction with the research rule -> frame manifests;
                                              --compare checks PNG hashes against the research manifests       (CPU)
  train       --work WORK [--dry-run]         QLoRA B_s42, 2 epochs, seed 42                                   (GPU)
  infer-test  --work WORK [--systems S] [--dry-run]  test-B 380, default B_s42/epoch2,r1/epoch2 (once, guard) (GPU)
  infer-valB  --work WORK [--systems S] [--dry-run]  val-B 680                                                        (GPU)
  evaluate    --pred FILE [--pred FILE2]      Macro-F1 / accuracy / all-5 (+ McNemar for two files)            (CPU)
  commentary  --pred FILE [--n 5]             Korean commentary with the frozen v2 P0 generator                (CPU)
  serve-config --work WORK --out CFG [--mock] config for project/inference-web-20261201/infer_server.py
"""
import argparse, getpass, hashlib, json, math, os, shutil, stat, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent                                   # LLMfinal/
PX = R / 'project/experiments'
AREL = 'experiments/addl-research-20261201'
Q1REL = 'experiments/tennisvl-qlora-20261128'
K = ('server', 'shot_count', 'last_shot', 'end_phase', 'point_winner')
ALLOWED = {'server': {'위쪽', '아래쪽'}, 'point_winner': {'위쪽', '아래쪽'}, 'end_phase': None, 'last_shot': None}
GROUPS = ('clips_final', 'clips_extra', 'adapters', 'media_other', 'research_tree')
RELEASE_URL = 'https://github.com/handrickkim/LLMfinal/releases/download/v1-submission/'
SUMS = HERE / 'RELEASE_SHA256SUMS.txt'            # SHA-256 of every Release asset, committed in git (tamper anchor)
OPENSSL_DEC = ['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-iter', '600000', '-md', 'sha256', '-pass', 'stdin']
# research files the runner needs from the private research tree (path relative to tennis-commentary/)
NEED = {'B/data/train.jsonl': 'train_B_6442', 'protocol/val_B.jsonl': 'val_B_680', 'protocol/sealed/test_B_labels.jsonl': 'test_B_380'}
IDS_SHA = {'protocol/test_B_ids.jsonl': 'c97aba245fd48d3899622a6453cfd76fe3ce0973fe3e96c569702b20f5ba6a46'}


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()


def rd(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]


def say(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg, flush=True)
    return bool(ok)


# ---------------------------------------------------------------- restore
_PW = None


def password(a):
    global _PW
    if _PW is None:
        _PW = Path(a.password_file).read_text(encoding='utf-8').strip() if a.password_file else getpass.getpass('decryption password: ')
    return _PW


def stream_part(p, out, a):
    """Write part p (or p.enc decrypted) to out; return SHA-256 of the plaintext."""
    h = hashlib.sha256()
    if p.exists():
        src = open(p, 'rb'); proc = None
    else:
        proc = subprocess.Popen(OPENSSL_DEC + ['-in', str(p) + '.enc'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        proc.stdin.write((password(a) + '\n').encode()); proc.stdin.close(); src = proc.stdout
    for b in iter(lambda: src.read(1 << 22), b''):
        h.update(b); out.write(b)
    src.close()
    if proc and proc.wait() != 0:
        return 'decrypt-failed (wrong password or damaged file)'
    return h.hexdigest()


def fetch_one(dl, h, n):
    p = dl / n
    if p.exists() and sha_file(p) == h:
        return True, 'already present'
    for t in range(1, 5):
        try:
            with urllib.request.urlopen(RELEASE_URL + urllib.request.quote(n), timeout=120) as r, open(str(p) + '.tmp', 'wb') as f:
                shutil.copyfileobj(r, f, 1 << 22)
            if sha_file(str(p) + '.tmp') == h:
                os.replace(str(p) + '.tmp', p)
                return True, 'downloaded'
            print(f'  SHA-256 mismatch, retry {t}/4 {n}', flush=True)
        except OSError as e:
            print(f'  retry {t}/4 {n}: {e}', flush=True)
        time.sleep(10 * t)
    return False, 'failed'


def cmd_fetch(a):
    from concurrent.futures import ThreadPoolExecutor
    dl = Path(a.release); dl.mkdir(parents=True, exist_ok=True)
    rows = [l.split(None, 1) for l in SUMS.read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')]
    groups = a.groups.split(',') if a.groups else None
    want = [(h, n.strip()) for h, n in rows if groups is None or any(n.strip().startswith(g + '.') for g in groups) or n.split('.')[0] not in GROUPS]
    ok, done = True, 0
    with ThreadPoolExecutor(a.jobs) as ex:                # parallel downloads (one connection is ~7 MB/s)
        for (h, n), fut in zip(want, [ex.submit(fetch_one, dl, h, n) for h, n in want]):
            good, how = fut.result(); done += 1
            ok &= say(good, f'[{done}/{len(want)}] {n} SHA-256 ({how})')
    sys.exit(0 if ok else 1)


def cmd_restore(a):
    dl, data = Path(a.release), Path(a.data)
    data.mkdir(parents=True, exist_ok=True)
    ok = True
    for g in a.groups.split(','):
        gd = dl                                       # release assets are flat: <group>.tar.partNNN, <group>.PARTS.sha256
        if not (dl / f'{g}.PARTS.sha256').exists():
            ok &= say(False, f'{g}: {g}.PARTS.sha256 missing in {dl} (download the release assets of this group first)')
            continue
        parts = [l.split() for l in (dl / f'{g}.PARTS.sha256').read_text().splitlines() if l.strip()]
        miss = [n for _, n in parts if not (gd / n).exists() and not (gd / f'{n}.enc').exists()]
        if not say(not miss, f'{g}: {len(parts)} parts present' + (f' missing={miss}' if miss else '')):
            ok = False
            continue
        tar = subprocess.Popen(['tar', '-xf', '-', '-C', str(data), '--no-same-owner'], stdin=subprocess.PIPE)
        bad = []
        for h, n in parts:                            # stream: (decrypt) -> hash -> tar; no decrypted copy on disk
            got = stream_part(gd / n, tar.stdin, a)
            if got != h:
                bad.append(n)
                break
        tar.stdin.close()
        tar_rc = tar.wait()
        if not say(not bad and tar_rc == 0, f'{g}: {len(parts)} plaintext parts SHA-256 = {g}.PARTS.sha256' + (f' bad={bad}' if bad else '') + ('' if tar_rc == 0 else f' tar rc={tar_rc}')):
            ok = False
            continue
        mem = dl / (f'{g}.MEMBERS.sha256' if g != 'research_tree' else 'research_tree.FILES.tsv')
        if g == 'research_tree':
            rows = [l.split('\t') for l in mem.read_text(encoding='utf-8').splitlines()[1:] if l.strip()]
            badm = [r[0] for r in rows if sha_file(data / 'tennis-commentary' / r[0]) != r[2]]
        else:
            rows = [l.split(None, 1) for l in mem.read_text(encoding='utf-8').splitlines() if l.strip()]
            badm = [n for h, n in rows if sha_file(data / n) != h]
        ok &= say(not badm, f'{g}: {len(rows)} member files SHA-256' + (f' bad={badm[:3]}' if badm else ''))
    if (dl / 'presentation_original.pptx.enc').exists() and (dl / 'presentation_original.sha256').exists():
        want = (dl / 'presentation_original.sha256').read_text().split()[0]
        out = data / 'presentation_original'; out.mkdir(exist_ok=True)
        with open(out / '테니스_AI해설.pptx', 'wb') as f:
            got = stream_part(dl / 'presentation_original.pptx', f, a)
        ok &= say(got == want, f'original presentation (39 slides) SHA-256 -> {out}/테니스_AI해설.pptx')
    sys.exit(0 if ok else 1)


# ---------------------------------------------------------------- verify-data
def cmd_verify_data(a):
    data = Path(a.data); ok = True
    man = json.loads((R / 'dataset/MANIFEST.json').read_text())
    pub = {n: rd(R / f'dataset/{n}.jsonl') for n in man['rows']}
    split = {n: [r['clip_id'] for r in rows] for n, rows in pub.items()}
    ids = {n: set(v) for n, v in split.items()}
    names = list(ids)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            x, y = names[i], names[j]
            mx = {r['match_id'] for r in pub[x]}; my = {r['match_id'] for r in pub[y]}
            ok &= say(not (ids[x] & ids[y]) and not (mx & my), f'{x} vs {y}: clip overlap {len(ids[x] & ids[y])}, match overlap {len(mx & my)}')
    for n, rows in pub.items():
        bad = [r['clip_id'] for r in rows if tuple(r['target']) != K
               or r['target']['server'] not in ALLOWED['server'] or r['target']['point_winner'] not in ALLOWED['point_winner']
               or not isinstance(r['target']['shot_count'], int) or not isinstance(r['target']['last_shot'], str)
               or not isinstance(r['target']['end_phase'], str)]
        ok &= say(not bad, f'{n}: {len(rows)} rows, 5 fields, allowed values/types' + (f' bad={bad[:3]}' if bad else ''))
        ok &= say(len(set(r['match_id'] for r in rows)) == {'train_B_6442': 165, 'val_B_680': 17, 'test_B_380': 19}[n],
                  f'{n}: {len(set(r["match_id"] for r in rows))} matches')
    # clips: present + hash equal to the release member list
    mem = {}
    for g in ('clips_final', 'clips_extra'):
        f = Path(a.release) / f'{g}.MEMBERS.sha256' if a.release else None
        if f and f.exists():
            mem.update({n: h for h, n in (l.split(None, 1) for l in f.read_text().splitlines() if l.strip())})
    allid = [c for v in split.values() for c in v]
    miss = [c for c in allid if not (data / 'clips' / f'{c}.mp4').exists()]
    ok &= say(not miss, f'clips present for {len(allid) - len(miss)}/{len(allid)} labelled clips' + (f' missing={miss[:3]}' if miss else ''))
    for n, rows in pub.items():
        vs = [(r['clip_id'], r['video_sha256']) for r in rows if r.get('video_sha256')]
        if vs:
            bad = [c for c, h in vs if (data / 'clips' / f'{c}.mp4').exists() and sha_file(data / 'clips' / f'{c}.mp4') != h]
            ok &= say(not bad, f'{n}: video_sha256 of {len(vs)} clips (from research frame manifest) match' + (f' bad={bad[:3]}' if bad else ''))
    if mem:
        bad = [c for c in allid if mem.get(f'clips/{c}.mp4') and sha_file(data / 'clips' / f'{c}.mp4') != mem[f'clips/{c}.mp4']]
        ok &= say(not bad, f'all labelled clips equal release MEMBERS.sha256')
    # full research JSONL (private research tree) vs public labels
    T = data / 'tennis-commentary' / AREL
    for rel, n in NEED.items():
        p = T / rel
        if not p.exists():
            ok &= say(False, f'{rel} missing (restore research_tree or rebuild with dataset/rebuild_full_jsonl.py)'); continue
        full = rd(p)
        ok &= say(sha_file(p) == man['source_files_sha256'][n], f'{rel} SHA-256 == research file')
        ok &= say([r['clip_id'] for r in full] == split[n] and all(r['target'] == q['target'] for r, q in zip(full, pub[n])),
                  f'{rel}: ids, order and targets equal public dataset/{n}.jsonl')
    for rel, h in IDS_SHA.items():
        ok &= say((T / rel).exists() and sha_file(T / rel) == h, f'{rel} SHA-256 == protocol hash')
    sys.exit(0 if ok else 1)


# ---------------------------------------------------------------- setup
def cmd_setup(a):
    data, work = Path(a.data).resolve(), Path(a.work).resolve()
    W = work / 'experiments'
    if W.exists():
        sys.exit(f'{W} exists — choose a new --work (stored results are never overwritten)')
    shutil.copytree(PX, W, symlinks=True)
    A = W / 'addl-research-20261201'; Q = W / 'tennisvl-qlora-20261128'
    # keep stored research outputs out of the work copy so the test-B one-shot guard starts clean
    for d in (A / 'testB/results', A / 'testB/data', A / 'testB/runs', A / 'valB/results', A / 'valB/runs', A / 'B/runs'):
        shutil.rmtree(d, ignore_errors=True)
    (A / 'B/logs').mkdir(parents=True, exist_ok=True)
    for d in (A / 'B/data', A / 'valB/data', A / 'testB', A / 'protocol/sealed', A / 'pool/data', Q / 'data', Q / 'runs'):
        d.mkdir(parents=True, exist_ok=True)
    T = data / 'tennis-commentary' / AREL
    src = {'B/data/train.jsonl': 'B/data/train.jsonl', 'valB/data/val.jsonl': 'protocol/val_B.jsonl',
           'protocol/val_B.jsonl': 'protocol/val_B.jsonl', 'protocol/val_B_ids.jsonl': 'protocol/val_B_ids.jsonl',
           'protocol/test_B_ids.jsonl': 'protocol/test_B_ids.jsonl', 'protocol/sealed/test_B_labels.jsonl': 'protocol/sealed/test_B_labels.jsonl'}
    for dst, s in src.items():
        shutil.copyfile(T / s, A / dst)
    os.chmod(A / 'protocol/sealed/test_B_labels.jsonl', stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    for d in (A / 'pool/data/clips', Q / 'data/clips'):
        if not d.exists():
            d.symlink_to(data / 'clips')
    if a.adapters != 'none':                          # r1-only: keep the r1 baseline, train B_s42 yourself
        AD = data / 'adapters'
        pairs = ((A / 'B/runs/B_s42', AD / AREL / 'B/runs/B_s42'), (Q / 'runs/r1', AD / Q1REL / 'runs/r1'))
        for link, s in pairs[1:] if a.adapters == 'r1-only' else pairs:
            (link / 'adapters').mkdir(parents=True, exist_ok=True)
            for ck in ('epoch1', 'epoch2'):
                if (s / 'adapters' / ck).exists():
                    (link / 'adapters' / ck).symlink_to(s / 'adapters' / ck)
    json.dump({'data': str(data), 'adapters': a.adapters}, open(work / 'SETUP.json', 'w'), indent=1)
    print(f'setup done: {W}\n next: repro.py frames --work {work}')


# ---------------------------------------------------------------- frames
def cmd_frames(a):
    work = Path(a.work).resolve(); W = work / 'experiments'; A = W / 'addl-research-20261201'
    sys.path.insert(0, str(W / 'tennisvl-qlora-20261128/scripts'))
    import extract_frames as X                      # research rule, unchanged
    FR = work / 'framesroot'
    (FR / 'data').mkdir(parents=True, exist_ok=True)
    if not (FR / 'data/clips').exists():
        (FR / 'data/clips').symlink_to((A / 'pool/data/clips').resolve())
    X.ROOT = FR
    sets = {'train': A / 'B/data/train.jsonl', 'val': A / 'valB/data/val.jsonl', 'test': A / 'protocol/test_B_ids.jsonl'}
    want = a.split.split(',')
    ids = {s: [r['clip_id'] for r in rd(sets[s])][: a.limit or None] for s in want}
    from multiprocessing import Pool
    res, bad = {}, {}
    todo = sorted({c for v in ids.values() for c in v})
    with Pool(a.workers) as p:
        for i, (cid, m, st) in enumerate(p.imap_unordered(X.work, todo, chunksize=4)):
            (res.__setitem__(cid, m) if m else bad.__setitem__(cid, st))
            if i % 500 == 0:
                print(i, len(todo), st, flush=True)
    rule = 'extract_frames_var.var_indices with var_count16 (cap 16), MAX_SIDE 640 (repro.py frames)'
    out = {'train': A / 'B/data/frame_manifest.json', 'val': A / 'valB/data/frame_manifest.json'}
    for s in want:
        if s in out:
            out[s].write_text(json.dumps({'rule': rule, 'clips': {c: res[c] for c in ids[s] if c in res}}, ensure_ascii=False))
    # run_testB_final.py reads pool/data/frame_manifest.json for the 380 test ids
    pool = {c: res[c] for s in want for c in ids[s] if c in res}
    (A / 'pool/data/frame_manifest.json').write_text(json.dumps({'rule': rule, 'clips': pool}, ensure_ascii=False))
    print(f'frames: {len(res)} clips ok, {len(bad)} failed {list(bad.items())[:3]}')
    if a.compare:
        T = Path(a.compare) / 'tennis-commentary' / AREL
        ref = {}
        for f in (T / 'B/data/frame_manifest.json', T / 'valB/data/frame_manifest.json', T / 'pool/data/frame_manifest.json'):
            if f.exists():
                ref.update(json.loads(f.read_text())['clips'])
        same = diff = 0; ex = []
        for c, m in res.items():
            if c not in ref:
                continue
            x = [(f['source_index'], f['png_sha256']) for f in m['frames']]
            y = [(f['source_index'], f['png_sha256']) for f in ref[c]['frames']]
            if x == y and m.get('video_sha256') == ref[c].get('video_sha256'):
                same += 1
            else:
                diff += 1; ex.append(c)
        say(diff == 0 and same > 0, f'frames identical to research manifest (frame indices + PNG SHA-256 + video SHA-256): {same} same, {diff} different {ex[:3]}')
    sys.exit(1 if bad else 0)


# ---------------------------------------------------------------- GPU steps (commands only are fixed here)
def gpu(a, argv, cwd):
    print('$ ' + ' '.join(argv), flush=True)
    if a.dry_run:
        return
    env = dict(os.environ, PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True')
    sys.exit(subprocess.run(argv, cwd=cwd, env=env).returncode)


def cmd_train(a):
    A = Path(a.work).resolve() / 'experiments/addl-research-20261201'
    gpu(a, [sys.executable, '-I', '-B', str(A / 'scripts/run_scale.py'), '--exp', 'B', 'train', '--tag', 'B_s42',
            '--epochs', '2', '--seed', '42', '--save-steps', '1558'], A)


def cmd_infer_test(a):
    A = Path(a.work).resolve() / 'experiments/addl-research-20261201'
    gpu(a, [sys.executable, '-I', '-B', str(A / 'scripts/pre_test/run_testB_final.py'), '--dry-run' if a.dry_run else '--run',
            '--systems', a.systems], A)
    if a.dry_run:
        subprocess.run([sys.executable, '-I', '-B', str(A / 'scripts/pre_test/run_testB_final.py'), '--dry-run', '--systems', a.systems], cwd=A)


def cmd_infer_valb(a):
    A = Path(a.work).resolve() / 'experiments/addl-research-20261201'
    runs = A / 'valB/runs'; runs.mkdir(parents=True, exist_ok=True)
    for t, s in (('B_s42', A / 'B/runs/B_s42'), ('r1', A.parent / 'tennisvl-qlora-20261128/runs/r1')):
        if t in a.systems and not (runs / t).exists():
            (runs / t).symlink_to(s)
    gpu(a, [sys.executable, '-I', '-B', str(A / 'scripts/run_scale.py'), '--exp', 'valB', 'eval', '--systems', a.systems, '--expect', '680'], A)


# ---------------------------------------------------------------- evaluate / commentary (CPU)
def metrics(path):
    rows = {r['id']: r for r in rd(path)}; gr, pr = [], []
    for r in rows.values():
        g, p = r['gold'], r.get('pred') or {}; pw = p.get('point_winner')
        gr.append('S' if g['point_winner'] == g['server'] else 'R')
        pr.append(None if pw not in ('위쪽', '아래쪽') else ('S' if pw == g['server'] else 'R'))
    f1 = []
    for l in 'SR':
        tp = sum(x == l and y == l for x, y in zip(gr, pr)); fp = sum(x != l and y == l for x, y in zip(gr, pr)); fn = sum(x == l and y != l for x, y in zip(gr, pr))
        P = tp / (tp + fp) if tp + fp else 0; Rc = tp / (tp + fn) if tp + fn else 0; f1.append(2 * P * Rc / (P + Rc) if P + Rc else 0)
    acc = sum(x == y for x, y in zip(gr, pr)) / len(gr)
    all5 = sum(all((r.get('pred') or {}).get(k) == r['gold'][k] for k in K) for r in rows.values()) / len(rows)
    field = {k: round(sum((r.get('pred') or {}).get(k) == r['gold'][k] for r in rows.values()) / len(rows), 4) for k in K}
    return rows, {'n': len(rows), 'macro_f1_role': round(sum(f1) / 2, 3), 'winner_acc': round(acc, 4), 'all5': round(all5, 4), 'field_acc': field}


def cmd_evaluate(a):
    r1, m1 = metrics(a.pred[0]); print(json.dumps({a.pred[0]: m1}, ensure_ascii=False, indent=1))
    if len(a.pred) == 2:
        r2, m2 = metrics(a.pred[1]); print(json.dumps({a.pred[1]: m2}, ensure_ascii=False, indent=1))
        c1 = {k: r1[k]['pred'].get('point_winner') == r1[k]['gold']['point_winner'] for k in r1 if r1[k].get('pred')}
        c2 = {k: r2[k]['pred'].get('point_winner') == r2[k]['gold']['point_winner'] for k in r2 if r2[k].get('pred')}
        ks = set(c1) & set(c2); b = sum(c1[k] and not c2[k] for k in ks); c = sum(c2[k] and not c1[k] for k in ks); n = b + c
        p = min(1, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.0
        print(f'exact McNemar (point_winner): {b}:{c}, p={p:.4f}')


def cmd_commentary(a):
    sys.path.insert(0, str(PX / 'tennisvl-commentary-bridge-v2-20261128'))
    import bridge_v2
    for r in rd(a.pred)[: a.n]:
        p = r.get('pred') or {}
        ev = {'server': p.get('server'), 'point_winner': p.get('point_winner'), 'rally_count': p.get('shot_count'),
              'serve_or_rally': p.get('end_phase'), 'players': {'위쪽': '위쪽 선수', '아래쪽': '아래쪽 선수'}}
        try:
            print(r['id'], '|', bridge_v2.bridge_v2(ev, seed_key=r['id'])['text'])
        except Exception as e:  # generator refuses unsupported values; report instead of guessing
            print(r['id'], '| (생성 거부)', type(e).__name__, e)


def cmd_serve_config(a):
    base = json.loads((R / 'project/inference-web-20261201/config_final_test.json').read_text())
    work = Path(a.work).resolve()
    base['adapter'] = str(work / 'experiments/addl-research-20261201/B/runs/B_s42/adapters/epoch2')
    base['jobs_dir'] = str(work / 'service_jobs')
    if a.mock:
        base['backend'] = 'mock'
    (work / 'service_jobs').mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(base, ensure_ascii=False, indent=1))
    print(f'wrote {a.out}\n$ python -I -B project/inference-web-20261201/infer_server.py --config {a.out}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('fetch'); p.add_argument('--release', required=True); p.add_argument('--jobs', type=int, default=4, help='parallel downloads'); p.add_argument('--groups', help='only these data groups (default: all assets)'); p.set_defaults(f=cmd_fetch)
    p = sp.add_parser('restore'); p.add_argument('--release', required=True); p.add_argument('--data', required=True); p.add_argument('--groups', default=','.join(GROUPS))
    p.add_argument('--password-file', help='file holding the decryption password (else asked interactively)'); p.set_defaults(f=cmd_restore)
    p = sp.add_parser('verify-data'); p.add_argument('--data', required=True); p.add_argument('--release'); p.set_defaults(f=cmd_verify_data)
    p = sp.add_parser('setup'); p.add_argument('--data', required=True); p.add_argument('--work', required=True); p.add_argument('--adapters', choices=['released', 'r1-only', 'none'], default='released'); p.set_defaults(f=cmd_setup)
    p = sp.add_parser('frames'); p.add_argument('--work', required=True); p.add_argument('--split', default='train,val,test'); p.add_argument('--limit', type=int, default=0)
    p.add_argument('--workers', type=int, default=4); p.add_argument('--compare'); p.set_defaults(f=cmd_frames)
    for n, f in (('train', cmd_train), ('infer-test', cmd_infer_test), ('infer-valB', cmd_infer_valb)):
        p = sp.add_parser(n); p.add_argument('--work', required=True); p.add_argument('--dry-run', action='store_true')
        p.add_argument('--systems', default='B_s42/epoch2,r1/epoch2', help='e.g. B_s42/epoch2 alone (no r1 needed)'); p.set_defaults(f=f)
    p = sp.add_parser('evaluate'); p.add_argument('--pred', action='append', required=True); p.set_defaults(f=cmd_evaluate)
    p = sp.add_parser('commentary'); p.add_argument('--pred', required=True); p.add_argument('--n', type=int, default=5); p.set_defaults(f=cmd_commentary)
    p = sp.add_parser('serve-config'); p.add_argument('--work', required=True); p.add_argument('--out', required=True); p.add_argument('--mock', action='store_true'); p.set_defaults(f=cmd_serve_config)
    a = ap.parse_args(); a.f(a)


if __name__ == '__main__':
    main()
