"""Rebuild the exact training/evaluation JSONL files used in the research from the TennisVL raw annotations (CPU).
Inputs : --rallies DIR containing TennisVL rallies_train.jsonl and rallies_test.jsonl (obtain from the dataset authors)
         the public files in this folder (clip lists + 5-field targets).
Output : --out DIR with train_B_6442.jsonl (format of B/data/train.jsonl), val_B_680.jsonl (= protocol/val_B.jsonl),
         test_B_380.jsonl (= protocol/sealed/test_B_labels.jsonl). Each target is re-derived with labels.target()
         and must equal the published target; the SHA-256 of each output is compared with MANIFEST.json.
Usage  : python rebuild_full_jsonl.py --rallies <dir> --out <dir>"""
import argparse, hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'project/experiments/tennisvl-qlora-20261128/scripts')); import labels as L  # noqa: E402
ap = argparse.ArgumentParser(); ap.add_argument('--rallies', required=True); ap.add_argument('--out', required=True); a = ap.parse_args()
rd = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
raw = {}
for sp in ('train', 'test'):
    for r in rd(Path(a.rallies) / f'rallies_{sp}.jsonl'): raw[Path(r['video']).stem] = r
man = json.load(open(HERE / 'MANIFEST.json')); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); ok = True
for name in ('train_B_6442', 'val_B_680', 'test_B_380'):
    rows = []
    for p in rd(HERE / f'{name}.jsonl'):
        r = raw[p['clip_id']]; t, why = L.target(r['meta']); ss = r['meta']['score_state']
        if t != p['target']: ok = False; print('TARGET MISMATCH', name, p['clip_id'], why)
        o = {'clip_id': p['clip_id'], 'video': r['video'], 'match_id': r['match_id'], 'target': t, 'server_name': ss['server'], 'returner_name': ss['returner']}
        if name.startswith('train'): o['winner_name'] = ss['server'] if t['point_winner'] == t['server'] else ss['returner']; o['commentary_en'] = r['commentary_en']
        rows.append(o)
    f = out / f'{name}.jsonl'; f.write_text(''.join(json.dumps(o, ensure_ascii=False) + '\n' for o in rows), encoding='utf-8')
    h = hashlib.sha256(f.read_bytes()).hexdigest(); same = h == man['source_files_sha256'][name]; ok &= same
    print(f'{name}: {len(rows)} rows, sha256 {"MATCH" if same else "DIFFERENT"} research file')
print('ALL MATCH' if ok else 'NOT REPRODUCED'); sys.exit(0 if ok else 1)
