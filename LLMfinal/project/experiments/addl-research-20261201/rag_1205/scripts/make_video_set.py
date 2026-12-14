"""영상 평가 세트(ZA 1세트 10포인트) 구성 — CPU, 읽기만. 정답은 채점용으로만 저장하고 모델 입력에는 B_s42_e2 실제 예측만 쓴다.
선정 규칙(사전 고정): eval_za 짝지은 30포인트(모두 tIoU 1.0) 중 종료 유형별로 포인트 번호 순 첫 번째·마지막(서비스 위너·더블폴트는 1개)."""
import json, hashlib, re
from pathlib import Path
import cv2, numpy as np
A = Path(__file__).resolve().parents[2]; P = A.parents[1]
J = P / 'inference-web-20261201/final_test_1204/jobs/ffd71f540b45'
G = {json.loads(l)['clip_id']: json.loads(l) for l in open(P / 'datasets/gold-match-zverev-alcaraz-20261124-153323-65b8b315/match_points_reviewed.jsonl')}
rows = {r['gold_id']: r for r in json.loads((A / 'service_1204/results/eval_za.json').read_text())['sets']['set_01']['rows']}
by = {}
for gid in sorted(rows, key=lambda g: int(g.split('P')[-1])):
    by.setdefault(G[gid]['finish_type'], []).append(gid)
SEL = []
for ft, L in sorted(by.items()):
    SEL += [L[0]] if ft in ('서비스 위너', '더블폴트') or len(L) == 1 else [L[0], L[-1]]
job = json.loads((J / 'job.json').read_text()); fps = job['video']['fps']; nfr = job['video']['frames']
sha = lambda b: hashlib.sha256(b).hexdigest()
out = []
for gid in sorted(SEL, key=lambda g: int(g.split('P')[-1])):
    r = rows[gid]; g = G[gid]; d = sorted((J / 'frames').glob(f"{r['point_id']}_r*"))[-1]
    fr = []
    for f in sorted(d.glob('*.png')):
        b = f.read_bytes(); rgb = cv2.cvtColor(cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
        i = int(re.search(r'_(\d+)\.png$', f.name).group(1)); fr.append({'file': str(f), 'source_index': i, 'time_seconds': round(i / fps, 3), 'png_sha256': sha(b), 'rgb_sha256': sha(rgb.tobytes())})
    seq = g['shot_sequence'] or []
    pr = json.loads((J / 'point_results' / f"{r['point_id']}.json").read_text())
    out.append({'id': gid, 'point_id': r['point_id'], 'manifest': {'frames': fr, 'source_frames': nfr, 'source_fps': fps},
                'b_pred_raw': pr['raw_output'], 'b_pred': pr['match_info'],
                'gold': {'server': g['server_position'], 'point_winner': g['point_winner'], 'finish_type': g['finish_type'], 'shot_count': g['shot_count'],
                         'last_shot': (seq[-1].get('shot') if seq else None), 'last_hitter': (seq[-1].get('player_position') if seq else None)}})
(A / 'rag_1205/materials/eval_video_za10.json').write_text(json.dumps({'status': '임시 연구 자료(v0). 정답은 채점 전용. 모델 입력 = 프레임 + (C·D) B_s42_e2 실제 예측 raw_output.', 'selection_rule': __doc__, 'points': out}, ensure_ascii=False, indent=1))
print([(o['id'], o['gold']['finish_type'], len(o['manifest']['frames']), o['b_pred_raw']) for o in out])
