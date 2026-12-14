"""CPU 정리: 텍스트 평가표·오판 정정안(별도 파일)·지식베이스 검수표. 기존 results/ 는 읽기만 한다(덮어쓰지 않음)."""
import csv, json
from pathlib import Path
R = Path(__file__).resolve().parents[1]; OUT = R / 'review_1205'
O = [json.loads(l) for l in (R / 'results/outputs.jsonl').read_text().splitlines()]
S = json.loads((R / 'results/scores.json').read_text())['rows']
TQ = {q['id']: q for q in json.loads((R / 'materials/eval_text_q30.json').read_text())['questions']}
KB = json.loads((R / 'materials/kb_v0.json').read_text())['items']
# Claude 사후 판독 제안(12-05, 출력 확인 후). O=정답, P=부분(핵심 일부 또는 핵심 정확+오류 추가), X=오답·보류. err=명백한 사실 오류 포함. 최종은 사용자 검수.
L = {
 'T01': ('X','X','O', {}, 'B 반복'), 'T02': ('X','X','O', {}, 'D 불필요한 보류 문구'), 'T03': ('X','X','O', {}, 'A·B 판단 보류'),
 'T04': ('X','X','P', {'A','B'}, 'A "유효한 서비스로 인정되지 않음", B "유효, 게임 계속" 오정보. D 렛은 맞으나 재서브 미언급·자기모순 보류'),
 'T05': ('P','X','O', {}, 'A 결론("폴트 사실은 변하지 않음")은 맞으나 정규식 미일치·보류 덧붙임 [자동 오판: 누락]'),
 'T06': ('X','X','O', {'A','B'}, 'A·B 더블폴트="두 선수가 동시에 포인트" 오정보, 오류 패턴 미검출'),
 'T07': ('X','X','O', {'A','B'}, 'A·B 카드 게임 의미로 답함. D 정답인데 사실2 정규식이 "대지도 못"을 못 잡음 [자동 오판: 누락]'),
 'T08': ('X','X','P', {'A','D'}, 'D 핵심 구분은 맞으나 "[K20]…서브로 득점이 되는 경우 에이스라고 부르지 않습니다" 근거 왜곡(K20과 반대)'),
 'T09': ('X','X','O', {}, ''), 'T10': ('X','X','X', {}, 'D는 K09를 오독하고 판단 보류 — "인"이 우연히 일치해 정답 처리 [자동 오판: 과대]'),
 'T11': ('P','X','O', {'A','B'}, 'A 순서는 맞으나 "40-40 이후 다시 0,15,30…" 오정보 추가 [자동 오판: 과대]. B 1,2,3점… 오정보'),
 'T12': ('X','X','O', {'A','B'}, 'A·B 듀스를 다른 게임 개념으로 설명'), 'T13': ('X','X','O', {'A','B'}, 'A·B "10점 이상" 오정보'),
 'T14': ('X','X','O', {'A','B'}, 'A·B 무관·오정보'), 'T15': ('X','X','O', {}, 'A·B 무관 답변'),
 'T16': ('P','O','O', {}, 'A "7-5 또는 7-6 등 2점 차" 혼동, 타이브레이크 언급은 질문 반복 [자동 오판: 과대]'),
 'T17': ('O','P','O', {}, 'B "3세트가 반드시 승리 조건이 아님" 자기모순 [자동 오판: 과대]'),
 'T18': ('X','X','O', {}, ''), 'T19': ('X','X','O', {}, ''), 'T20': ('X','X','O', {'A'}, 'A 프로그래밍 중단점으로 답함'),
 'T21': ('X','X','O', {'A','B'}, 'A 야구 용어, B "분류되지 않음"'), 'T22': ('X','X','O', {}, 'A·B 반복 붕괴'),
 'T23': ('X','X','O', {'A','B'}, 'A·B "로브는 타구가 아님/옷"'), 'T24': ('X','X','O', {}, ''), 'T25': ('X','X','O', {}, 'A·B 회전 설명 부정확'),
 'T26': ('X','X','O', {'B'}, ''), 'T27': ('X','X','O', {'A','B'}, 'A·B 위너="게임을 이긴 선수"'),
 'T28': ('X','X','O', {'A','B'}, 'A·B 프로그래밍 오류 개념'), 'T29': ('O','O','O', {}, ''),
 'T30': ('X','X','O', {'A','B'}, 'A "1.07미터"인데 "3피트"가 일치해 정답 처리 [자동 오판: 과대]. 오류 패턴이 "미터" 표기를 못 잡음'),
}
idx = {(r['item'], r['system']): (r, x) for r, x in zip(O, S) if r['task'] == 'text'}
rows = []
for t, q in TQ.items():
    for i, s in enumerate('ABD'):
        r, x = idx[(t, s)]; lab = L[t]
        rows.append({'id': t, 'question': q['q'], 'reference': q['answer'], 'gold_kb': ','.join(q['kb']), 'system': s, 'answer': r['output'].replace('\n', ' '),
                     'auto_correct': 'O' if x['correct'] else 'X', 'auto_fact_score': round(x['fact_score'], 2), 'auto_wrong_pattern': x['wrong_pattern'],
                     'cited': ','.join(x.get('cited', [])) if s == 'D' else '', 'retrieved': ','.join(r['retrieved'] or []),
                     'posthoc_label': lab[i], 'posthoc_factual_error': s in lab[3], 'posthoc_note': lab[4],
                     'auto_misjudged': (lab[i] == 'O') != x['correct']})
