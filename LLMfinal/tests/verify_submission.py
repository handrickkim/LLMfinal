"""CPU-only checks of the LLMfinal submission (no GPU, no model, no TennisVL download needed).
Run from LLMfinal/:  python tests/verify_submission.py
1) public label files match dataset/MANIFEST.json (SHA-256, row counts, 5-field schema)
2) headline metrics recomputed from the published per-clip predictions equal the reported values
   (test-B: B_s42_e2 MF1 0.713 / acc 0.726 / all-5 0.303 vs r1_e2 0.627 / 0.674 / 0.247; McNemar 48:28, p=0.029;
    val-B: MF1 0.704 vs 0.625)
3) every Python file parses; no server absolute path or account ID remains in text files"""
import ast, hashlib, json, math, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; ok = True
def check(name, cond):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name)
man = json.loads((R / 'dataset/MANIFEST.json').read_text())
K = ('server', 'shot_count', 'last_shot', 'end_phase', 'point_winner')
for n, rows in man['rows'].items():
    p = R / f'dataset/{n}.jsonl'; data = [json.loads(l) for l in p.open(encoding='utf-8')]
    check(f'{n}: sha256', hashlib.sha256(p.read_bytes()).hexdigest() == man['public_files_sha256'][n])
    check(f'{n}: {rows} rows, unique ids, 5 fields', len(data) == rows == len({d['clip_id'] for d in data}) and all(tuple(d['target']) == K for d in data))
def metrics(path):
    R_ = {r['id']: r for r in map(json.loads, open(path, encoding='utf-8'))}; gr, pr = [], []
    for r in R_.values():
        g, p = r['gold'], r.get('pred') or {}; pw = p.get('point_winner')
        gr.append('S' if g['point_winner'] == g['server'] else 'R'); pr.append(None if pw not in ('위쪽', '아래쪽') else ('S' if pw == g['server'] else 'R'))
    f1 = []
    for l in 'SR':
        tp = sum(a == l and b == l for a, b in zip(gr, pr)); fp = sum(a != l and b == l for a, b in zip(gr, pr)); fn = sum(a == l and b != l for a, b in zip(gr, pr))
        P = tp / (tp + fp) if tp + fp else 0; Rc = tp / (tp + fn) if tp + fn else 0; f1.append(2 * P * Rc / (P + Rc) if P + Rc else 0)
    all5 = sum(all((r.get('pred') or {}).get(k) == r['gold'][k] for k in K) for r in R_.values()) / len(R_)
    return R_, round(sum(f1) / 2, 3), round(sum(a == b for a, b in zip(gr, pr)) / len(gr), 3), round(all5, 3)
E = R / 'project/experiments/addl-research-20261201'
tb, *mb = metrics(E / 'testB/results/eval/tvl_test__B_s42-epoch2.jsonl'); ta, *ma = metrics(E / 'testB/results/eval/tvl_test__r1-epoch2.jsonl')
check(f'test-B B_s42_e2 {mb} == [0.713, 0.726, 0.303]', mb == [0.713, 0.726, 0.303])
check(f'test-B r1_e2 {ma} == [0.627, 0.674, 0.247]', ma == [0.627, 0.674, 0.247])
cb = {k: tb[k]['pred'].get('point_winner') == tb[k]['gold']['point_winner'] for k in tb}; ca = {k: ta[k]['pred'].get('point_winner') == ta[k]['gold']['point_winner'] for k in ta}
b = sum(cb[k] and not ca[k] for k in tb); c = sum(ca[k] and not cb[k] for k in tb); n = b + c
p = min(1, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)
check(f'test-B McNemar {b}:{c}, p={p:.3f} == 48:28, p=0.029', (b, c) == (48, 28) and round(p, 3) == 0.029)
check('test-B ids == public test_B_380 ids', set(tb) == {json.loads(l)['clip_id'] for l in open(R / 'dataset/test_B_380.jsonl', encoding='utf-8')})
_, vb, *_ = metrics(E / 'valB/results/eval/tvl_val__B_s42-epoch2.jsonl'); _, va, *_ = metrics(E / 'valB/results/eval/tvl_val__r1-epoch2.jsonl')
check(f'val-B MF1 B_s42_e2 {vb} / r1_e2 {va} == 0.704 / 0.625', (vb, va) == (0.704, 0.625))
bad = []
for f in R.rglob('*.py'):
    try: ast.parse(f.read_text(encoding='utf-8'))
    except SyntaxError: bad.append(str(f))
check(f'all .py files parse ({len(list(R.rglob("*.py")))})', not bad)
pat = re.compile(r'/data/2022\d{4}|/home/2022\d{4}')
leaks = [str(f) for f in R.rglob('*') if f.is_file() and f.suffix not in ('.png', '.pptx') and pat.search(f.read_text(encoding='utf-8', errors='ignore'))]
check('no server absolute path in text files', not leaks)
print('ALL PASS' if ok else 'SOME CHECKS FAILED'); sys.exit(0 if ok else 1)
