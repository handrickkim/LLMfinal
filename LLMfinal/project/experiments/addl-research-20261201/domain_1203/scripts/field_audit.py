"""TennisVL 원본 필드 감사(CPU, 읽기만). 대상: 공식 train 분할 rallies_train.jsonl에서 test-B 380클립을 뺀 것(test-B 메타는 읽은 즉시 버림).
TennisVL test 분할(최종 전용)은 읽지 않는다. usage: field_audit.py → domain_1203/results/field_audit.json (있으면 거부)
- 필드별 데이터 수·결측률(샷 단위/클립 단위), 포인트 여부(첫 서브 폴트 클립 구분)
- 참조 해설(commentary_en)의 정보 유형: 키워드 규칙(사전 정의, 아래 CAT)으로 문장 단위 존재 여부 → 영상만으로 확인 불가한 외부 정보 비율 추정(규칙 기반 근사)."""
import json, re, random, collections as Cn
from pathlib import Path
A = Path(__file__).resolve().parents[2]; X = A.parent; OUT = A / 'domain_1203/results/field_audit.json'
if OUT.exists(): raise SystemExit(f'{OUT} 이미 있음 — 덮어쓰지 않음')
TB = {json.loads(l)['clip_id'] for l in open(A / 'protocol/test_B_ids.jsonl')}
R = []
for l in open(X / 'tennisvl-integration-20261127/meta/rallies_train.jsonl'):
    r = json.loads(l)
    if Path(r['video']).stem not in TB: R.append(r)
n = len(R); S = [s for r in R for s in r['meta']['rally']]
def miss(vals): return {'n': len(vals), 'missing': sum(v in (None, '', 'null', []) for v in vals), 'missing_rate': round(sum(v in (None, '', 'null', []) for v in vals) / max(len(vals), 1), 4)}
strokes = [s for s in S if s['type'] in ('stroke', 'return')]; serves = [s for s in S if 'serve' in s['type']]
last = [r['meta']['rally'][-1] for r in R if r['meta']['rally']]
po = [r['meta'].get('point_outcome') for r in R]
fault1 = sum(1 for r in R if len(r['meta']['rally']) == 1 and r['meta']['rally'][0]['type'] == 'first serve' and r['meta']['rally'][0]['shot_outcome'] != 'in')
F = {
 'clips(train − test-B)': n, 'matches': len({r['match_id'] for r in R}), 'first_serve_fault_clips(포인트 아님 추정)': fault1, 'shots': len(S), 'excluded_test_B_clips': len(TB),
 'point_outcome(종료 원인)': {**miss(po), 'dist': dict(Cn.Counter((p or 'None').split()[-1] for p in po))},
 'rally(전체 타구 순서)': {'len_dist': dict(sorted(Cn.Counter(len(r['meta']['rally']) for r in R).items())), 'empty': sum(not r['meta']['rally'] for r in R)},
 'type(타구 종류)': {**miss([s['type'] for s in S]), 'dist': dict(Cn.Counter(s['type'] for s in S))},
 'wing(포/백, 서브 제외)': {**miss([s['wing'] for s in strokes]), 'dist': dict(Cn.Counter(s['wing'] for s in strokes))},
 'technique(서브 제외)': {**miss([s['technique'] for s in strokes]), 'dist': dict(Cn.Counter(s['technique'] for s in strokes))},
 'direction_rough(스트로크 방향)': {**miss([s['direction_rough'] for s in strokes]), 'dist': dict(Cn.Counter(s['direction_rough'] for s in strokes))},
 'direction_rough(서브 방향)': {**miss([s['direction_rough'] for s in serves]), 'dist': dict(Cn.Counter(s['direction_rough'] for s in serves))},
 'shot_outcome(위너·실수 유형)': {**miss([s['shot_outcome'] for s in S]), 'dist_last_shot': dict(Cn.Counter(s['shot_outcome'] for s in last))},
 'hitter_pos_xy': miss([s['hitter_pos_xy'] for s in S]), 'opponent_pos_xy': miss([s['opponent_pos_xy'] for s in S]),
 'bounce_pos_xy': miss([s['bounce_pos_xy'] for s in S]), 'hitter_pos_rough': miss([s['hitter_pos_rough'] for s in S]),
 'approach_net': {'n': len(S), 'true': sum(bool(s['approach_net']) for s in S)},
 'score_state(점수)': {'complete': sum(all(k in r['meta']['score_state'] for k in ('sets', 'games_in_current_set', 'points_in_current_game')) for r in R)},
 'commentary_en': miss([r.get('commentary_en') for r in R]),
}
# 참조 해설 정보 유형 (규칙 기반 근사; 영어 키워드, 대소문자 무시)
CAT = {
 '점수·경기 상황(메타/점수판)': r"\b(love|deuce|advantage|break point|set point|match point|game point|tie-?break|\d{1,2}[-–]\d{1,2}|\d{1,2}[-–]all|30|40|15|hold|holds|broken|break)\b",
 '선수 이름': None,
 '통계·기록·순위(외부)': r"(%|percent|\bstat|first[- ]serve percentage|\baces?\b.*\b(today|so far|match)|this tournament|career|ranked|ranking|world no|head[- ]to[- ]head|h2h|season|title|grand slam|record)",
 '심리·흐름·의도(확인 불가)': r"\b(pressure|momentum|confiden|frustrat|nerv|mindset|composure|crowd|emotion|belief|hungry|desperate|statement|wants|trying to|look(s|ing)? to|plan|strategy|tactic)",
 '타구 기술·방향(영상/메타)': r"\b(forehand|backhand|slice|volley|lob|drop ?shot|smash|overhead|cross-?court|down the line|inside[- ]out|inside[- ]in|wide|body|the t\b|kick|approach)",
 '결과(위너/실수/에이스)': r"\b(winner|error|unforced|forced|ace|double fault|net|long|out|wide)\b",
}
rng = random.Random(20261203); hits = Cn.Counter(); ex = {}
for r in R:
    t = r.get('commentary_en') or ''; names = {w.lower() for p in ('player_1', 'player_2') for w in r['meta']['match_info'][p]['name'].split() if len(w) > 2}
    flags = {}
    for k, pat in CAT.items():
        flags[k] = any(w.lower() in names for w in re.findall(r"[A-Za-z]+", t)) if pat is None else bool(re.search(pat, t, re.I))
    for k, v in flags.items(): hits[k] += v
    ext = flags['점수·경기 상황(메타/점수판)'] or flags['선수 이름'] or flags['통계·기록·순위(외부)'] or flags['심리·흐름·의도(확인 불가)']
    hits['외부·확인불가 정보 1개 이상'] += ext; hits['통계 또는 심리(점수·이름 제외)'] += flags['통계·기록·순위(외부)'] or flags['심리·흐름·의도(확인 불가)']
F['commentary_info_types(clip 비율, 규칙 근사)'] = {k: round(v / n, 4) for k, v in hits.items()}
F['commentary_samples(seed 20261203, 12개)'] = [{'clip': Path(r['video']).stem, 'text': r['commentary_en'], 'point_outcome': r['meta'].get('point_outcome'),
                                                 'score_points': r['meta']['score_state']['points_in_current_game'], 'rally_len': len(r['meta']['rally'])} for r in rng.sample(R, 12)]
OUT.write_text(json.dumps(F, ensure_ascii=False, indent=1)); print(json.dumps({k: v for k, v in F.items() if k != 'commentary_samples(seed 20261203, 12개)'}, ensure_ascii=False, indent=1)[:6000])
