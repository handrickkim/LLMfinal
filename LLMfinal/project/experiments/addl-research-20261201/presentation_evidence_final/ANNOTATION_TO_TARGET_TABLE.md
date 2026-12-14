# 원시 주석 → 학습 정답 변환 (clip `20250605-W-Roland_Garros-SF-Iga_Swiatek-Aryna_Sabalenka_131687_131834`)

변환 함수: `experiments/tennisvl-qlora-20261128/scripts/labels.py`의 `target(m)` (sha256 `b6290f67968db154…`). B 학습도 이 함수로 만든 정답을 그대로 썼다.

## 1. 실제 원시 메타데이터 (TennisVL, 원본 필드명)

- 경기: Roland Garros Semi-Final (clay), Iga Swiatek vs Aryna Sabalenka
- `score_state.server` = Aryna Sabalenka, `score_state.returner` = Iga Swiatek
- `point_outcome` = "Aryna Sabalenka unforced-error"
- `court_coordinate.axis_y` = "positive is near, negative is far"

| shot_index | hit_timestamp_second | hitter | type | wing | shot_outcome | hitter_pos_xy |
|---|---|---|---|---|---|---|
| 0 | 5268.44 | Aryna Sabalenka | second serve | null | in | [1.4, -11.88] |
| 1 | 5269.48 | Iga Swiatek | return | backhand | in | [-4.99, 13.23] |
| 2 | 5270.52 | Aryna Sabalenka | stroke | backhand | unforced-error | [2.06, -11.76] |

## 2. 변환 규칙 (labels.target)

| 정답 항목 | 규칙 | 이 클립에서 | 결과 |
|---|---|---|---|
| `server` | 첫 타구 `hitter_pos_xy`의 y < 0 → '위쪽'(먼 쪽), 그 외 '아래쪽'. \|y\| < 9 m이면 제외 | y = -11.88 | **위쪽** |
| `shot_count` | `len(rally)`, 12 이상은 12 | 3개 타구 | **3** |
| `last_shot` | 마지막 타구 `type`이 serve면 '서브', 아니면 `wing`(forehand→포핸드, backhand→백핸드) | type=stroke, wing=backhand | **백핸드** |
| `end_phase` | 1구 종료 또는 2구째 리턴 실수 → '서브 종료', 나머지 '랠리 종료' | 3구, 마지막 unforced-error | **랠리 종료** |
| `point_winner` | 마지막 `shot_outcome`이 winner면 친 선수, error면 상대 → 서버 쪽/반대쪽으로 변환 | Aryna Sabalenka unforced-error → 리터너 득점 | **아래쪽** |

**일관성 검사 (통과해야 학습에 포함):** 첫 타구가 서브, 서브 타자 = `score_state.server`, 타자 교대, 랠리 중 서브 없음, 마지막 전 타구 모두 `in`, 마지막 결과가 winner/forced-error/unforced-error, 서브 위치가 베이스라인 근처(|y| ≥ 9 m), `point_outcome` 문장과 득점자 일치, 마지막 wing 존재. 이 클립은 모두 통과(제외 사유 `None`).

## 3. 실제 학습에 쓰인 저장 정답 (B/data/train.jsonl)

```json
{"server":"위쪽","shot_count":3,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}
```

재변환 결과와 **완전 일치**.

위치는 이름이 아니라 **화면 기준(위쪽/아래쪽)** 이다. 선수 이름은 영상만으로 알 수 없어서 정답에 넣지 않았다.
