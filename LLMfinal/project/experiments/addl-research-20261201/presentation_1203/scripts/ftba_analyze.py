"""파인튜닝 전후: 형식 학습 효과 ↔ 인식 개선 구분 분석(CPU, 읽기만). 기준 = qa/EVAL_CRITERIA_PREREG.md §G1.
usage: ftba_analyze.py <base jsonl> <ft jsonl> <out.json>     (out 있으면 거부; out.md 도 함께)
- JSON 파싱(parsed/strict) ↔ 허용 어휘 준수(항목별·5항목) 구분. 어휘 밖 값은 고치지 않음.
- (a) 두 모델 모두 어휘 준수 클립에서 항목별 짝 정확도 차(경기 군집 bootstrap B=4000 seed 0), n<30 → 판단 불가
- (b) 정답 최빈값 기준선, (c) 출력 다양성·최빈 예측 비율, (d) 해석 규칙(어휘 준수율 <0.95 → 혼합, 미학습 최빈 예측 ≥0.9 → 출력 붕괴: 파인튜닝−다수 기준선을 인식 근거, 그 외 → 인식 개선)."""
import json, sys, collections as C
from pathlib import Path
import numpy as np
bp, fp, out = map(Path, sys.argv[1:4]); md = out.with_suffix('.md')
if out.exists() or md.exists(): raise SystemExit(f'{out} 이미 있음 — 덮어쓰지 않음')
rd = lambda p: {r['id']: r for r in map(json.loads, filter(str.strip, open(p)))}
B, F = rd(bp), rd(fp); ids = sorted(B); assert set(F) == set(ids), 'clip set 다름'
VOC = {'server': {'위쪽', '아래쪽'}, 'point_winner': {'위쪽', '아래쪽'}, 'last_shot': {'서브', '포핸드', '백핸드'}, 'end_phase': {'서브 종료', '랠리 종료'}}
KEYS = ['server', 'shot_count', 'last_shot', 'end_phase', 'point_winner']
def ok(k, v): return isinstance(v, int) and 1 <= v <= 12 if k == 'shot_count' else v in VOC[k]
def corr(k, r):
    v, g = (r.get('pred') or {}).get(k), r['gold'][k]
    return ok(k, v) and (min(v, 12) == min(g, 12) if k == 'shot_count' else v == g)
mid = [B[i]['match_id'] for i in ids]; ms = sorted(set(mid)); cm = np.array([ms.index(m) for m in mid])
W = np.stack([np.bincount(d, minlength=len(ms)) for d in np.random.default_rng(0).integers(0, len(ms), (4000, len(ms)))]).astype(float)[:, cm]
def ci(diff, mask):
    w = W * mask; s = w.sum(1); v = (w @ diff)[s > 0] / s[s > 0]; return [round(float(x), 4) for x in np.quantile(v, [.025, .975])]
res = {'n': len(ids), 'n_matches': len(ms), 'base': str(bp), 'ft': str(fp), 'format': {}, 'fields': {}}
for nm, D in (('base', B), ('ft', F)):
    R = [D[i] for i in ids]
    res['format'][nm] = {'json_parsed': round(np.mean([r['parsed'] for r in R]), 4), 'json_strict': round(np.mean([r['strict'] for r in R]), 4),
                         'vocab_all5': round(np.mean([all(ok(k, (r.get('pred') or {}).get(k)) for k in KEYS) for r in R]), 4),
                         'distinct_outputs': len({r['output'] for r in R}), 'top_output_share': round(C.Counter(r['output'] for r in R).most_common(1)[0][1] / len(R), 4)}
for k in KEYS:
    gold = [B[i]['gold'][k] if k != 'shot_count' else min(B[i]['gold'][k], 12) for i in ids]; maj = C.Counter(gold).most_common(1)[0]
    row = {'majority_baseline': {'value': maj[0], 'acc': round(maj[1] / len(ids), 4)}}
    cb = np.array([corr(k, B[i]) for i in ids], float); cf = np.array([corr(k, F[i]) for i in ids], float)
    vb = np.array([ok(k, (B[i].get('pred') or {}).get(k)) for i in ids], float); vf = np.array([ok(k, (F[i].get('pred') or {}).get(k)) for i in ids], float)
    for nm, D, c, v in (('base', B, cb, vb), ('ft', F, cf, vf)):
        pr = C.Counter(str((D[i].get('pred') or {}).get(k)) for i in ids)
        row[nm] = {'acc': round(c.mean(), 4), 'vocab_ok': round(v.mean(), 4), 'top_pred': pr.most_common(1)[0][0], 'top_pred_share': round(pr.most_common(1)[0][1] / len(ids), 4),
                   'pred_dist': dict(pr.most_common(8))}
    row['diff_all'] = {'diff': round(cf.mean() - cb.mean(), 4), 'ci95': ci(cf - cb, np.ones(len(ids)))}
    both = vb * vf; nb = int(both.sum())
    row['diff_both_vocab_ok'] = ({'n': nb, 'base_acc': round(cb[both > 0].mean(), 4), 'ft_acc': round(cf[both > 0].mean(), 4),
                                 'diff': round((cf - cb)[both > 0].mean(), 4), 'ci95': ci(cf - cb, both)} if nb >= 30 else {'n': nb, 'judgement': '판단 불가(n<30)'})
    mj = np.array([g == maj[0] for g in gold], float)
    row['ft_minus_majority'] = {'diff': round(cf.mean() - mj.mean(), 4), 'ci95': ci(cf - mj, np.ones(len(ids)))}
    row['interpretation'] = ('형식+인식 혼합 — 조건부 차이만 인식 근거' if min(vb.mean(), vf.mean()) < 0.95 else
                             '미학습 출력 붕괴(최빈 예측 ≥0.9) — 인식 근거는 파인튜닝 대 다수 기준선' if row['base']['top_pred_share'] >= 0.9 else '인식 개선(형식 문제 없음)')
    res['fields'][k] = row
out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
L = [f"# 파인튜닝 전후: 형식 ↔ 인식 구분 (n={res['n']}, {res['n_matches']}경기)", '', '| 형식 | 미학습 | 파인튜닝 |', '|---|---|---|']
for m in ('json_parsed', 'json_strict', 'vocab_all5', 'distinct_outputs', 'top_output_share'): L.append(f"| {m} | {res['format']['base'][m]} | {res['format']['ft'][m]} |")
L += ['', '| 항목 | 다수 기준선 | 미학습 acc (어휘 준수) | 파인튜닝 acc (어휘 준수) | 차 [95% CI] | 둘 다 준수 n: 미학습→파인튜닝 차 [CI] | 파인튜닝−다수 기준선 [CI] | 미학습 최빈 예측(비율) | 해석 |', '|---|---|---|---|---|---|---|---|---|']
for k, r in res['fields'].items():
    d = r['diff_both_vocab_ok']; dd = f"{d['n']}: {d['diff']:+.3f} {d['ci95']}" if 'diff' in d else f"{d['n']}: {d['judgement']}"
    L.append(f"| {k} | {r['majority_baseline']['acc']} ({r['majority_baseline']['value']}) | {r['base']['acc']} ({r['base']['vocab_ok']}) | {r['ft']['acc']} ({r['ft']['vocab_ok']}) | "
             f"{r['diff_all']['diff']:+.3f} {r['diff_all']['ci95']} | {dd} | {r['ft_minus_majority']['diff']:+.3f} {r['ft_minus_majority']['ci95']} | {r['base']['top_pred']} ({r['base']['top_pred_share']}) | {r['interpretation']} |")
md.write_text('\n'.join(L) + '\n'); print('\n'.join(L))
