"""발표용 대표 클립 사전 선정(CPU, 읽기만). 모델 예측·출력은 읽지 않는다(정답 층화 + 고정 seed 무작위).
usage: select_qa_clips.py   → qa/qa_clips.json (있으면 거부)
- 원천: protocol/val_B.jsonl 680(모델 선정에 쓴 val-B; test-B는 쓰지 않음). TennisVL 참조 해설(commentary_en)은 원본 메타에서 붙인다.
- 층(정답 기준, 8개): 서브 종료 2, 랠리 종료·마지막 포핸드 3, 랠리 종료·마지막 백핸드 3. 각 층에서 seed 20261203 셔플 순서로 뽑고, 경기 중복은 건너뛴다.
- 성공·실패 사례는 고르지 않는다(예측을 보지 않으므로 결과에 따라 자연히 섞인다)."""
import json, random
from pathlib import Path
A = Path(__file__).resolve().parents[2]; X = A.parent; OUT = A / 'presentation_1203/qa/qa_clips.json'
if OUT.exists(): raise SystemExit(f'{OUT} 이미 있음 — 덮어쓰지 않음')
SEED = 20261203; STRATA = [('서브 종료', None, 2), ('랠리 종료', '포핸드', 3), ('랠리 종료', '백핸드', 3)]
R = [json.loads(l) for l in open(A / 'protocol/val_B.jsonl')]
ids = {r['clip_id'] for r in R}; ref = {}
for f in sorted((X / 'tennisvl-integration-20261127/meta').glob('rallies_*.jsonl')):
    for l in open(f):
        m = json.loads(l); c = Path(m['video']).stem
        if c in ids: ref[c] = m.get('commentary_en')
rng = random.Random(SEED); used, pick = set(), []
for ph, ls, k in STRATA:
    pool = sorted(r['clip_id'] for r in R if r['target']['end_phase'] == ph and (ls is None or r['target']['last_shot'] == ls))
    rng.shuffle(pool); n = 0
    for c in pool:
        r = next(x for x in R if x['clip_id'] == c)
        if r['match_id'] in used or not ref.get(c): continue
        used.add(r['match_id']); pick.append({'clip_id': c, 'match_id': r['match_id'], 'stratum': f'{ph}/{ls or "-"}', 'gold': r['target'],
                                             'server_name': r.get('server_name'), 'returner_name': r.get('returner_name'), 'tennisvl_reference_en': ref[c]}); n += 1
        if n == k: break
OUT.write_text(json.dumps({'seed': SEED, 'source': 'protocol/val_B.jsonl', 'strata': STRATA, 'clips': pick}, ensure_ascii=False, indent=1))
print(len(pick), [p['clip_id'] for p in pick])
