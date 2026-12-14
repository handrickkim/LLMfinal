"""6항목(5항목 + 종료 원인 3종) 준비 분석(CPU, 읽기만). 학습·추론 없음. test-B·TennisVL test 분할은 읽지 않는다.
usage: finish_cause_prep.py → domain_1203/results/finish_cause_prep.json (있으면 거부)
대상: A 학습 3,113(tennisvl-qlora data/train.jsonl), B 학습 6,442(B/data/train.jsonl), val-B 680(protocol/val_B.jsonl). 원시 메타 = rallies_train.jsonl.
종료 원인 = 마지막 타구 shot_outcome ∈ {winner, forced-error, unforced-error} (labels.target 과 같은 원천, 같은 필터를 통과한 클립만 존재)."""
import json, collections as Cn
from pathlib import Path
A = Path(__file__).resolve().parents[2]; X = A.parent; OUT = A / 'domain_1203/results/finish_cause_prep.json'
if OUT.exists(): raise SystemExit(f'{OUT} 이미 있음 — 덮어쓰지 않음')
rd = lambda p: [json.loads(l) for l in open(p) if l.strip()]
META = {}
for l in open(X / 'tennisvl-integration-20261127/meta/rallies_train.jsonl'):
    r = json.loads(l); META[Path(r['video']).stem] = r['meta']
SETS = {'A_train': (X / 'tennisvl-qlora-20261128/data/train.jsonl', X / 'tennisvl-qlora-20261128/data/frame_manifest.json'),
        'B_train': (A / 'B/data/train.jsonl', A / 'B/data/frame_manifest.json'),
        'val_B': (A / 'protocol/val_B.jsonl', A / 'valB/data/frame_manifest.json')}
KO = {'winner': '위너', 'forced-error': '강요된 실수', 'unforced-error': '자책 실수'}
res = {}
for name, (dp, mp) in SETS.items():
    rows = rd(dp); man = json.loads(mp.read_text())['clips']; c = Cn.Counter(); x = Cn.defaultdict(Cn.Counter); exc = Cn.Counter(); fr = Cn.Counter(); gaps = []
    for r in rows:
        m = META.get(r['clip_id']); t = r['target']
        if m is None: exc['원시 메타 없음'] += 1; continue
        ral = m['rally']; last = ral[-1]; oc = last['shot_outcome']
        if oc not in KO: exc[f'마지막 결과 {oc}'] += 1; continue
        k = KO[oc]; c[k] += 1
        S = m['score_state']['server']; srv_pos = t['server']; oth = '아래쪽' if srv_pos == '위쪽' else '위쪽'
        hit_pos = srv_pos if last['hitter'] == S else oth
        consistent = (t['point_winner'] == hit_pos) == (oc == 'winner'); x['득점자 일관성'][consistent] += 1
        x['종료 국면 × 원인'][f"{t['end_phase']}/{k}"] += 1; x['마지막 타구 × 원인'][f"{t['last_shot']}/{k}"] += 1
        role = '서버 득점' if t['point_winner'] == srv_pos else '리시버 득점'; x['득점 역할 × 원인'][f'{role}/{k}'] += 1
        n = len(ral); sub = ('에이스·서브 위너' if n == 1 and oc == 'winner' else '더블폴트' if n == 1 else '리턴 실수' if n == 2 and oc != 'winner'
                             else '리턴 위너' if n == 2 else f'랠리 {k}'); x['세부'][sub] += 1
        po = m.get('point_outcome') or ''; x['point_outcome 문자열 결과 일치'][po.endswith(oc)] += 1
        # 프레임 시점: 클립 fps = source_index / time_seconds, 시작 = 파일명 시작 프레임 / fps
        f = man.get(r['clip_id'], {}).get('frames') or []
        fps = next((q['source_index'] / q['time_seconds'] for q in f if q['time_seconds'] > 0), None)
        if not fps: exc['프레임 정보 없음(시점 분석 제외)'] += 1; continue
        st = int(r['clip_id'].rsplit('_', 2)[1]) / fps; lh = last['hit_timestamp_second'] - st; tl = f[-1]['time_seconds']
        after = sum(q['time_seconds'] > lh for q in f); fr['프레임 수 합'] += len(f); fr['n'] += 1
        fr['마지막 타구 이후 프레임 0개'] += after == 0; fr['마지막 타구 이후 프레임 1개'] += after == 1; fr['마지막 타구 이후 프레임 ≥2개'] += after >= 2
        gaps.append(tl - lh)
        b = last.get('bounce_timestamp_second')
        if b: fr['마지막 바운드 시각 있음'] += 1; fr['마지막 바운드 이후 프레임 있음'] += any(q['time_seconds'] >= b - st for q in f)
        if len(f) > 1: gaps_int = (f[-1]['time_seconds'] - f[0]['time_seconds']) / (len(f) - 1); fr['프레임 간격 합(s)'] += gaps_int
    gaps.sort(); nf = fr['n']
    res[name] = {'n_rows': len(rows), 'class_counts': dict(c), 'class_share': {k: round(v / sum(c.values()), 4) for k, v in c.items()},
                 'majority_baseline_acc': round(max(c.values()) / sum(c.values()), 4), 'exceptions': dict(exc), 'cross': {k: dict(v) for k, v in x.items()},
                 'frames': {'n': nf, 'mean_frames': round(fr['프레임 수 합'] / nf, 2), 'mean_interval_s': round(fr['프레임 간격 합(s)'] / nf, 3),
                            **{k: round(v / nf, 4) for k, v in fr.items() if k.startswith('마지막 타구 이후')},
                            'bounce_known': fr['마지막 바운드 시각 있음'], 'frame_after_last_bounce_share': round(fr['마지막 바운드 이후 프레임 있음'] / max(fr['마지막 바운드 시각 있음'], 1), 4),
                            'last_frame_minus_last_hit_s(p10,p50,p90)': [round(gaps[int(len(gaps) * q)], 2) for q in (0.1, 0.5, 0.9)]}}
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1)); print(json.dumps(res, ensure_ascii=False, indent=1))
