# 독립 Test(test-B) 전 준비 점검 (작성 2026-12-02 19:59 KST)

## 1. 데이터 중복·누수 (scripts/pre_test/leak_check.py, LEAK_CHECK.md, leak_check.json) — 판정: 누수 없음
- 클립 ID: 학습 A·B·C·D ↔ val-340·val-B·test-400·test-380·test-B 겹침 0. 세트 내부 중복 0. 학습 세트 포함 관계 A⊂B⊂C⊂D 확인.
- 경기: 학습 ↔ 모든 평가 세트 경기 겹침 0. 설계상 겹침(누수 아님): val-B↔val-340 같은 17경기 다른 클립, test-B↔test-380/400 같은 19경기 다른 클립(PROTOCOL §1 명시).
- 같은 경기 안 프레임 구간 겹침(세트 간): 0. 프레임 PNG SHA-256 내용 중복(279,828장, 세트 간): 0.
- 선수 겹침(누수 아님, 해석 한계): 경기는 다르지만 같은 선수 조합이 학습에 있는 경우 9쌍(예: Sinner–Alcaraz 2025 RG/윔블던/USO). 평가 경기의 두 선수 모두가 학습에 등장: val-B 15/17, test-B 19/19 → test-B 는 "새 경기" 평가이지 "새 선수" 평가가 아니다.
- test-B 라벨은 열지 않음(ID 파일만 사용).

## 2. 전체 지표 비교 — THREE_MODEL_COMPARISON.md / three_model_comparison.csv (A s42 e2 · B s42 e2 · D s42 e1)
- D − B (기준 B, 설명용): MF1 −0.063 [−0.115, −0.015], McNemar p=0.021. D 는 마지막 타구 MF1(0.709)·5필드(0.371)가 가장 높고, 득점자 MF1·리시버 Recall 은 B 가 높음.

## 3. test-B 평가 파이프라인 점검 (코드 읽기 + 라벨 미열람 사전 점검)
- evaluate.py: tvl_test 는 --final 없으면 거부(FINAL_ONLY), 기존 결과 파일 있으면 거부(재평가 방지), gold_desc 없으면 해당 지표만 n=0 으로 건너뜀(중단 없음) — 정상.
- **문제 1**: run_scale.py 는 --exp 선택지가 B/C/D/valB 뿐이고 --final 을 넘기지 않아 test-B 평가 불가 → 수정하지 않고 별도 실행기 scripts/pre_test/run_testB_final.py 작성(미실행).
- **문제 2**: test-B 평가용 ROOT(testB/data/test.jsonl·frame_manifest.json)가 없음 → 실행기가 확정·승인 후에만 sealed 라벨 SHA(7bc11ca6…) 확인 뒤 생성.
- 실행기 안전장치: results/pre_test/FINAL_SELECTION.json(system, approved_by_user=true) 없으면 거부 / 확정 모델 미포함 시 거부 / testB 결과·데이터 이미 있으면 거부 / 380 클립 아니면 거부.
- 사전 점검(--dry-run, CPU, 라벨 미열람) 결과: test-B ID SHA 일치, 380/380 프레임 manifest·파일 존재(16장 99, 12장 172, 8장 109), 후보 어댑터(B_s42/epoch2, D_s42/epoch1, r1/epoch2) 존재, test-B 결과 없음, sealed 파일 읽기 전용 → ok.
- 평가 후 분석: compare_models.py(수정 없음) testB_final, 기준 r1/epoch2 를 같은 실행에서 함께 평가 권고(같은 1회 실행, 선정에 쓰지 않음).

## 4. 오류 유형 기준 — ERROR_ANALYSIS_CRITERIA.md

## 5. 공식 선정 기준 유지 + B s43 보고 기준(사전 고정)
- PROTOCOL.md §4 변경 없음(SHA 7da9b32f… FREEZE 와 일치 확인 필요 시 sha256sum -c).
- 추가 seed 필요 판정(B s43 결과 보기 전 고정): (a) |MF1(B_s43_e2) − MF1(B_s42_e2)| > 0.059 또는 (b) 두 seed 의 공식 개선 판정 불일치 → 추가 seed 권고(별도 승인). 아니면 불필요(2 seed 한계 명시).
- B s43 보고: scripts/pre_test/report_B_s43.py (서비스 적합성 자동 갱신 후 실행; seed 편차는 compare_models.py 로 같은 체크포인트 쌍 비교).
