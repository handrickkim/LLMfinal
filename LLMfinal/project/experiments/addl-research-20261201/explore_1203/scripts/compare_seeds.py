"""seed 42 ↔ 43 사후 탐색 분석 비교(CPU, 읽기만). 같은 사전 고정 규칙(PREREG.md)의 두 결과 analysis.json 을 나란히 놓는다. 새 계산·새 조합 없음.
usage: compare_seeds.py <s42/analysis.json> <s43/analysis.json> <out.md>"""
import json, sys
from pathlib import Path
a, b = (json.loads(Path(p).read_text()) for p in sys.argv[1:3]); out = Path(sys.argv[3])
if out.exists(): raise SystemExit(f'{out} 이미 있음 — 덮어쓰지 않음')
assert a['prereg_sha256'] == b['prereg_sha256'], '사전 고정 문서가 다름'
S = (a, b); sd = [f"s{x['seed']}" for x in S]
lab = lambda r, k: next(n for n in r['ensemble']['point'] if n.startswith(k))
L = [f'# seed 비교: B·D 결합과 해설 생략 정책 ({sd[0]} ↔ {sd[1]}, val-B 680)', '',
     '> 공식 모델 선정과 분리된 사후 탐색 분석. 같은 사전 고정 규칙(PREREG sha256 ' + a['prereg_sha256'][:12] + '…)과 같은 스크립트로 계산한 두 결과를 나란히 놓았다. seed 2개로 안정성을 입증했다고 주장하지 않는다.',
     '- 타구 수 생략(P1)의 정확도 향상은 말하는 정보를 줄인 효과이며 모델 인식 성능 개선이 아니다.', '',
     '## 1. B·D 결합', '', '| 지표 | ' + ' | '.join(f'B {s} | BD {s} | BD−B {s} [95% CI]' for s in sd) + ' |', '|---' * 7 + '|']
for kk in ['득점자 MF1', '마지막 타구 MF1', '5항목', '해설 사실', '백핸드 F1']:
    row = []
    for r in S:
        d = next(v for n, v in r['ensemble']['diff'].items() if n.startswith('BD') and '− B_' in n)[kk]
        row += [f"{r['ensemble']['point'][lab(r, 'B_')][kk]:.3f}", f"{r['ensemble']['point'][lab(r, 'BD')][kk]:.3f}", f"{d['diff']:+.3f} {d['ci95']}"]
    L.append(f'| {kk} | ' + ' | '.join(row) + ' |')
L += ['', '| 항목 | ' + ' | '.join(f'결합 모순 클립 {s} | v2 항목 버림 {s}' for s in sd) + ' |', '|---|---|---|---|---|']
L.append('| BD | ' + ' | '.join(f"{r['contradictions'][lab(r, 'BD')]['모순 클립']} | {r['contradictions'][lab(r, 'BD')]['v2 충돌 처리로 항목 버림']}" for r in S) + ' |')
L += ['', '오류 중복(B vs D): ' + '; '.join(f"{s} 득점자 P(D오답|B오답) {r['error_overlap_B_D']['득점자']['P(D 오답|B 오답)']}, 마지막 타구 Jaccard {r['error_overlap_B_D']['마지막 타구']['오류 Jaccard']}" for s, r in zip(sd, S)),
      '', '## 2. 해설 신뢰성 주요 비교: 현재 v2(P0) ↔ 타구 수 생략(P1), B 출력', '',
      '| 지표 | ' + ' | '.join(f'P0 {s} | P1 {s} | P1−P0 {s} [95% CI]' for s in sd) + ' |', '|---' * 7 + '|']
for kk in ['사실정확(전체기준)', '치명오류율(전체)', '정보제공률', '제공률']:
    row = []
    for r in S:
        p = r['policies']; d = p['diff_vs_P0']['P1 타구 수 생략'][kk]
        row += [f"{p['point']['P0 현재 v2'][kk]:.3f}", f"{p['point']['P1 타구 수 생략'][kk]:.3f}", f"{d['diff']:+.3f} {d['ci95']}"]
    L.append(f'| {kk} | ' + ' | '.join(row) + ' |')
L += ['', '보조(모델 2개 필요, 주요 비교 아님) P4: ' + '; '.join(f"{s} 제공률 {r['policies']['point']['P4 P3 + 불일치 항목 생략']['제공률']:.3f}, 치명오류율 {r['policies']['point']['P4 P3 + 불일치 항목 생략']['치명오류율(전체)']:.3f}" for s, r in zip(sd, S))]
out.parent.mkdir(parents=True, exist_ok=True); out.write_text('\n'.join(L) + '\n'); print('\n'.join(L))
