# PPT 수치 ↔ 원자료 대조표

대상: `presentation_review/테니스_AI해설_최종발표_최종본.pptx` (36장: 본문 25 + 부록 11). 본문·표·차트 값·발표자 노트는 zipfile + xml.etree로 읽었고, 차트가 그림(PNG)인 5장(11·20·26·30·31)은 ppt/media 이미지를 육안 판독했다.

합계 115항목 — PASS 111 · MISMATCH 3 · UNVERIFIED 1. ‘슬라이드에 있음’ = 발표 문자열이 해당 슬라이드 XML에 실제로 있는지 자동 확인(그림은 해당 없음).

| # | 슬라이드 | 위치 | 발표 표현 | 원자료 값 | 상태 | 분류 | 슬라이드에 있음 | 근거 |
|---|---|---|---|---|---|---|---|---|
| P001 | 5 | 표 | 6,442클립 · 165경기 (r1 3,113 포함) | 6442클립 · 165경기, r1⊂B 3113/3113 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P002 | 5 | 표 | 680 (17경기) / 380 (19경기) | 680/17, 380/19 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/protocol/val_B.jsonl` |
| P003 | 5 | 노트 | 17경기×40 | 경기당 클립 수 집합 [40] | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/protocol/val_B.jsonl` |
| P004 | 5 | 노트 | 19경기×20 | 경기당 클립 수 집합 [20] | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/testB/data/test.jsonl` |
| P005 | 5 | 표 | 202경기 · train 35,480 / test 4,827클립 | 35480/182 + 4827/20 (rallies_*.jsonl) | **PASS** | 일치 | 예 | `experiments/tennisvl-integration-20261127/meta/rallies_train.jsonl` |
| P006 | 5 | 표 | 후보 84 → 80 → 매칭 30 | 84→80(검토 필요 4) → 매칭 30 | **PASS** | 일치 | 예 | `experiments/fullmatch-zverev-alcaraz-20261123/results/final_summary.json` |
| P007 | 5 | 표 | 128 → 122 → 매칭 119 | 128→122(동결)→119 | **PASS** | 일치 | 예 | `experiments/af-independent-eval-20261125/labels/freeze-20261126-052014.json` |
| P008 | 5 | 표 | 학습 898 / 평가 240 | 898(5×150+스매시 148) / 240(6×40) | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/TC/data` |
| P009 | 5 | 본문 | 클립·경기 중복 0 (선수는 겹칠 수 있음) | B↔Val-B·Test-B, Val-B↔Test-B 클립 0·경기 0, 선수 겹침 있음(Test-B 21명 전원 B 학습에 등장) | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/verify_result.json` |
| P010 | 5 | 노트 | 초기 r1은 3,853클립 | 3,853 클립 다운로드 기록 | **PASS** | 문서 기록 일치(재계산 아님) | 예 | `experiments/tennis-commentary-final-presentation-evidence-20261129/03_DATASET_AND_TRAINING.md` |
| P011 | 5 | 표 | 18 → 46포인트 | M01–M04 18 → gold-combined 46 | **PASS** | 문서 기록 일치(재계산 아님) | 예 | `experiments/addl-research-20261201/presentation_final_1205/FINAL_PRESENTATION_PACKAGE_1205/03_early_model_data/research_history/dataset_history.md` |
| P012 | 6 | 노트 | 93.2% | train 35,480 영어 해설 중 영상 밖 정보 포함 93.2%(키워드 규칙 추정) | **PASS** | 문서 기록 일치(재계산 아님) | 예 | `experiments/addl-research-20261201/presentation_1203/DATASET_DESIGN_RATIONALE.md` |
| P013 | 7 | 본문 | {"server":"위쪽","shot_count":3,"last_shot":"백핸드", / "end_phase":"랠리 종료","point_winner":"아래쪽"} | {"server": "위쪽", "shot_count": 3, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "아래쪽"} | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P014 | 7 | 본문 | 5.92초 · 1280×720 · 25fps · 148프레임 | 5.92 s, 1280×720, 25 fps, 148 frames, 12장 640×352 (12-09 증거 패키지 검증값) | **PASS** | 기존 검증 재사용 | 예 | `experiments/addl-research-20261201/presentation_evidence_final/DATA_PAIR_VERIFICATION.md` |
| P015 | 8 | 본문 | 6,442 / 6,442 | 6442/6442 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P016 | 8 | 표 | 경기당 최대 40클립 | B 경기당 최대 40클립 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P017 | 8 | 표 | test 1경기 제외 (400 → 380) | final_test_exclusions=['20220911-M-US_Open-F-Casper_Ruud-Carlos_Alcaraz'] → 20경기×20=400 중 19경기×20=380 | **PASS** | 일치 | 예 | `experiments/tennisvl-qlora-20261128/data/split.json` |
| P018 | 8 | 표 | 92.4% | 3,290/3,560 = 92.42% (T00 README 기록; 서버 4,827/4,827, 타구 수 4,118/4,827=85.3%) | **PASS** | 문서 기록 일치(재계산 안 함: test 기술형 주석 재열람 금지) | 예 | `experiments/tennisvl-integration-20261127/README.md` |
| P019 | 8 | 노트 | 92.4%의 표본 수는 원자료에서 확인하지 못했습니다 | T00 README 74행에 3,290/3,560 (92.4%) 분자·분모가 기록돼 있음 | **MISMATCH** | 실제 불일치(노트 서술) | 예 | `experiments/tennisvl-integration-20261127/README.md` |
| P020 | 8 | 노트 | 서버 1.000, 득점자 0.930, 타구 수 0.894(MAE 0.14), 마지막 타구 0.927, 종료 국면 0.981 | server 1.000 · shot_count 0.894(MAE 0.14) · last_shot 0.927 · end_phase 0.981 · point_winner 0.930 (n=3,125, 일관성 필터 후) | **PASS** | 문서 기록 일치(재계산 안 함) | 예 | `experiments/tennisvl-qlora-20261128/data/split.json` |
| P021 | 8 | 노트 | 77a1e946 | 77a1e9466385c159 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P022 | 8 | 노트 | 116개 제거, 9개 수정, 2,997개 | 3,113 − 116 = 2,997 (S2 cleaned labels 2,997 기록) | **PASS** | 문서 기록 일치(재계산 아님) | 예 | `experiments/addl-research-20261201/presentation_final_1205/FINAL_PRESENTATION_PACKAGE_1205/03_early_model_data/research_history/experiment_history.md` |
| P023 | 9 | 본문 | 52.6% / 47.4% | 남 3387(52.6%) / 여 3055(47.4%) | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P024 | 9 | 본문 | 63.3% / 36.7% | 서버 득점 4080(63.3%) / 리시버 2362(36.7%) | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P025 | 9 | 본문 | 50.1% / 37.6% / 12.3% | 포핸드 3228(50.1) / 백핸드 2421(37.6) / 서브 793(12.3) | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P026 | 9 | 본문 | 42.0 / 42.3 / 12.6 / 3.1% | AO 2705 / US 2723 / RG 814 / W 200 → (42.0, 42.3, 12.6, 3.1) | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P027 | 9 | 부제 | 약 2.1배 | 6442/3113 = 2.069 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P028 | 10 | 본문 | 10.81 GiB | 10.814 GiB (steps.jsonl 최대, training_report watchdog_max_reserved_gib) | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/B/runs/B_s42/training_report.json` |
| P029 | 10 | 본문 | 약 6.6시간 | 23,628.5 s = 6.56 h ("done 3222 steps 23628.5s") | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/B/runs/B_s42/training_report.json` |
| P030 | 10 | 본문 | 동일 QLoRA 설정에서 GPU 메모리 부족 | 8B 단기 QLoRA: prepare_model_for_kbit_training 중 2.32 GiB 할당 실패(CUDA OOM) | **PASS** | 문서 기록 일치 | 예 | `experiments/qwen8b-prep-20261202/PLAN_8B.md` |
| P031 | 11 | 본문 | NF4 4-bit / LoRA r=16, α=32 / LR 1e-4 · 누적 4 / 시각 인코더 동결 / 3,222 optimizer step | config: r16, α32, lr 1e-4, grad_accum 4, vision frozen, NF4(common.py), steps 3222 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/runs/B_s42/config.json` |
| P032 | 11 | 본문 | 0.0687 → 0.0578 | 0.06865 → 0.05776 (epoch 평균 train loss) | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/B/runs/B_s42/training_report.json` |
| P033 | 11 | 그림 | epoch 2 시작 1,611 step · 3,222 step · 0.0687 → 0.0578 | ceil(6442/4) = 1611 | **PASS** | 이미지 육안 판독 | 그림 | `experiments/addl-research-20261201/B/runs/B_s42/steps.jsonl` |
| P034 | 12 | 차트 | A 0.625 / B42 0.704 / B43 0.680 / D 0.642 (차트 값 0.625, 0.70399…, 0.68, 0.64200…) | A_s42_e2 0.6250, B_s42_e2 0.7044, B_s43_e2 0.6801, D_s42_e1 0.6418 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB7.csv` |
| P035 | 12 | 본문 | Δ > 0.0592 (A의 두 seed 차이) | \|MF1(A_s43_e2) − MF1(A_s42_e2)\| = 0.0592 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB7.csv` |
| P036 | 12 | 노트 | 12월 4일 02:05에 B를 승인 | FINAL_SELECTION approved_at 02:05:56 (PROGRESS 353행) | **PASS** | 문서 기록 일치 | 예 | `experiments/addl-research-20261201/PROGRESS_20261201.md` |
| P037 | 13 | 본문 | 정답 일치 1 / 5 | 클립4 원본 1/5 {"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "래리 종료", "point_winner": "아래쪽"} | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/qa_outputs.jsonl` |
| P038 | 13 | 본문 | 정답 일치 5 / 5 | 클립4 B 5/5 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/qa_outputs.jsonl` |
| P039 | 13 | 부제 | 31.8% | 216/680 = 31.76% | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB5.csv` |
| P040 | 14 | 본문 | 0.478 → 0.704 | 0.4776 → 0.7044 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB5.csv` |
| P041 | 14 | 본문 | 50.3% → 73.5% | 342/680 = 50.29% → 500/680 = 73.53% | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB5.csv` |
| P042 | 14 | 차트 | 기준선 0.5529/0.5/0.2191/0.4662/0.6868 · 원본 0.6103/0.5029/0.0632/0.4132/0.0074 · B 0.9941/0.7353/0.7/0.5441/0.9456 | 기준선 [0.5529, 0.5, 0.2191, 0.4662, 0.6868] · 원본 [0.6103, 0.5029, 0.0632, 0.4132, 0.0074] · B [0.9941, 0.7353, 0.7, 0.5441, 0.9456] | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB5.csv` |
| P043 | 14 | 차트 | 다수 클래스 기준선 \| 득점자 \| 0.5 | 위치 기준 다수 클래스(아래쪽) 340/680 = 0.500. 역할 기준 '항상 서버 득점' 기준선 = 446/680 = 0.6559 | **PASS** | 정의·조건 차이(주의) | 예 | `experiments/addl-research-20261201/protocol/val_B.jsonl` |
| P044 | 14 | 본문 | 원본 최대 0.74% | 원본 5항목 전체 정답 0/680 = 0.00% (상한 5/680은 맞지만 정확값 확인 가능) | **MISMATCH** | 실제 불일치(정확값 미반영) | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB5.csv` |
| P045 | 14 | 노트 | 680개 모두 타구 수 12, 674개를 백핸드 | shot_count==12: 680/680, 백핸드: 674 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/base_valB/results/eval/tvl_val__base.jsonl` |
| P046 | 15 | 본문 | 0.713 | 0.7129 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_testB2.csv` |
| P047 | 15 | 본문 | [0.037, 0.140] | MF1 Δ +0.0856 [0.0365, 0.1403] | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_testB2.json` |
| P048 | 15 | 본문 | Accuracy 67.4% → 72.6% / McNemar p = 0.029 | 256/380 → 276/380, McNemar 48:28 p=0.0286 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_testB2.json` |
| P049 | 15 | 차트 | r1 0.6737/0.9921/0.6263/0.5658/0.2474/0.4342 · B 0.7263/0.9974/0.6658/0.5132/0.3026/0.5105 | r1 ['0.6737', '0.9921', '0.6263', '0.5658', '0.2474'] · B ['0.7263', '0.9974', '0.6658', '0.5132', '0.3026']; 해설 165/380, 194/380 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_testB2.csv` |
| P050 | 15 | 노트 | ±1 기준 90.79/95.79% | 0.9079 / 0.9579 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_testB2.csv` |
| P051 | 15 | 노트 | 종료 국면 91.84/91.84% | 0.9184 / 0.9184 (349/380 둘 다) | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_testB2.csv` |
| P052 | 15 | 본문 | Macro-F1은 0.503 → 0.580 | 마지막 타구 MF1 0.50252 → 0.57963 (r1 백핸드 F1 0.000: 백핸드 미예측) | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/testB/results/eval/tvl_test__r1-epoch2.jsonl` |
| P053 | 15 | 노트 | P1은 70.3%까지 오르지만, 정보 제공률이 1.00에서 0.75 | P1 0.7026 (267/380), 정보 제공률 1.0 → 0.75 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/results/pre_test/policy_testB_B_s42_e2.json` |
| P054 | 15 | 본문 | Accuracy 67.4% → 72.6% | 참고: Test-B '항상 서버 득점' 기준선 229/380 = 0.6026 | **PASS** | 정의·조건 차이(주의) | 예 | `experiments/addl-research-20261201/testB/data/test.jsonl` |
| P055 | 16 | 본문 | 80.6% → 96.5% | fact_phase [0.8059, 340] → [0.9647, 340] | **PASS** | 일치 | 예 | `experiments/tennisvl-commentary-bridge-v2-20261128/results/compare.json` |
| P056 | 16 | 본문 | 79.7% → 0% | name_repeated 271/340 → 0 | **PASS** | 일치 | 예 | `experiments/tennisvl-commentary-bridge-v2-20261128/results/compare.json` |
| P057 | 16 | 본문 | 64건 → 0건 | 64 → 0 | **PASS** | 일치 | 예 | `experiments/tennisvl-commentary-bridge-v2-20261128/results/compare.json` |
| P058 | 16 | 본문 | v2 4.565점 · v3.1 4.201점 | v2_mean 4.565, v3_1_mean 4.201, α(interval) 0.150 (108항목 × R1–R3) | **PASS** | 정의·조건 차이(주의) | 예 | `experiments/tennisvl-commentary-indep-eval-final-analysis-20261129/prereg_output/analysis.json` |
| P059 | 17 | 표 | 113 \| 65 \| 5 | 판단 불가 진술 합: 원본 113, B 65, M1 5 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/report/rating_sheet.csv` |
| P060 | 17 | 표 | 11/19 | G2 원본 5항목 사실 정답/진술 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/report/rating_sheet.csv` |
| P061 | 17 | 표 | 13/16 | G2 B 5항목 사실 정답/진술 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/report/rating_sheet.csv` |
| P062 | 17 | 표 | 58/128 | M1 5항목 사실 정답/진술 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/report/rating_sheet.csv` |
| P063 | 17 | 표 | 1.20 \| 0.90 \| 1.30 | 질문 준수 평균 1.2 / 0.9 / 1.3 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/report/rating_sheet.csv` |
| P064 | 17 | 표 | 36 / 4 \| 35 / 10 \| 92 / 6 | 용어 사용/오용 36/4, 35/10, 92/6 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/report/rating_sheet.csv` |
| P065 | 17 | 본문 | −4.1%p — 허용 −1.5%p 미충족 (CI [−8.1, −0.6], p = 0.017) | Ae1 0.6824 vs M1 0.6412, Δ -0.0412, CI [-0.0809, -0.0059], McNemar [50, 78] p=0.0167 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/results/compare_m1_vs_Ae1_valB.json` |
| P066 | 17 | 노트 | −6.2%p(p=0.0002) | vs Ae2 Δ -0.0618 p=0.0002 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/results/compare_m1_vs_Ae2_valB.json` |
| P067 | 18 | 표 | 100/100/90/100/85/50/70% (최초) | blind {'서브': 1.0, '그라운드': 1.0, '슬라이스': 0.7, '발리': 0.9, '스매시': 1.0, '드롭샷': 0.85, '로브': 0.5, '전체': 0.821} | **PASS** | 정의·조건 차이(주의) | 예 | `experiments/addl-research-20261201/technique_1205/audit_step2_1205/step2_summary.json` |
| P068 | 18 | 본문 | 로브 50% → 입력 그대로 70% → 의도 확인 95% · 전체 82% → 91% | 로브 10→14→19/20, 전체 96→101→106/117 (82.1% → 90.6%) | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/technique_1205/audit_step2_1205/step2_summary.json` |
| P069 | 19 | 본문 | A8 30% / C1 73% / B8 92% | 점수 2(식별 가능) 비율 {'A8': (35, 117), 'C1': (85, 117), 'B8': (107, 116)} | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/technique_1205/audit_result_1205/audit_rows_with_key.csv` |
| P070 | 19 | 노트 | C1 − A8 = +0.28 [0.22, 0.34] | 0.2803 [0.2163, 0.337] | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P071 | 20 | 본문 | 95% CI 0.468–0.586 | [0.4676, 0.5858] (eval match (39)) | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P072 | 20 | 본문 | TC 정확도 57.9% (우연 ≈17%) | acc 0.5792 (139/240), 상수 예측 0.1667 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P073 | 20 | 노트 | 원본 4B는 240개 모두 스매시, TS는 모두 발리 … B는 약 93%를 스매시 | {'M0\|C1': {'스매시': 240}, 'TS\|C1': {'발리': 240}, 'MB\|C1': {'스매시': 224, '서브': 15, '그라운드': 1}} | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P074 | 20 | 노트 | 학습/평가 경기 분리 및 B 학습과 평가 클립 겹침 0 | TC 학습↔평가 클립 0·경기 0; TC 평가↔B 학습 클립 0이지만 경기 39/39 겹침 | **PASS** | 정의·조건 차이(주의) | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/verify_result.json` |
| P075 | 20 | 그림 | M0\|A8 0.05 / MB\|A8 0.13 / TC\|A8 0.25 / M0\|C1 0.05 / MB\|C1 0.06 / TC\|C1 0.53 / TS\|C1 0.05 / TC\|B8 0.58 | {'M0\|A8': 0.0476, 'MB\|A8': 0.1256, 'TC\|A8': 0.2531, 'M0\|C1': 0.0476, 'MB\|C1': 0.0598, 'TC\|C1': 0.5334, 'TS\|C1': 0.0476, 'TC\|B8': 0.5789} | **PASS** | 이미지 육안 판독(소수 2자리) | 그림 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P076 | 21 | 본문 | 로브 → 발리 21건 / 그라운드 → 드롭샷 12건 / 그라운드 → 서브 10건 | 로브→발리 21, 그라운드→드롭샷 12, 그라운드→서브 10, 로브 정답 4 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P077 | 21 | 본문 | 서브 95% / 스매시 93% / 드롭샷 70% / 발리 50% / 그라운드 30% / 로브 10% | {'서브': 0.95, '그라운드': 0.3, '발리': 0.5, '스매시': 0.925, '드롭샷': 0.7, '로브': 0.1} | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P078 | 22 | 차트 | ZA 1/0.7/0.7586 · AF 1/0.7227/0.8908 | ZA 1.0/0.7/0.7586 (n 30/30/29) · AF 1.0/0.7227/0.8908 (n 119) | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/service_1204/results/eval_af.json` |
| P079 | 22 | 본문 | ZA 0.909/1.000, AF 1.000/0.975 | ZA 0.909/1.0; AF 119/119 탐지 매칭, 119/122 = 0.975 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/service_1204/results/eval_af.json` |
| P080 | 22 | 본문 | 득점자 Macro-F1 − 기준선: ZA +0.337, AF +0.244 [0.141, 0.340] | ZA 0.6703−0.3333=+0.3370; AF 0.6632−0.4195=+0.2437, 재계산 bootstrap(B=4000, seed 0, 포인트 단위) [0.142, 0.341] | **PASS** | 반올림·bootstrap 난수 차이(±0.001) | 예 | `experiments/addl-research-20261201/service_1204/results/eval_af.json` |
| P081 | 22 | 노트 | 0.420에서 0.663 | 0.4195 → 0.6632 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/service_1204/results/eval_af.json` |
| P082 | 22 | 본문 | 72.3% | 86/119 = 0.7227, 항상 서버 기준선 0.7227, 불일치 쌍 18:18 | **PASS** | 정의·조건 차이(주의) | 예 | `experiments/addl-research-20261201/service_1204/results/eval_af.json` |
| P083 | 22 | 본문 | 20.7% | 6/29 = 20.69%; 마지막 타구 12/28 = 42.86% | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/service_1204/results/eval_za.json` |
| P084 | 22 | 본문 | 20.0% \| 68.1% | ZA 6/30 = 0.200(타구 수 포함 4사실) · AF 81/119 = 0.6807(타구 수 정답 없음, 3사실) | **PASS** | 정의·조건 차이(주의) | 예 | `experiments/addl-research-20261201/service_1204/results/eval_af.json` |
| P085 | 23 | 본문 | 5/5 · 4.54초 · 13.8초 · 4,444 MiB | 5/5, inference 4.54 s, 브라우저 13.83 s, GPU 최대 4,444 MiB(프로세스 4,386), 종료 후 52 MiB | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_evidence_final/service_run_gpu_samples_1209.csv` |
| P086 | 24 | 본문 | 343 MiB · 359,189,273 바이트 | 359189273 B = 342.55 MiB = 359.2 MB | **PASS** | 반올림 일치(단위 MiB) | 예 | `experiments/addl-research-20261201/service_1205/results/verify_large_1205.json` |
| P087 | 24 | 본문 | 청크 업로드 3.6초 · SHA-256 일치 | upload_seconds 3.6, sha_match True | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/service_1205/results/verify_large_1205.json` |
| P088 | 24 | 본문 | 51/51 | analyzed 51/51, failed 0, with_commentary 51 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/service_1205/results/verify_large_1205.json` |
| P089 | 24 | 본문 | 원본 영상 679초 / 11분 19초 / AI 분석 426초 / 7분 6초 | 679.1 s, 426.2 s | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/service_1205/results/verify_large_1205.json` |
| P090 | 24 | 본문 | GPU 최대 4.5 GiB · RAM 최대 2.3 GiB | GPU 4624 MiB = 4.52 GiB, RSS 2376 MiB = 2.32 GiB | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/service_1205/results/verify_large_1205.json` |
| P091 | 24 | 노트 | 2 GB 파일은 업로드 세션 생성(201)과 취소(200) … 11 GB 요청은 413 | {"create_2GB": {"status": 201, "n_chunks": 205}, "cancel_2GB": 200, "reject_11GB": {"status": 413, "error": "파일이 상한(10.0 GB)을 넘습니다."}, "reject_txt": {"status":  | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/service_1205/results/verify_large_1205.json` |
| P092 | 25 | 본문 | 득점자 Macro-F1 0.627 → 0.713 (Test-B) / 해설 사실 모두 정답 43.4% → 51.1% (P0) / TC 기술 Macro-F1 0.533 (서비스 미적용) / 343 MiB 영상 자동 분할 구간 51/51 처리 | 0.6274→0.7129, 165→194/380, TC 0.5334, 51/51 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_testB2.csv` |
| P093 | 26 | 그림 | 랠리 종료 69.4% / 서브 종료 30.6% / 1–2 33.8% / 3–4 27.7% / 5–8 26.6% / 9+ 11.9% / AO 42.0% / US 42.3% / RG 12.6% / W 3.1% / 남 52.6% / 여 47.4% / 서버득점 63.3% / 리시버득점 36.7% / 포핸드 50.1% / 백핸드 37.6% / 서브 12.3% | {'랠리 종료': 69.4, '서브 종료': 30.6, '1–2': 33.8, '3–4': 27.7, '5–8': 26.6, '9+': 11.9, 'AO': 42.0, 'US': 42.3, 'RG': 12.6, 'W': 3.1, '남': 52.6, '여': 47.4, '서버득점': 63.3, '리시버득점': 36.7, '포핸드': 50.1, '백핸드': 37.6, '서브': 12.3} | **PASS** | 이미지 육안 판독 | 그림 | `experiments/addl-research-20261201/B/data/train.jsonl` |
| P094 | 27 | 표 | 0.625 | A_s42_e2: MF1 0.6250 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB7.csv` |
| P095 | 27 | 표 | −0.059 [−0.099, −0.019] | A_s43_e2: MF1 0.5658, Δ -0.0592 [-0.0992, -0.0187] | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB7.csv` |
| P096 | 27 | 표 | −0.070 | B_s42_e1: MF1 0.5546, Δ -0.0704 [-0.1144, -0.0288] | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB7.csv` |
| P097 | 27 | 표 | +0.079 [0.037, 0.119] | B_s42_e2: MF1 0.7044, Δ +0.0793 [0.0372, 0.1194] | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB7.csv` |
| P098 | 27 | 표 | +0.055 [0.021, 0.095] | B_s43_e2: MF1 0.6801, Δ +0.0550 [0.0207, 0.0953] | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB7.csv` |
| P099 | 27 | 표 | +0.017 [−0.016, 0.048] | D_s42_e1: MF1 0.6418, Δ +0.0167 [-0.0163, 0.0483] | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/presentation_data_consistency/_work/out/compare_valB7.csv` |
| P100 | 27 | 본문 | 1,558 step에서 평가하면 0.535 | B_s42 step1558 MF1 0.5349 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/valB/results/eval/tvl_val__B_s42-step1558.jsonl` |
| P101 | 27 | 표 | 2 / 1,558 | A: 2 × ceil(3113/4) = 1558; B e1: ceil(6442/4) = 1611 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/B/runs/B_s42/config.json` |
| P102 | 27 | 본문 | GPU 시간 약 10.7시간 | D_s42 done 5309 steps 38672.9s = 10.74 h | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/D/runs/D_s42/training_report.json` |
| P103 | 27 | 본문 | 서버 시작 시 어댑터 해시 17개 확인 | FINAL_SELECTION.approved.sha256 17개 = 어댑터 파일 2개 + 코드·프로토콜·manifest 15개 (start_8783.sh가 sha256sum -c로 전부 확인) | **MISMATCH** | 실제 불일치(표현) | 예 | `experiments/addl-research-20261201/results/pre_test/FINAL_SELECTION.approved.sha256` |
| P104 | 27 | 노트 | 23,629초 | 23,628.5 s → 반올림 23,629 | **PASS** | 반올림 일치(Python round는 23,628 — 사사오입 기준) | 예 | `experiments/addl-research-20261201/B/runs/B_s42/training_report.json` |
| P105 | 28 | 본문 | 5/5 일치 3클립 (2 · 4 · 6) / 4/5 2클립 · 3/5 2클립 · 2/5 1클립 (클립 3) | B 클립별 {1: 4, 2: 5, 3: 2, 4: 5, 5: 4, 6: 5, 7: 3, 8: 3} | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/qa_outputs.jsonl` |
| P106 | 28 | 표 | 1/5 \| 2/5 | 클립3 원본 1/5, B 2/5 | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/qa_outputs.jsonl` |
| P107 | 28 | 본문 | 원본은 8클립 모두 타구 수 12 | 원본 shot_count [12, 12, 12, 12, 12, 12, 12, 12] | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_1203/qa/qa_outputs.jsonl` |
| P108 | 29 | 본문 | +0.474 [0.405, 0.530] / +0.486 / 0.500 / 0.925 / 최소 0.10 / 1.00 | S1 0.4736 [0.4053, 0.5302], S2 0.4858, S3 0.5/0.925, S4 0.1/1.0 | **PASS** | 반올림 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P109 | 29 | 노트 | TC·TS 각 33.7분, GPU 최대 7.82 GiB | TC 2,020 s, TS 2,023 s(33.7분), 최대 7.82 GiB | **PASS** | 문서 기록 일치 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/RESULT_TC_1205.md` |
| P110 | 30 | 그림 | 원본 스매시 1.0 · TS 발리 1.0 · B 서브 ≈0.07 · B 스매시 ≈0.82 · TC 6종 > 0 | B recall {'서브': 0.075, '그라운드': 0.0, '발리': 0.0, '스매시': 0.825, '드롭샷': 0.0, '로브': 0.0}, TC {'서브': 0.95, '그라운드': 0.3, '발리': 0.5, '스매시': 0.925, '드롭샷': 0.7, '로브': 0.1} | **PASS** | 이미지 육안 판독 | 그림 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P111 | 31 | 그림·노트 | TC의 로브 정답은 4개 … 발리로 오분류된 로브는 21개 | {'B 서브→서브': 3, 'B 스매시→서브': 7, 'B 로브→그라운드': 1, 'TC 로브→발리': 21, 'TC 로브→로브': 4, 'TC 발리→발리': 20, 'TC 드롭샷→드롭샷': 28} (B 예측 분포 {'스매시': 224, '서브': 15, '그라운드': 1}) | **PASS** | 이미지 육안 판독 | 예 | `experiments/addl-research-20261201/technique_1205/tc_exp/results/analysis.json` |
| P112 | 32 | 표 | 343 MiB 51/51, 79 MB 11/11, 포인트 클립 15.1초 / 6.0초 | joko 11/11 96.1 s, point 15.1 / 6.0 s | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/service_1205/results/verify_large_1205.json` |
| P113 | 33 | 노트 | result.json(1,150 B), commentary.txt(93 B, UTF-8), timeline.json(60,504 B) | [('result.json', 200, 1150, True), ('commentary.txt', 200, 93, True), ('timeline.json', 200, 60504, True)] | **PASS** | 일치 | 예 | `experiments/addl-research-20261201/presentation_evidence_final/DOWNLOAD_CHECK_1209.json` |
| P114 | 34 | 표 | 7개 (7c6d743까지) \| 586개 | UPLOAD_LOG: remote commits 7; REMOTE_FILE_LIST 586줄 | **PASS** | 일치 | 예 | `experiments/github-release-candidate-20261129/_private_audit/UPLOAD_LOG_1205_v3.txt` |
| P115 | 34 | 노트 | 이후 main에는 CPU CI 커밋 1개가 더 있습니다 | 이번 검증은 GitHub 접근 금지 조건 → 원격 확인 안 함(로컬 기록은 7c6d743까지) | **UNVERIFIED** | 확인 불가(외부) | 예 | `experiments/github-release-candidate-20261129/_private_audit/UPLOAD_LOG_1205_v3.txt` |

## 수치 대조 대상이 아닌 슬라이드

| 슬라이드 | 내용 | 처리 |
|---|---|---|
| 1 | 표지 | 수치 없음 |
| 2 | 연구 배경(시청자 댓글 5건 발췌) | 연구 데이터 수치 없음 |
| 3 | 파이프라인 도식 | 수치 없음(8~16장 프레임 규칙은 본문 7에서 확인) |
| 4 | 일정(11/17~12/5) | 일정 — 데이터 수치 아님 |
| 35 | 평가 기준 자체 점검 | 자체 점검 표(수치 없음) |
| 36 | 참고문헌 | 서지(arXiv 번호)는 데이터 수치가 아니라 대조 제외 |

수치 대조 슬라이드: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34
