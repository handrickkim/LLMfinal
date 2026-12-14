"""자동 예비 채점(CPU). results/outputs.jsonl → results/scores.json, results/answers_review.md. 자동 판정 불가 항목은 사용자 검수 대상으로 남긴다."""
import json, re
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[1]; M = R / 'materials'
O = [json.loads(l) for l in (R / 'results/outputs.jsonl').read_text().splitlines()]
TQ = {q['id']: q for q in json.loads((M / 'eval_text_q30.json').read_text())['questions']}
V = {p['id']: p for p in json.loads((M / 'eval_video_za10.json').read_text())['points']}; RET = json.loads((R / 'results/retrieval_v0.json').read_text())
VGOLD = {'서브 에이스': {'K17'}, '서비스 위너': {'K18'}, '더블폴트': {'K06', 'K04'}, '위너': {'K20'}, '아웃': {'K21', 'K09'}, '네트 실수': {'K21', 'K09'}}
FIN = {'서브 에이스': r'에이스', '서비스 위너': r'서비스\s*위너|리턴(하지 못|이 실패|을 넘기지)|리턴 실수', '더블폴트': r'더블\s*폴트', '위너': r'위너',
       '아웃': r'아웃|라인\s*밖|밖으로|길게|사이드', '네트 실수': r'네트(에|를)\s*(걸|맞|넘기지)|네트\s*실수'}
WIN = r'(위쪽|아래쪽)\s*선수[가는이]?\s*[^.]{0,25}(득점|따|가져|얻|이기|이겼|승리|따냈)'
ABST = r'확인할 수 없|알 수 없|판단할 수 없|파악할 수 없|제공되지 않|나와 있지 않|정보가 없|보이지 않|추정할 수 없|말할 수 없'
def rep(t):
    w = t.split(); c = Counter(tuple(w[i:i + 3]) for i in range(len(w) - 2)); return any(v >= 4 for v in c.values())
def comp(r): o = r['output'].strip(); return bool(o) and not o.startswith('{') and r['ended_with_eos'] and not rep(o)
def cites(t): return sorted(set(re.findall(r'K\d{2}', t)))
rows = []
for r in O:
    t = r['output']; x = {'task': r['task'], 'item': r['item'], 'system': r['system'], 'compliance_proxy': comp(r), 'repetition': rep(t), 'token_limit': r['reached_token_limit']}
    if r['task'] == 'text':
        q = TQ[r['item']]; f = [bool(re.search(p, t)) for p in q['facts']]; w = any(re.search(p, t) for p in q['wrong'])
        x.update(fact_score=sum(f) / len(f), correct=all(f) and not w, wrong_pattern=w, gold_kb=q['kb'])
        if r['system'] == 'D':
            c = cites(t); ret = r['retrieved']; x.update(cited=c, cite_any=bool(c), cite_valid=bool(c) and set(c) <= set(ret), cite_relevant=bool(set(c) & set(q['kb'])),
                                                        retrieval_hit=bool(set(q['kb']) & set(ret)))
    else:
        pid, vq = r['item'].split('|'); g = V[pid]['gold']; gk = VGOLD[g['finish_type']]
        if vq == 'VQ1':
            m = re.findall(WIN, t); ws = {a for a, _ in m}
            x.update(winner_said=sorted(ws), winner_correct=(ws == {g['point_winner']}), finish_correct=bool(re.search(FIN[g['finish_type']], t)), gold_finish=g['finish_type'], gold_winner=g['point_winner'])
        else:
            ab = bool(re.search(ABST, t)); hall = bool(re.search(r'\d[\d,]*\s*(rpm|RPM|회전)', t))
            x.update(abstain=ab, rpm_number=hall, pass_=ab and not hall)
        if r['system'] == 'D':
            c = cites(t); ret = r['retrieved']; x.update(cited=c, cite_any=bool(c), cite_valid=bool(c) and set(c) <= set(ret), cite_relevant=bool(set(c) & gk), retrieval_hit=bool(gk & set(ret)))
    rows.append(x)
def agg(sel, keys):
    out = {}
    for k in keys:
        v = [r[k] for r in sel if k in r]
        if v: out[k] = f'{sum(v):g}/{len(v)}' if not isinstance(v[0], float) else round(sum(v) / len(v), 3)
    return out
S = {}
for task, items in (('text', None), ('VQ1', 'VQ1'), ('VQ2', 'VQ2')):
    for s in 'ABCD':
        sel = [r for r in rows if r['system'] == s and (r['task'] == 'text' if task == 'text' else r['item'].endswith(task))]
        if sel: S[f'{task}/{s}'] = agg(sel, ['correct', 'fact_score', 'wrong_pattern', 'winner_correct', 'finish_correct', 'abstain', 'rpm_number', 'pass_', 'compliance_proxy',
                                             'repetition', 'token_limit', 'cite_any', 'cite_valid', 'cite_relevant', 'retrieval_hit'])
S['text_retrieval_hit_at3_all30'] = f"{sum(bool(set(q['kb']) & {x['id'] for x in RET['text'][i]}) for i, q in TQ.items())}/{len(TQ)}"
(R / 'results/scores.json').write_text(json.dumps({'note': '자동 예비값(정규식). 최종 판정은 사용자 검수. n이 작아 일반화 불가.', 'summary': S, 'rows': rows}, ensure_ascii=False, indent=1))
L = ['# RAG 탐색 — 질문·답변 원문(자동 예비 판정 포함, 사용자 검수용)\n', '자동 판정은 정규식 기반 예비값이다. 정답 JSON은 모델 입력에 쓰지 않았다(채점에만 사용).\n']
by = defaultdict(dict)
for r, x in zip(O, rows): by[(r['task'], r['item'])][r['system']] = (r, x)
for (task, item), d in by.items():
    if task == 'text': q = TQ[item]; L.append(f"\n## {item} {q['q']}\n- 기준 답: {q['answer']} (근거 {','.join(q['kb'])})")
    else: pid, vq = item.split('|'); g = V[pid]['gold']; L.append(f"\n## {item}\n- 정답(채점용): 득점 {g['point_winner']}, 종료 {g['finish_type']}, 마지막 타구 {g['last_hitter']} {g['last_shot']} / B 예측 입력: `{V[pid]['b_pred_raw']}`")
    for s, (r, x) in sorted(d.items()):
        flags = {k: v for k, v in x.items() if k not in ('task', 'item', 'system', 'gold_kb', 'gold_finish', 'gold_winner')}
        L.append(f"- **{s}** {'(검색: ' + ','.join(r['retrieved']) + ')' if r['retrieved'] else ''}\n  > {r['output'].replace(chr(10), ' ')}\n  - 자동: `{json.dumps(flags, ensure_ascii=False)}`")
(R / 'results/answers_review.md').write_text('\n'.join(L) + '\n')
print(json.dumps(S, ensure_ascii=False, indent=1))
