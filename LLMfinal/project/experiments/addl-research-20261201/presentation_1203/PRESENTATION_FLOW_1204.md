# 발표 흐름과 근거 대응 (12-04)

- 흐름: 원본 모델의 한계 → 경기 정보 파인튜닝 → 정량 성능 향상 → 자유형 해설 붕괴 발견 → 멀티태스크 학습 → 실제 해설 능력 변화
- 원칙
  - **새 전문 지식을 추가한 것**과 **기존 경기 정보를 자연어로 표현하도록 학습한 것**을 혼동하지 않는다.
  - M1 해설의 위너·실수 등은 5항목에서 유도한 정보다.
  - 서비스 탑재와 P1 적용은 별도 승인 전까지 하지 않는다. Mock(8781)과 실제 결과는 구분해 표시한다.

| # | 메시지 | 근거(실제 파일) | 상태 |
|---|---|---|---|
| 1 | 원본 Qwen3-VL-4B는 경기 정보를 인식하지 못하고, 형식이 붕괴하며, 정보를 지어낸다 | G1 `results/compare_ftba_valB.csv`(득점자 MF1 0.478, 타구 수 680/680이 12), `presentation_1203/results/ftba_valB.md`, G2 Q5 원본(점수 5/8, 이름 3/8 생성) `qa/report/qa_table.md` | ✅ |
| 2 | 경기 정보(5항목) 파인튜닝: 데이터, 파이프라인, 학습 과정 | `DATASET_DESIGN_RATIONALE.md`, `results/pre_test/DATA_DISTRIBUTION.md`, 손실 그래프 `figs/b_s42_e2_train_loss.png`, `FINAL_SELECTION.md`(사용자 승인 12-04) | ✅ |
| 3 | 정량 성능 향상 | val-B G1: 서버 0.610 → 0.994, 득점자 MF1 0.478 → 0.704, 다수 기준선 대비 CI. **독립 성능은 test-B 1회 결과**(`results/pre_test/TESTB_FINAL_REPORT.md`, 생성 예정, 노출 기록 인용) | ✅ / test-B 진행 중 |
| 4 | 자유형 해설 붕괴 발견 | G2 최종 모델: Q4 8/8, Q5 7/8 반복, Q3 타구 종류 언급 0/8. 블라인드 판정 `qa/RATING_GUIDE.md`(판정 대기) | ✅ / 판정 대기 |
| 5 | 멀티태스크 학습(M1) | `multitask_1203/M1_PREREG.md`(해시 고정), 학습 데이터 예시 `multitask_1203/results/examples10.md` | 실행 대기(test-B 뒤) |
| 6 | 실제 해설 능력 변화 | `multitask_1203/results/m1_eval.md`(같은 680클립: D 대 R0–R3), M1 G2 재질문 `M1/results/qa_outputs_m1.jsonl`, 별도 판정표 `qa/report_m1/` | 생성 예정 |
| 7 | 서비스 시연 | `explore_1203/SERVICE_EVAL_PLAN.md` §5 | 승인 대기 |
