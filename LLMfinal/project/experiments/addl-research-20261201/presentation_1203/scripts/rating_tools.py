"""블라인드 판정표 도구(CPU). 판정 기준 = qa/EVAL_CRITERIA_PREREG.md(개정 1). 기존 판정표·대응표는 수정하지 않는다.
usage:
  rating_tools.py aggregate <rating_sheet.csv> <rating_key.csv> <out_prefix> [--partial]
      → <out_prefix>.json/.md : 체계(대응표로 복원)×질문별 평균·합계. 빈 칸이 있으면 거부(--partial 이면 채운 행만, '부분 집계' 표시)
  rating_tools.py build-m1 <qa_outputs_m1.jsonl> <out_dir>
      → <out_dir>/rating_sheet_m1.csv(빈 판정표, Q1–Q5 × 8클립, 답변 표지 'C'), rating_key_m1.csv(C→m1). 있으면 거부.
판정 열(개정 1): 질문 준수(0-2) / 5항목 사실: 정답 수 / 5항목 사실: 오답 수 / 판단 불가 진술 수 / 테니스 용어 사용 수 / 테니스 용어 명백한 오용 수 / 메모"""
import csv, json, sys, collections as C
from pathlib import Path
COLS = ['질문 준수(0-2)', '5항목 사실: 정답 수', '5항목 사실: 오답 수', '판단 불가 진술 수', '테니스 용어 사용 수', '테니스 용어 명백한 오용 수']
QS = ['Q1_server', 'Q2_winner', 'Q3_last_shot', 'Q4_flow', 'Q5_expert']


def aggregate(sheet, key, prefix, partial):
    S = list(csv.DictReader(open(sheet, encoding='utf-8-sig'))); K = {(r['clip'], r['question'], r['answer_label']): r['system'] for r in csv.DictReader(open(key, encoding='utf-8-sig'))}
    blank = [r for r in S if any((r.get(c) or '').strip() == '' for c in COLS)]
    if blank and not partial: raise SystemExit(f'빈 칸 있는 행 {len(blank)}/{len(S)} — 판정을 마친 뒤 실행(또는 --partial)')
    bad = [r for r in S if (r.get(COLS[0]) or '').strip() not in ('', '0', '1', '2')]
    if bad: raise SystemExit(f'질문 준수 값은 0·1·2 만 허용: {len(bad)}행')
    agg = C.defaultdict(lambda: C.defaultdict(list))
    for r in S:
        if r in blank: continue
        s = K[(r['clip'], r['question'], r['answer_label'])]
        for c in COLS:
            v = float(r[c]); agg[(s, r['question'])][c].append(v); agg[(s, 'ALL')][c].append(v)
    out = {'sheet': str(sheet), 'rows_total': len(S), 'rows_used': len(S) - len(blank), 'partial': bool(blank),
           'note': '연구자 1인 판정. 판정 전에 일부 모델별 사례·자동 지표가 공유되어 완전한 블라인드가 아니다. 정답 5항목과 대조할 수 없는 진술은 오답이 아니라 판단 불가로 센다.',
           'by_system_question': {f'{s}|{q}': {**{f'{c} 평균': round(sum(v) / len(v), 3) for c, v in d.items()}, **{f'{c} 합계': sum(v) for c, v in d.items()}, 'n': len(d[COLS[0]])} for (s, q), d in sorted(agg.items())}}
    Path(prefix + '.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
    md = [f"# 블라인드 판정 집계 ({'부분 집계 ' + str(out['rows_used']) + '/' + str(len(S)) if blank else '전체 ' + str(len(S)) + '행'})", '', f"- {out['note']}", '',
          '| 체계 | 질문 | n | ' + ' | '.join(f'{c} 평균' for c in COLS) + ' |', '|' + '---|' * (3 + len(COLS))]
    for k, v in out['by_system_question'].items():
        s, q = k.split('|'); md.append(f'| {s} | {q} | {v["n"]} | ' + ' | '.join(str(v[f"{c} 평균"]) for c in COLS) + ' |')
    Path(prefix + '.md').write_text('\n'.join(md)); print('\n'.join(md))


def build_m1(src, outd):
    outd = Path(outd); sh, ky = outd / 'rating_sheet_m1.csv', outd / 'rating_key_m1.csv'
    if sh.exists() or ky.exists(): raise SystemExit('M1 판정표 이미 있음 — 덮어쓰지 않음')
    R = [json.loads(l) for l in open(src) if l.strip()]; order = []
    for r in R:
        if r['clip_id'] not in order: order.append(r['clip_id'])
    outd.mkdir(parents=True, exist_ok=True)
    with open(sh, 'w', encoding='utf-8-sig', newline='') as f, open(ky, 'w', encoding='utf-8-sig', newline='') as g:
        w = csv.writer(f); w.writerow(['clip', 'question', 'answer_label', 'answer'] + COLS + ['메모']); k = csv.writer(g); k.writerow(['clip', 'question', 'answer_label', 'system'])
        for r in R:
            if r['question'] not in QS: continue
            n = order.index(r['clip_id']) + 1; w.writerow([n, r['question'], 'C', r['output']] + [''] * (len(COLS) + 1)); k.writerow([n, r['question'], 'C', r['system']])
    print('rows', sum(1 for _ in open(sh, encoding='utf-8-sig')) - 1, sh)


if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'aggregate': aggregate(sys.argv[2], sys.argv[3], sys.argv[4], '--partial' in sys.argv)
    elif m == 'build-m1': build_m1(sys.argv[2], sys.argv[3])
    else: raise SystemExit(m)
