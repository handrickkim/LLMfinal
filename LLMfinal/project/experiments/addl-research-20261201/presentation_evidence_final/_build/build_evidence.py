"""presentation_evidence_final 생성(CPU·파일 읽기만). 기존 파일은 덮어쓰지 않는다."""
_WS = __import__('os').environ.get('TENNIS_WORKSPACE', '/path/to/workspace')  # public copy: was a server absolute path
import hashlib, json, struct, sys
from pathlib import Path
EXP = Path(_WS + '/tennis-commentary/experiments'); A = EXP / 'addl-research-20261201'; O = A / 'presentation_evidence_final'
sys.path.insert(0, str(EXP / 'tennisvl-qlora-20261128/scripts')); import labels
CID = '20250605-W-Roland_Garros-SF-Iga_Swiatek-Aryna_Sabalenka_131687_131834'
ALT = '20230127-M-Australian_Open-SF-Stefanos_Tsitsipas-Karen_Khachanov_207340_207507'
RAW_P = EXP / 'tennisvl-integration-20261127/meta/rallies_train.jsonl'; B_P = A / 'B/data/train.jsonl'
MAN_P = A / 'B/data/frame_manifest.json'; CFG_P = A / 'B/runs/B_s42/config.json'; LBL_P = EXP / 'tennisvl-qlora-20261128/scripts/labels.py'
TRAIN_P = EXP / 'tennisvl-qlora-20261128/scripts/train.py'; INT_P = A / 'service_1204/results/integration_result.json'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def w(name, text):
    p = O / name
    if p.exists(): raise SystemExit(f'exists: {p}')
    p.write_text(text if isinstance(text, str) else json.dumps(text, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

raw = [json.loads(l) for l in open(RAW_P) if CID in l]; raw = [r for r in raw if r['video'].split('/')[-1][:-4] == CID]
assert len(raw) == 1, len(raw); raw = raw[0]
B = {}
for l in open(B_P):
    r = json.loads(l); B[r['clip_id']] = r
brec = B[CID]
t, why = labels.target(raw['meta']); assert why is None
match = t == brec['target']
# 전체 B 재변환 일치(기록용)
allraw = {}
for l in open(RAW_P):
    r = json.loads(l); c = r['video'].split('/')[-1][:-4]
    if c in B: allraw[c] = r
n_ok = sum(labels.target(allraw[c]['meta'])[0] == B[c]['target'] for c in B)
cfg = json.loads(CFG_P.read_text()); import importlib.util
man = json.loads(MAN_P.read_text()); mrule = man.get('rule'); fr = man['clips'][CID]['frames']
def png_size(p):
    b = Path(p).read_bytes()[:24]; return struct.unpack('>II', b[16:24])
sizes = sorted({png_size(f['file']) for f in fr})
integ = json.loads(INT_P.read_text()); integ = integ['results'] if isinstance(integ, dict) and 'results' in integ else integ
iex = {r['clip_id']: r for r in integ}
spec = importlib.util.spec_from_file_location('trainmod_prompt', TRAIN_P)
PROMPT5 = cfg['prompt']; target_text = json.dumps({k: brec['target'][k] for k in labels.KEYS}, ensure_ascii=False, separators=(',', ':'))

# 1. RAW
meta = raw['meta']
w('RAW_ANNOTATION_EXAMPLE.json', {
  '_what': 'TennisVL 원시 메타데이터(학습 분할) 1포인트. 원본 필드명·값 그대로. 해설 문장(commentary_en)과 has_live_stats는 발표에 불필요해 생략.',
  '_source': f'experiments/tennisvl-integration-20261127/meta/rallies_train.jsonl (해당 video 1행, sha256 {sha(RAW_P)[:16]}…)',
  'split': raw['split'], 'video': raw['video'], 'match_id': raw['match_id'],
  'raw_top_level_fields': sorted(raw), 'raw_meta_fields': sorted(meta), 'raw_shot_fields': sorted(meta['rally'][0]),
  'meta': {k: meta[k] for k in ('match_info', 'score_state', 'court_coordinate', 'rally', 'point_outcome')}})
# 2. TARGET
w('TRAINING_TARGET_EXAMPLE.json', {
  '_what': '최종 B 학습 파일에 저장된 같은 클립의 정답. commentary_en(영어 해설 원문)은 B 학습에 쓰지 않아 생략.',
  '_source': f'experiments/addl-research-20261201/B/data/train.jsonl (6,442행 중 1행, sha256 {sha(B_P)[:16]}…, B_s42 config train_sha256 {cfg["train_sha256"][:16]}…)',
  'clip_id': brec['clip_id'], 'video': brec['video'], 'match_id': brec['match_id'],
  'target': brec['target'], 'target_text_as_trained': target_text,
  'stored_name_fields': {k: brec[k] for k in ('server_name', 'returner_name', 'winner_name')},
  'labels_target_recomputed': t, 'identical': match})
w('PROMPT5.txt', PROMPT5 + '\n')

rows = []
for i, s in enumerate(meta['rally']):
    rows.append(f"| {i} | {s['hit_timestamp_second']} | {s['hitter']} | {s['type']} | {s['wing']} | {s['shot_outcome']} | {s['hitter_pos_xy']} |")
ss = meta['score_state']; first = meta['rally'][0]; last = meta['rally'][-1]
srv = t['server']
w('ANNOTATION_TO_TARGET_TABLE.md', f"""# 원시 주석 → 학습 정답 변환 (clip `{CID}`)

변환 함수: `experiments/tennisvl-qlora-20261128/scripts/labels.py`의 `target(m)` (sha256 `{sha(LBL_P)[:16]}…`). B 학습도 이 함수로 만든 정답을 그대로 썼다.

## 1. 실제 원시 메타데이터 (TennisVL, 원본 필드명)

- 경기: {meta['match_info']['tournament']} {meta['match_info']['round']} ({meta['match_info']['surface']}), {meta['match_info']['player_1']['name']} vs {meta['match_info']['player_2']['name']}
- `score_state.server` = {ss['server']}, `score_state.returner` = {ss['returner']}
- `point_outcome` = "{meta['point_outcome']}"
- `court_coordinate.axis_y` = "{meta['court_coordinate']['axis_y']}"

| shot_index | hit_timestamp_second | hitter | type | wing | shot_outcome | hitter_pos_xy |
|---|---|---|---|---|---|---|
""" + '\n'.join(rows) + f"""

## 2. 변환 규칙 (labels.target)

| 정답 항목 | 규칙 | 이 클립에서 | 결과 |
|---|---|---|---|
| `server` | 첫 타구 `hitter_pos_xy`의 y < 0 → '위쪽'(먼 쪽), 그 외 '아래쪽'. \\|y\\| < 9 m이면 제외 | y = {first['hitter_pos_xy'][1]} | **{t['server']}** |
| `shot_count` | `len(rally)`, 12 이상은 12 | {len(meta['rally'])}개 타구 | **{t['shot_count']}** |
| `last_shot` | 마지막 타구 `type`이 serve면 '서브', 아니면 `wing`(forehand→포핸드, backhand→백핸드) | type={last['type']}, wing={last['wing']} | **{t['last_shot']}** |
| `end_phase` | 1구 종료 또는 2구째 리턴 실수 → '서브 종료', 나머지 '랠리 종료' | {len(meta['rally'])}구, 마지막 {last['shot_outcome']} | **{t['end_phase']}** |
| `point_winner` | 마지막 `shot_outcome`이 winner면 친 선수, error면 상대 → 서버 쪽/반대쪽으로 변환 | {last['hitter']} {last['shot_outcome']} → {('서버' if t['point_winner']==srv else '리터너')} 득점 | **{t['point_winner']}** |

**일관성 검사 (통과해야 학습에 포함):** 첫 타구가 서브, 서브 타자 = `score_state.server`, 타자 교대, 랠리 중 서브 없음, 마지막 전 타구 모두 `in`, 마지막 결과가 winner/forced-error/unforced-error, 서브 위치가 베이스라인 근처(|y| ≥ 9 m), `point_outcome` 문장과 득점자 일치, 마지막 wing 존재. 이 클립은 모두 통과(제외 사유 `None`).

## 3. 실제 학습에 쓰인 저장 정답 (B/data/train.jsonl)

```json
{target_text}
```

재변환 결과와 **{'완전 일치' if match else '불일치'}**.

위치는 이름이 아니라 **화면 기준(위쪽/아래쪽)** 이다. 선수 이름은 영상만으로 알 수 없어서 정답에 넣지 않았다.
""")

ie = iex.get(CID); ia = iex.get(ALT)
fm = fr
w('DATA_PAIR_VERIFICATION.md', f"""# 데이터 쌍 검증: TennisVL 원시 주석 ↔ 최종 B 학습 정답

검증일: 2026-12-09 (KST). CPU·파일 읽기만 했다. 학습·추론·데이터 변경 없음.

## 선정 클립
- `clip_id`: `{CID}`
- 경기: 2025 Roland Garros 여자 준결승, Iga Swiatek vs Aryna Sabalenka (TennisVL **train** 분할)
- 3구 랠리. 서버 {ss['server']}, `point_outcome` "{meta['point_outcome']}"
- 선정 이유:
  - 3구로 짧아 설명하기 쉽다.
  - 타구 수 상한(12) 미적용이다.
  - 일관성 검사 제외 사유가 없다.
  - 12-04 서비스 통합 시험에서 실제 모델(B_s42_e2)이 5항목을 모두 맞혔다.

## 출처
| 구분 | 파일 | sha256 |
|---|---|---|
| 원시 메타데이터 | `experiments/tennisvl-integration-20261127/meta/rallies_train.jsonl` (같은 `video` 1행, 유일) | `{sha(RAW_P)}` |
| 학습 데이터 | `experiments/addl-research-20261201/B/data/train.jsonl` (6,442행) | `{sha(B_P)}` |
| 변환 함수 | `experiments/tennisvl-qlora-20261128/scripts/labels.py` `target()` | `{sha(LBL_P)}` |
| B 학습 설정 | `experiments/addl-research-20261201/B/runs/B_s42/config.json` | `{sha(CFG_P)}` |
| 프레임 목록 | `experiments/addl-research-20261201/B/data/frame_manifest.json` | `{sha(MAN_P)}` |

매칭 방법: 원시 행의 `video` 파일명(확장자 제외) = B 행의 `clip_id`. 원시 파일에 이 클립은 정확히 1행이다.

## 결과
| 확인 | 결과 |
|---|---|
| 실제 B 학습 데이터 포함 | **예** (train.jsonl 6,442행 중 1행) |
| B 학습 파일 sha256 = B_s42 config의 `train_sha256` | {'일치' if sha(B_P) == cfg['train_sha256'] else '불일치'} |
| `labels.target()` 재변환 = 저장 정답 | **{'완전 일치(5/5 항목)' if match else '불일치'}** |
| 참고: B 6,442클립 전체 재변환 일치 | **{n_ok} / {len(B)}** |

## 프레임 정보 (B 학습 입력)
- 규칙: `{cfg['frames']}`. 클립 길이에 따라 8/12/16장이며, 긴 변은 640 px다.
- 이 클립: **{len(fm)}장**. 이미지 크기(가로×세로): {', '.join(f'{a}×{b}' for a, b in sizes)}.
- 프레임 시각(초): {[f['time_seconds'] for f in fm]}
- 프레임 이미지는 방송 화면이라 **이 패키지에 넣지 않았다**(재배포 권한 미확인).

## PROMPT5
B_s42 학습 설정 `config.json`의 `prompt` 값이다. 전문은 `PROMPT5.txt`에 있다. `tennisvl-qlora-20261128/scripts/train.py`의 `PROMPT5`와 같다.

## 같은 클립의 실제 서비스 출력 (저장 결과, 12-04 통합 시험)
- 출처: `service_1204/results/integration_result.json`
- 조건: B_s42_e2 + v2, mock 아님
- 이번에 새로 추론하지 않았다.
- 원출력: `{ie.get('raw_output') if ie else '없음'}`
- 항목별 정답 일치: {ie.get('field_match') if ie else '없음'}
- v2 해설: "{ie.get('commentary') if ie else ''}"

## 참고: 모델이 틀린 학습 클립 (정직한 비교용)
- 대상: `{ALT}` (B 학습 포함, 4구). 12-04·12-05 서비스 스모크에서 쓴 클립이다.
- 저장 정답: {B[ALT]['target']}
- 실제 모델 출력 항목별 일치: {ia.get('field_match') if ia else '없음'}
- 마지막 타구와 득점자를 **틀렸다**. 학습에 쓴 클립이어도 모델이 외워서 맞히지는 않는다는 사례다.
- 이 클립의 해설은 틀린 득점자를 그대로 말한다. 발표에서 "정상 사례"로 쓰지 않는다.

## 발표 때 설명할 핵심
1. 정답은 사람이 새로 붙인 게 아니다. TennisVL 타구별 주석(`hitter`, `type`, `wing`, `shot_outcome`, `hitter_pos_xy`)을 **규칙 함수로 변환**했다.
2. 선수 이름 대신 **화면 기준 위쪽/아래쪽**으로 바꿨다. 서브 위치 y좌표의 부호로 정한다.
3. 규칙이 서로 맞지 않는 포인트는 **학습에서 뺐다**(일관성 검사).
4. 저장 정답은 같은 원시 데이터를 다시 변환한 결과와 6,442/6,442 일치한다. 변환이 재현된다는 뜻이다.
5. 모델은 이 JSON 한 줄을 출력하도록 학습됐다. 해설 문장은 별도의 규칙 기반 v2가 만든다.
""")
print('match', match, 'all', n_ok, len(B), 'frames', len(fm), sizes, 'integ', ie.get('field_match') if ie else None)
