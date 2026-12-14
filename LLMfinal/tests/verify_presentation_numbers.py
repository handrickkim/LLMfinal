"""Check the headline numbers of the final presentation against the files in this repository (CPU only).
Run from LLMfinal/:  python tests/verify_presentation_numbers.py
Each line says how the value was obtained:
  [recomputed] = computed here from per-clip files     [record] = read from a stored research record (not recomputable here)"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; A = R / 'project/experiments/addl-research-20261201'; ok = True
rd = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]


def check(kind, name, got, want):
    global ok
    good = got == want; ok &= good
    print(f"{'PASS' if good else 'FAIL'} [{kind}] {name}: {got}" + ('' if good else f' (expected {want})'))


# data
D = {n: rd(R / f'dataset/{n}.jsonl') for n in ('train_B_6442', 'val_B_680', 'test_B_380')}
for n, (c, m) in {'train_B_6442': (6442, 165), 'val_B_680': (680, 17), 'test_B_380': (380, 19)}.items():
    check('recomputed', f'{n} clips / matches', (len({r["clip_id"] for r in D[n]}), len({r["match_id"] for r in D[n]})), (c, m))
ids = {n: {r['clip_id'] for r in v} for n, v in D.items()}; ms = {n: {r['match_id'] for r in v} for n, v in D.items()}
ov = sum(len(ids[a] & ids[b]) + len(ms[a] & ms[b]) for a, b in (('train_B_6442', 'val_B_680'), ('train_B_6442', 'test_B_380'), ('val_B_680', 'test_B_380')))
check('recomputed', 'clip + match overlap between splits', ov, 0)

# training
cfg = json.loads((A / 'B/run_records/B_s42/config.json').read_text()); rep = json.loads((A / 'B/run_records/B_s42/training_report.json').read_text())
common = (R / 'project/experiments/finetune-20261121-d9de859ba5/common.py').read_text()
check('record', 'QLoRA NF4 (loader code)', "bnb_4bit_quant_type='nf4'" in common, True)
check('record', 'LoRA r / alpha', (cfg['lora']['r'], cfg['lora']['alpha']), (16, 32))
check('record', 'epochs / optimizer steps', (cfg['epochs'], rep['optimizer_steps']), (2, 3222))
check('record', 'training hours (23,628.5 s)', round(rep['training_seconds'] / 3600, 1), 6.6)
check('record', 'max reserved GiB', round(rep['watchdog_max_reserved_gib'], 2), 10.81)


# model results
def mf1(rows):
    gr = ['S' if r['gold']['point_winner'] == r['gold']['server'] else 'R' for r in rows]
    pr = [None if (r.get('pred') or {}).get('point_winner') not in ('위쪽', '아래쪽') else ('S' if r['pred']['point_winner'] == r['gold']['server'] else 'R') for r in rows]
    f = []
    for l in 'SR':
        tp = sum(a == l == b for a, b in zip(gr, pr)); fp = sum(a != l and b == l for a, b in zip(gr, pr)); fn = sum(a == l and b != l for a, b in zip(gr, pr))
        P = tp / (tp + fp) if tp + fp else 0; Q = tp / (tp + fn) if tp + fn else 0; f.append(2 * P * Q / (P + Q) if P + Q else 0)
    return round(sum(f) / 2, 3)


E = A / 'testB/results/eval'; B = rd(E / 'tvl_test__B_s42-epoch2.jsonl'); r1 = rd(E / 'tvl_test__r1-epoch2.jsonl')
check('recomputed', 'test-B Macro-F1 r1 -> B', (mf1(r1), mf1(B)), (0.627, 0.713))
check('recomputed', 'test-B winner accuracy (B)', f"{sum(r['pred'].get('point_winner') == r['gold']['point_winner'] for r in B)}/380", '276/380')
K = ('server', 'shot_count', 'last_shot', 'end_phase', 'point_winner')
check('recomputed', 'test-B JSON 5-field all correct (B)', f"{sum(all(r['pred'].get(k) == r['gold'][k] for k in K) for r in B)}/380", '115/380')
vb = rd(A / 'valB/results/eval/tvl_val__B_s42-epoch2.jsonl')
check('recomputed', 'val-B Macro-F1 (B)', mf1(vb), 0.704)
v5 = {r['system']: r for r in __import__('csv').DictReader(open(A / 'presentation_data_consistency/_work/out/compare_valB5.csv', encoding='utf-8-sig'))}
check('record', 'val-B Macro-F1 base (zero-shot, presentation baseline)', round(float(v5['base']['winner_macro_f1']), 3), 0.478)
with tempfile.TemporaryDirectory() as t:
    out = Path(t) / 'p.json'
    subprocess.run([sys.executable, '-I', '-B', str(A / 'scripts/pre_test/commentary_policy_eval.py'), str(E / 'tvl_test__B_s42-epoch2.jsonl'), str(out)], check=True, capture_output=True)
    pol = json.loads(out.read_text())
    s = json.dumps(pol, ensure_ascii=False)
    p0 = re.search(r'"P0[^"]*"\s*:\s*\{[^{}]*?"해설 사실 정확도"\s*:\s*([0-9.]+)', s)
    p1 = re.search(r'"P1[^"]*"\s*:\s*\{[^{}]*?"해설 사실 정확도"\s*:\s*([0-9.]+)', s)
    check('recomputed', 'P0 commentary 4-fact accuracy (B)', round(float(p0.group(1)), 4) if p0 else s[:200], 0.5105)
    check('recomputed', 'P1 commentary fact accuracy (B)', round(float(p1.group(1)), 4) if p1 else None, 0.7026)
tc = rd(A / 'technique_1205/tc_exp/results/eval/TC__C1.jsonl')
labs = sorted({r['gold'] for r in tc}); f = []
for l in labs:
    tp = sum(r['gold'] == l and r.get('pred') == l for r in tc); fp = sum(r['gold'] != l and r.get('pred') == l for r in tc); fn = sum(r['gold'] == l and r.get('pred') != l for r in tc)
    P = tp / (tp + fp) if tp + fp else 0; Q = tp / (tp + fn) if tp + fn else 0; f.append(2 * P * Q / (P + Q) if P + Q else 0)
check('recomputed', 'TC accuracy (C1 input)', f"{sum(r['gold'] == r.get('pred') for r in tc)}/{len(tc)}", '139/240')
check('recomputed', 'TC Macro-F1 (C1 input)', round(sum(f) / len(f), 3), 0.533)
job = json.loads((A / 'presentation_final_1205/FINAL_PRESENTATION_PACKAGE_1205/12_web_service/verify_343MB/job_5a6266c0e1e3/job.json').read_text())
check('record', 'large video (343 MB upload) segments analysed', f"{job['summary']['analyzed']}/{job['progress']['total']} failed {job['summary']['failed']}", '51/51 failed 0')

# charts: every number stored in the 4 native charts of the presented deck (slides 13, 15, 16, 23)
import zipfile
from collections import Counter
Z = zipfile.ZipFile(R / 'presentation/테니스_AI해설_발표본_공개용.pptx')
charts = {}
for c in range(1, 5):
    x = Z.read(f'ppt/charts/chart{c}.xml').decode()
    for s in re.findall(r'<c:ser>(.*?)</c:ser>', x, re.S):
        nm = re.search(r'<c:tx>.*?<c:v>([^<]*)</c:v>', s, re.S).group(1)
        charts[(c, nm)] = [float(v) for v in re.findall(r'<c:pt idx="\d+"><c:v>([^<]*)</c:v>', re.search(r'<c:val>(.*?)</c:val>', s, re.S).group(1))]
acc = lambda rows, k: sum(r['pred'].get(k) == r['gold'][k] for r in rows) / len(rows)
all5 = lambda rows: sum(all(r['pred'].get(k) == r['gold'][k] for k in K) for r in rows) / len(rows)
r4 = lambda v: [round(x, 4) for x in v]
V = A / 'valB/results/eval'
check('recomputed+record', 'chart slide13 val-B Macro-F1 A/B_s42/B_s43/D_s42 (A = record)',
      charts[(1, 'Val-B 득점자 Macro-F1')], [round(float(v5['A_s42_e2']['winner_macro_f1']), 3)] + [mf1(rd(V / f'tvl_val__{s}.jsonl')) for s in ('B_s42-epoch2', 'B_s43-epoch2', 'D_s42-epoch1')])
VG = [r['target'] for r in D['val_B_680']]; F2 = ('server', 'point_winner', 'shot_count', 'last_shot', 'end_phase')
check('recomputed', 'chart slide15 majority-class baseline', charts[(2, '다수 클래스 기준선')], r4([Counter(g[k] for g in VG).most_common(1)[0][1] / len(VG) for k in F2]))
check('record', 'chart slide15 zero-shot Qwen3-VL-4B', charts[(2, '원본 Qwen3-VL-4B')], r4([float(v5['base'][k]) for k in ('server_acc', 'winner_acc', 'shot_exact', 'last_shot_acc', 'end_phase_acc')]))
check('recomputed', 'chart slide15 final B_s42_e2', charts[(2, '최종 B_s42_e2')], r4([acc(vb, k) for k in F2]))
with tempfile.TemporaryDirectory() as t:
    out = Path(t) / 'p.json'
    subprocess.run([sys.executable, '-I', '-B', str(A / 'scripts/pre_test/commentary_policy_eval.py'), str(E / 'tvl_test__r1-epoch2.jsonl'), str(out)], check=True, capture_output=True)
    m = re.search(r'"P0[^"]*"\s*:\s*\{[^{}]*?"해설 사실 정확도"\s*:\s*([0-9.]+)', json.dumps(json.loads(out.read_text()), ensure_ascii=False))
    p0r1 = float(m.group(1)) if m else None
for nm, rows, p in (('기준 r1_e2', r1, p0r1), ('최종 B_s42_e2', B, float(p0.group(1)))):
    check('recomputed', f'chart slide16 test-B {nm} (winner/server/shots/last/all-5/commentary)', charts[(3, nm)],
          r4([acc(rows, 'point_winner'), acc(rows, 'server'), acc(rows, 'shot_count'), acc(rows, 'last_shot'), all5(rows), p]))
RM = json.loads((A / 'service_1204/results/real_match_correct_flags.json').read_text())['sets']
for key, nm in (('ZA', 'ZA 1세트 · 개발 (n=30)'), ('AF', 'AF 3세트 · 외부 보조 (n=119)')):
    vals = [[r[k] for r in RM[key] if r[k] is not None] for k in ('server_ok', 'point_winner_ok', 'end_phase_ok')]
    check('recomputed', f'chart slide23 real match {key} (server/winner/end phase)', charts[(4, nm)], r4([sum(v) / len(v) for v in vals]))
print('ALL PASS' if ok else 'SOME FAILED'); sys.exit(0 if ok else 1)
