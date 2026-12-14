# 서비스 적합성·다중 지표 모델 선정 분석 기록 (별도 기록, CPU 전용)

## 12-02 09:43–09:55 구축
- 범위: 완료된 val-B(680) 평가 결과만 사용. GPU·신규 추론·학습 없음. test-B 미접근. PROTOCOL.md·기존 학습/평가/자동 실행 스크립트 수정 없음.
- 실행 중 프로세스(읽기만 확인): D s42 학습(run_scale.py, step 2550/4770, 09:39), 8781 Mock 서버, 8780 라벨링 서버. 영향 없음.
- CPU: 20코어 중 2–5번(4개)만 사용(taskset, nice 10, BLAS 2스레드). bootstrap 은 numpy 단일 프로세스. 1회 실행 약 17초.
- 신규 파일
  - `scripts/service_fit_analysis.py` — 분석 전체(재실행 시 갱신). 공식 지표는 기존 `compare_models.py` 를 수정 없이 호출(출력 이름 `results/compare_svcfit_valB.*`, 기존 파일 덮어쓰지 않음).
  - `scripts/service_fit_watch.sh` — 평가 완료 시 생기는 요약 파일 목록만 10분마다 확인해 새 결과가 생기면 분석을 다시 실행(12-09 00:00 자동 종료). 로그 `logs/service_fit_watch.log`.
  - 출력 `results/service_fit/valB/`: MODEL_SELECTION_REPORT.md, service_fit.json, multi_metric.csv, service_score.csv, pareto.csv, bootstrap_vs_ref.csv, situational.csv, fig_s1~s5.png.
- 완료 판정: 평가 요약 파일(tvl_val__summary__*.json)에 등록되고 예측 680줄일 때만. 진행 중 예측 파일은 열지 않음. 미완료 지표는 '계산 불가'.
- 검증: 클립별로 다시 계산한 해설 사실·5항목·득점자/마지막 타구 MF1·Acc 가 compare_models.py 값과 일치(assert).
- 사용 손: val-B 데이터·메타데이터에 없음 → 계산 불가(외부 지식으로 추정하지 않음). 영상 길이는 frame_manifest 의 source_frames/source_fps.

## 12-02 09:55 잠정 결과 (완료 7개: A s42/s43 e1·e2, B s42 e1·e2·@1558)
- 공식(PROTOCOL §4): B s42 e2 만 개선 인정(+0.079, CI [0.037, 0.119], 허용 범위 통과) → 잠정 선정 B s42 e2. 필수 미완료: B s43 e1·e2, D s42, D s43.
- 서비스 점수(탐색적): B s42 e2 57.7 > A s42 e1 53.1 > A s42 e2 49.4. 동일 가중·득점자 중심·지표 하나 빼기 모두 1위 유지, bootstrap 1위 비율 1.00. 공식 선정과 일치.
- Pareto(4지표): A s42 e1, B s42 e2. A s42 e2(현재 기준)는 B s42 e2 에 지배됨.
- 상충: A s42 e2 는 e1 보다 득점자 MF1 +0.017 이지만 마지막 타구 MF1 −0.155(백핸드 붕괴), 해설 −0.026, 5항목 −0.035.
- 지표 중복: 해설 정답이면 득점자도 항상 정답(조건부 확률 1.0) → 득점자 실효 가중 > 25%.
- 신규 관찰: A s43 의 서버득점 편향은 작지만(e2 +0.003) 위치 편향이 큼(위쪽 득점 예측 e1 +0.353, e2 −0.335). 서버 편향 지표만으로는 놓치는 편향. B s42 e2 는 서버 +0.012, 위치 −0.006 으로 둘 다 작음.
- 상황별 취약점(n≥30): 리시버 득점(A s42 e2 0.36 → B s42 e2 0.60), 9구 이상 랠리, 10초 이상 영상.
