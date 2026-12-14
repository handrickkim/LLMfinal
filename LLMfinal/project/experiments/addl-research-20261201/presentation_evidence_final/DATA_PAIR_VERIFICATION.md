# 데이터 쌍 검증: TennisVL 원시 주석 ↔ 최종 B 학습 정답

검증일: 2026-12-09 (KST). CPU·파일 읽기만 했다. 학습·추론·데이터 변경 없음.

## 선정 클립
- `clip_id`: `20250605-W-Roland_Garros-SF-Iga_Swiatek-Aryna_Sabalenka_131687_131834`
- 경기: 2025 Roland Garros 여자 준결승, Iga Swiatek vs Aryna Sabalenka (TennisVL **train** 분할)
- 3구 랠리. 서버 Aryna Sabalenka, `point_outcome` "Aryna Sabalenka unforced-error"
- 선정 이유:
  - 3구로 짧아 설명하기 쉽다.
  - 타구 수 상한(12) 미적용이다.
  - 일관성 검사 제외 사유가 없다.
  - 12-04 서비스 통합 시험에서 실제 모델(B_s42_e2)이 5항목을 모두 맞혔다.

## 출처
| 구분 | 파일 | sha256 |
|---|---|---|
| 원시 메타데이터 | `experiments/tennisvl-integration-20261127/meta/rallies_train.jsonl` (같은 `video` 1행, 유일) | `89a77bbeaafd0aebada501597b7b4be8dcd98236e5895266b47980285ad1c2f2` |
| 학습 데이터 | `experiments/addl-research-20261201/B/data/train.jsonl` (6,442행) | `77a1e9466385c159a2de4be163a3c811c822238c0bc4720fa009c0744d5ce5b2` |
| 변환 함수 | `experiments/tennisvl-qlora-20261128/scripts/labels.py` `target()` | `b6290f67968db154534150e44fc605ed0d907fdd943b8eeed6f3f8a38f53aa6c` |
| B 학습 설정 | `experiments/addl-research-20261201/B/runs/B_s42/config.json` | `9540c2ccfad6fd320a2856ddd0331c47ad9356f966c1cd3cfae9f50a9d708099` |
| 프레임 목록 | `experiments/addl-research-20261201/B/data/frame_manifest.json` | `39605886de6776b1a3e6a4064def482486cf3325bdb3d86c72591b59de61e201` |

매칭 방법: 원시 행의 `video` 파일명(확장자 제외) = B 행의 `clip_id`. 원시 파일에 이 클립은 정확히 1행이다.

## 결과
| 확인 | 결과 |
|---|---|
| 실제 B 학습 데이터 포함 | **예** (train.jsonl 6,442행 중 1행) |
| B 학습 파일 sha256 = B_s42 config의 `train_sha256` | 일치 |
| `labels.target()` 재변환 = 저장 정답 | **완전 일치(5/5 항목)** |
| 참고: B 6,442클립 전체 재변환 일치 | **6442 / 6442** |

## 프레임 정보 (B 학습 입력)
- 규칙: `variable16 (cap 16, MAX_SIDE 640)`. 클립 길이에 따라 8/12/16장이며, 긴 변은 640 px다.
- 이 클립: **12장**. 이미지 크기(가로×세로): 640×352.
- 프레임 시각(초): [0.0, 0.48, 1.0, 1.88, 2.32, 2.72, 3.16, 3.56, 4.0, 4.88, 5.4, 5.88]
- 프레임 이미지는 방송 화면이라 **이 패키지에 넣지 않았다**(재배포 권한 미확인).

## PROMPT5
B_s42 학습 설정 `config.json`의 `prompt` 값이다. 전문은 `PROMPT5.txt`에 있다. `tennisvl-qlora-20261128/scripts/train.py`의 `PROMPT5`와 같다.

## 같은 클립의 실제 서비스 출력 (저장 결과, 12-04 통합 시험)
- 출처: `service_1204/results/integration_result.json`
- 조건: B_s42_e2 + v2, mock 아님
- 이번에 새로 추론하지 않았다.
- 원출력: `{"server":"위쪽","shot_count":3,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}`
- 항목별 정답 일치: {'server': True, 'shot_count': True, 'last_shot': True, 'end_phase': True, 'point_winner': True}
- v2 해설: "3구 랠리 끝에 아래쪽 선수가 위쪽 선수의 서브 포인트를 빼앗습니다."

## 참고: 모델이 틀린 학습 클립 (정직한 비교용)
- 대상: `20230127-M-Australian_Open-SF-Stefanos_Tsitsipas-Karen_Khachanov_207340_207507` (B 학습 포함, 4구). 12-04·12-05 서비스 스모크에서 쓴 클립이다.
- 저장 정답: {'server': '위쪽', 'shot_count': 4, 'last_shot': '포핸드', 'end_phase': '랠리 종료', 'point_winner': '아래쪽'}
- 실제 모델 출력 항목별 일치: {'server': True, 'shot_count': True, 'last_shot': False, 'end_phase': True, 'point_winner': False}
- 마지막 타구와 득점자를 **틀렸다**. 학습에 쓴 클립이어도 모델이 외워서 맞히지는 않는다는 사례다.
- 이 클립의 해설은 틀린 득점자를 그대로 말한다. 발표에서 "정상 사례"로 쓰지 않는다.

## 발표 때 설명할 핵심
1. 정답은 사람이 새로 붙인 게 아니다. TennisVL 타구별 주석(`hitter`, `type`, `wing`, `shot_outcome`, `hitter_pos_xy`)을 **규칙 함수로 변환**했다.
2. 선수 이름 대신 **화면 기준 위쪽/아래쪽**으로 바꿨다. 서브 위치 y좌표의 부호로 정한다.
3. 규칙이 서로 맞지 않는 포인트는 **학습에서 뺐다**(일관성 검사).
4. 저장 정답은 같은 원시 데이터를 다시 변환한 결과와 6,442/6,442 일치한다. 변환이 재현된다는 뜻이다.
5. 모델은 이 JSON 한 줄을 출력하도록 학습됐다. 해설 문장은 별도의 규칙 기반 v2가 만든다.

## 6,442/6,442 일치의 의미 (12-09 추가)
- 이 수치는 **변환 과정의 재현성**을 확인한 것이다. 같은 원시 주석에 같은 규칙을 적용하면, 저장된 정답이 그대로 다시 나온다.
- **모델 정확도가 아니다.**
- **원시 라벨이 100% 정확하다는 뜻도 아니다.** 이전 대조에서 TennisVL 득점자 라벨은 기술형 주석과 7.6% 달랐다.

## 같은 클립 신규 실제 추론 (12-09)
- 8783 최종 서비스(B_s42_e2 + v2 P0)에서 1회 추론했다. 5/5 일치했다.
- 근거: `DEMO_CLIP_RESULT.md`, `PREDICTION_VS_TARGET.md`
- 이 클립은 학습 데이터에 들어 있으므로 기능 시연용이다.
