"""SELECTION_PREREG.md 기준 그대로 Test-B 시연 클립 1개 추첨 (CPU·읽기 전용). 예측·평가 파일은 읽지 않는다."""
_WS = __import__('os').environ.get('TENNIS_WORKSPACE', '/path/to/workspace')  # public copy: was a server absolute path
import json, hashlib, random
from pathlib import Path
X = Path(_WS + '/tennis-commentary/experiments'); A = X / 'addl-research-20261201'; OUT = Path(__file__).resolve().parent
rd = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
cid = lambda r: r.get('clip_id') or r.get('clip') or r.get('id')
mid = lambda c: c.rsplit('_', 2)[0]
EXPOSED = '20250907-M-US_Open-F-Jannik_Sinner-Carlos_Alcaraz'
OTHER = {'B_train': A / 'B/data/train.jsonl', 'r1_train': X / 'tennisvl-qlora-20261128/data/train.jsonl', 'D_train': A / 'D/data/train.jsonl',
         'M1_train': A / 'M1/data/train.jsonl', 'TC_train': A / 'technique_1205/tc_exp/TC/data/train.jsonl', 'TS_train': A / 'technique_1205/tc_exp/TS/data/train.jsonl',
         'TC_eval': A / 'technique_1205/tc_exp/results/eval/TC__C1.jsonl', 'valB': A / 'protocol/val_B.jsonl', 'val340': X / 'tennisvl-qlora-20261128/data/val.jsonl'}
sets = {k: {cid(r) for r in rd(p)} for k, p in OTHER.items()}
msets = {k: {mid(c) for c in v} for k, v in sets.items()}
T = rd(A / 'testB/data/test.jsonl'); man = json.load(open(A / 'testB/data/frame_manifest.json'))['clips']
log = {'n_testB': len(T)}; cand = []
for r in T:
    c, m, t = r['clip_id'], r['match_id'], r['target']
    if m == EXPOSED: continue
    if any(c in s for s in sets.values()) or any(m in s for s in msets.values()): continue
    d = man[c]['source_frames'] / man[c]['source_fps']
    if not (5.0 <= d <= 15.0): continue
    if not (t['end_phase'] == '랠리 종료' and 3 <= t['shot_count'] <= 6 and t['last_shot'] in ('포핸드', '백핸드')): continue
    if not (A / f'pool/data/clips/{c}.mp4').exists(): continue
    cand.append(c)
cand.sort(); log['n_candidates'] = len(cand); log['candidate_matches'] = len({mid(c) for c in cand})
pick = random.Random(20261209).choice(cand); log['pick'] = pick
p = A / f'pool/data/clips/{pick}.mp4'; h = hashlib.sha256(p.read_bytes()).hexdigest()
row = next(r for r in T if r['clip_id'] == pick)
log.update(video=str(p), bytes=p.stat().st_size, sha256=h, manifest_sha256=man[pick]['video_sha256'], sha_match=h == man[pick]['video_sha256'],
           source_frames=man[pick]['source_frames'], fps=man[pick]['source_fps'], duration=man[pick]['source_frames'] / man[pick]['source_fps'],
           target=row['target'], server_name=row.get('server_name'), returner_name=row.get('returner_name'),
           overlap_clip={k: pick in s for k, s in sets.items()}, overlap_match={k: mid(pick) in s for k, s in msets.items()})
json.dump({'candidates': cand, **log}, open(OUT / 'selection_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(log, ensure_ascii=False, indent=1))
