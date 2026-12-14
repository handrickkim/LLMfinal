# TC/TS 기술 인식 실험 사전 등록 (12-05, 사용자 승인 후·GPU 실행 전 고정)

**근거 문서(변경 없음):**
- `EXPERIMENT_DESIGN_1205.md`
- `audit_step2_1205/DESIGN_CHANGES_1205.md`
- `audit_step2_1205/FINAL_APPROVAL_REPORT_1205.md`

**고정 해시:** `PREREG_TC.sha256`에 이 문서, 모든 스크립트, 학습 JSONL, 평가 manifest의 해시를 둔다. 데이터 해시는 `data/prepare_report.json`에도 있다.

## 데이터
- **클래스 6종:** 서브, 그라운드, 발리, 스매시, 드롭샷, 로브. 슬라이스는 제외한다.
- **학습 898**(`train_ids.json`, sha `517944b0…`)과 **평가 240**(`eval_ids.json`, sha `692e9167…`). `prepare_tc.py`에서 해시를 다시 확인했다.
- **경기 분리 확인(prepare 로그 CHECK):**
  - 학습과 평가는 경기와 클립이 모두 겹치지 않는다.
  - 평가에 B 학습 클립이 0개다.
  - val/test 경기는 0개다.
- val·test 클립 파일은 읽지 않는다. r1 `train.py`의 분리 검사에는 빈 val/test 파일과 split.json(경기 목록)을 넣었다.
- **TS:** 같은 898개에서 라벨을 `random.Random(1205)`로 섞는다. 클래스 분포는 같다.

## 입력
- 8장. 기존 B 파이프라인의 `xf.save`(MAX_SIDE 640, 32배수)를 쓴다. 1280×720 원본은 **640×352**가 된다.
  - 설계서의 "640×360"은 사람 검수용 묶음 크기였다. 모델 입력은 B와 같은 32배수 규칙을 따른다.
- 방식별 프레임 시각:
  - A8: 균등 `T*(i+0.5)/8`
  - C1: `T−2.0+OFF`
  - B8: 메타 타구 시각+OFF(**타구 시각 미검증 진단용**)
  - OFF = [−0.48, −0.24, −0.08, 0, 0.08, 0.24, 0.48, 0.96] s
- 학습 입력은 C1뿐이다.
- **지시문(모든 비교군 동일):**

  `이 테니스 포인트를 끝낸 마지막 타구의 기술은 무엇인가요? 서브, 그라운드, 발리, 스매시, 드롭샷, 로브 중 하나를 JSON {"technique": "기술 이름"} 한 줄로만 답하세요.`

- **정답 문자열:** `{"technique":"<기술>"}`

## 학습 (TC = TS, 라벨만 다름)
- r1 `train.py`를 수정 없이 쓴다(B_s42와 같은 코드). `run_tc.py`는 ROOT, 지시문, 정답 문자열만 바꾼다.
- 하이퍼파라미터:
  - Qwen3-VL-4B rev ebb281ec, NF4 QLoRA
  - LoRA r16/α32/dropout 0.05, 언어 모델 q,k,v,o,gate,up,down
  - lr 1e-4, 누적 4, grad clip 1.0
  - **2 epoch, sampler natural, seed 42**
  - 비전 인코더 고정, 11 GiB 감시
- **평가 어댑터: epoch2로 고정.** 검증 세트로 고르지 않는다.
- r1 보고서의 `server_wins_in_order` 값은 자리표시 필드(`'-'`)라 의미가 없다.

## 시범 측정 (`pilot_gate.py`)
- 40예시, 1 epoch(tag `pilot`). 학습에는 쓰지 않는다.
- 통과 조건: 첫 step을 뺀 중앙값 ≤ 2.1 s/예시, 최대 예약 ≤ 10.5 GiB.
- 미통과면 연쇄를 중단하고 보고한다.

## 평가 (`eval_tc.py`, GPU 1회)
- 실행 조합 8개: M0(A8, C1), MB = B_s42_e2(A8, C1), TC(C1 주 평가, A8, B8), TS(C1).
- 탐욕 생성, max_new_tokens 32. M0은 `disable_adapter()`로 얻는다.
- 결과 파일이 있으면 거부한다. 재평가·재학습·하이퍼파라미터 조정은 하지 않는다.

## 분석 (`analyze_tc.py`, 결과 보기 전 작성)
- 지표: Accuracy, 6종 Macro-F1, 기술별 P/R/F1, 혼동행렬.
- 파싱 실패와 6종 밖의 답은 오답이다.
- 파싱 성공률 = JSON + "technique" 문자열이 있는 비율.
- 평가 40경기 단위 bootstrap 1,000회, seed 0, 95% CI. S1 차이는 재표본마다 TC − max(M0, MB)로 계산한다.
- **S1–S4는 수치 그대로 둔다.**
- 보조(판정에 쓰지 않음):
  - 검수 확인 101 부분집합
  - 로브 제외 5종
  - Z0
  - TC B8−C1, TC C1−A8 차이
