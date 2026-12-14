"""5항목 예측에서 유도한 종료 원인 3종 기준선(CPU, 저장 예측만). 6항목 모델이 생기면 이 기준선과 비교한다.
규칙(사전 정의): 예측 타구 수 n<12 → 마지막 타자 = 서버(n 홀수)/리시버(n 짝수); 마지막 타자 = 예측 득점자 → '위너', 아니면 '자책 실수'(B 학습에서 실수 중 다수 클래스).
n≥12 또는 필드 누락 → '자책 실수'. 강요/자책은 5항목으로 구분 불가 → 이 기준선의 강요 재현율은 0이다.
usage: derived_finish_baseline.py name=pred.jsonl ... → domain_1203/results/derived_finish_baseline_valB.json (있으면 거부)"""
import json, sys, collections as Cn
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parents[2]; X = A.parent; OUT = A / 'domain_1203/results/derived_finish_baseline_valB.json'
if OUT.exists(): raise SystemExit(f'{OUT} 이미 있음')
KO = {'winner': '위너', 'forced-error': '강요된 실수', 'unforced-error': '자책 실수'}; CL = list(KO.values())
G = {}
for l in open(X / 'tennisvl-integration-20261127/meta/rallies_train.jsonl'):
    r = json.loads(l); G[Path(r['video']).stem] = KO.get(r['meta']['rally'][-1]['shot_outcome'])
def derive(p):
    p = p or {}; n = p.get('shot_count')
    if not isinstance(n, int) or n >= 12 or p.get('server') not in ('위쪽', '아래쪽') or p.get('point_winner') not in ('위쪽', '아래쪽'): return '자책 실수'
    last = p['server'] if n % 2 else ('아래쪽' if p['server'] == '위쪽' else '위쪽')
    return '위너' if last == p['point_winner'] else '자책 실수'
def mf1(g, q):
    f = []
    for c in CL:
        tp = sum(a == c and b == c for a, b in zip(g, q)); fp = sum(b == c and a != c for a, b in zip(g, q)); fn = sum(a == c and b != c for a, b in zip(g, q))
        f.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return round(float(np.mean(f)), 4), {c: round(x, 4) for c, x in zip(CL, f)}
res = {'rule': __doc__.split('\n')[1:4]}
for a in sys.argv[1:]:
    nm, p = a.split('=', 1); R = [json.loads(l) for l in open(p) if l.strip()]
    g = [G[r['id']] for r in R]; q = [derive(r.get('pred')) for r in R]; qo = [derive(r['gold']) for r in R]
    m, per = mf1(g, q); mo, pero = mf1(g, qo)
    we = lambda xs: ['위너' if x == '위너' else '실수' for x in xs]
    res[nm] = {'n': len(R), 'acc': round(np.mean([x == y for x, y in zip(g, q)]), 4), 'macro_f1': m, 'per_class_f1': per,
               'winner_vs_error_acc': round(np.mean([x == y for x, y in zip(we(g), we(q))]), 4),
               'oracle_from_gold_5fields': {'acc': round(np.mean([x == y for x, y in zip(g, qo)]), 4), 'macro_f1': mo}, 'gold_dist': dict(Cn.Counter(g))}
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1)); print(json.dumps(res, ensure_ascii=False, indent=1))