with open(OUT / '01_text_eval_table.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
md = ['# 텍스트 평가 30문항 — 질문·기준 정답·A/B/D 답변·자동 판정\n', '자동 판정 = 사전 고정 score_rag.py 결과(results/scores.json, 변경 없음). "사후" 열은 Claude 판독 제안(출력 확인 후, 사용자 검수 전).',
      'A 원본 / B B_s42_e2 / D 원본+RAG. 텍스트 평가에서 C=A(입력 동일). 전체 열은 01_text_eval_table.csv.\n']
for t, q in TQ.items():
    md.append(f"\n## {t}. {q['q']}\n- 기준 정답: {q['answer']} (근거 {','.join(q['kb'])})\n\n| 시스템 | 답변 | 자동 | 사실점수 | 사후 | 비고 |\n|---|---|---|---|---|---|")
    for r in [x for x in rows if x['id'] == t]:
        flag = ' ⚠자동 오판' if r['auto_misjudged'] else ''
        md.append(f"| {r['system']}{' (인용 ' + r['cited'] + ')' if r['cited'] else ''} | {r['answer'].replace('|', '/')} | {r['auto_correct']} | {r['auto_fact_score']} | {r['posthoc_label']}{' ·오정보' if r['posthoc_factual_error'] else ''}{flag} | |")
    if L[t][4]: md.append(f"\n비고: {L[t][4]}")
(OUT / '01_text_eval_table.md').write_text('\n'.join(md) + '\n')
# 정정 점수(별도)
agg = {}
for s in 'ABD':
    sel = [r for r in rows if r['system'] == s]
    agg[s] = {'auto_correct(사전 등록)': sum(r['auto_correct'] == 'O' for r in sel), 'auto_wrong_pattern(사전 등록)': sum(r['auto_wrong_pattern'] for r in sel),
              'posthoc_O': sum(r['posthoc_label'] == 'O' for r in sel), 'posthoc_P': sum(r['posthoc_label'] == 'P' for r in sel), 'posthoc_X': sum(r['posthoc_label'] == 'X' for r in sel),
              'posthoc_factual_error': sum(r['posthoc_factual_error'] for r in sel), 'auto_misjudged': [r['id'] for r in sel if r['auto_misjudged']]}
json.dump({'status': '사후 정정안(Claude, 12-05, 출력 확인 후). 공식 사전 등록 결과(results/scores.json)와 별개이며 이를 대체하지 않음. 사용자 검수 전.', 'summary': agg,
           'labels': {t: {'A': v[0], 'B': v[1], 'D': v[2], 'factual_error': sorted(v[3]), 'note': v[4]} for t, v in L.items()}},
          open(OUT / '02_text_posthoc_scores.json', 'w'), ensure_ascii=False, indent=1)
# KB 검수표
with open(OUT / '03_kb_review.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['id', 'title', 'source', 'text', 'used_by_questions', '검수_정확성(O/수정/삭제)', '검수_출처확인', '검수_메모'])
    for k in KB: w.writerow([k['id'], k['title'], k['source'], k['text'], ','.join(t for t, q in TQ.items() if k['id'] in q['kb']), '', '', ''])
md = ['# 지식베이스 kb_v0 검수표 (30항목, 임시 연구 자료)\n', '- 모든 설명은 실험자가 직접 작성한 사실 중심 요약이다(원문 복제 없음). 출처가 "ITF 규칙 N"이면 ITF Rules of Tennis 해당 조항을 요약한 것이고, "용어(연구자 작성, 대조 필요)"이면 규칙서에 정의가 없는 관용 용어라 별도 대조가 필요하다.',
      '- 검수 칸은 비어 있다(03_kb_review.csv에 기입). 사용 문항 = 이 항목을 정답 근거로 삼은 평가 문항.\n', '| ID | 제목 | 출처 | 설명 | 사용 문항 |', '|---|---|---|---|---|']
for k in KB: md.append(f"| {k['id']} | {k['title']} | {k['source']} | {k['text']} | {','.join(t for t, q in TQ.items() if k['id'] in q['kb'])} |")
src = {}
for k in KB: src.setdefault('ITF 규칙' if k['source'].startswith('ITF') else '용어(대조 필요)', []).append(k['id'])
md.append('\n## 출처 구분\n' + '\n'.join(f'- {a}: {len(b)}항목 ({", ".join(b)})' for a, b in src.items()))
(OUT / '03_kb_review.md').write_text('\n'.join(md) + '\n')
print(json.dumps(agg, ensure_ascii=False, indent=1)); print({a: len(b) for a, b in src.items()})
