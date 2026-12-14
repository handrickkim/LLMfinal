# FINAL_PRESENTATION_PACKAGE_1205 — TennisCast AI 최종 발표(12-08) 근거 자료

**구성 원칙**
- 프로젝트 시작(11-17)부터 12-05 최종 서비스 검증까지의 근거 자료를 모았다.
- 기존 결과 파일은 모두 **복사본**이다. 원본, 모델, 평가 결과는 바꾸지 않았다.
- 이번에 새로 쓴 문서는 4개다. 모두 기존 결과 값만 옮겼다.
  - `02_timeline/RESEARCH_TIMELINE_1117_1205.md`
  - `01_summary/LIMITATIONS_AND_CONCLUSION.md`
  - `12_web_service/WEB_SERVICE_ARCHITECTURE_1205.md`
  - `14_references/REFERENCES.md`
- 자동 생성 파일은 1개다: `12_web_service/import_error_fix/match_analysis_fix.diff`.
- 추가 학습, GPU, 서비스 재실행은 하지 않았다.

**추적 파일**
- `SOURCES.tsv`: 파일별 원본 경로, SHA-256, 크기.
- `DUPLICATES.tsv`: 내용이 같아 한 번만 넣은 12건과 남긴 위치.
- `SHA256SUMS`: 패키지 무결성 확인용(`sha256sum -c SHA256SUMS`).

**표기:** [실측]은 결과 파일 수치, [해석]은 연구자 해석, [한계]는 제약 사항이다.

## 0. 먼저 읽을 것 (PPT 제작 순서)
1. `01_summary/FINAL_PRESENTATION_SUMMARY_1205.md`: 한 장 요약과 전 영역 수치. **슬라이드의 기본 뼈대.**
2. `01_summary/LIMITATIONS_AND_CONCLUSION.md`: 결론 5개, 한계 표, 향후 과제. **마지막 2장.**
3. `02_timeline/RESEARCH_TIMELINE_1117_1205.md`: 연구 흐름 1장.
4. `01_summary/PRESENTATION_EVIDENCE_1204.md`: 평가 기준별 근거, 슬라이드 초안 18장, 예상 질문.

## 1. 요구 항목 → 위치

| 요구 항목 | 위치 |
|---|---|
| 전체 연구 타임라인 | `02_timeline/` |
| 초기 모델·데이터 구축 기록 | `03_early_model_data/` |
| QLoRA 학습 설정·Loss 그래프 | `04_training/` |
| 모델별 학습·평가 결과 | `05_model_results/` |
| 공식 B_s42_e2 선정 근거·test-B 결과 | `05_model_results/FINAL_SELECTION.*`, `DECISIONS_1203.md`, `TESTB_FINAL_REPORT.md` |
| M1·8B 실험 결과 | `06_M1_8B/` |
| ZA·AF 경기 평가 결과 | `07_service_ZA_AF/` |
| 인간 평가 결과 | `08_human_eval/` |
| 117건 기술 라벨 검수, 21건 추가 검수 | `09_label_audit_117_21/` |
| A8·B8·C1 프레임 비교·그래프 | `10_frame_sampling_A8_B8_C1/` |
| TC/TS 최종 보고서와 그래프 3개 | `11_tc_ts_S1S4_nogo/` |
| S1–S4 판정 | `11_tc_ts_S1S4_nogo/RESULT_TC_1205.md` §3 |
| TC 서비스 적용 NO-GO 근거 | `11_tc_ts_S1S4_nogo/RESULT_TC_1205.md` §8, `01_summary/FINAL_PRESENTATION_SUMMARY_1205.md` §5 |
| 최종 웹 서비스 구조·검증 | `12_web_service/` |
| ImportError 원인·해결 기록 | `12_web_service/import_error_fix/` |
| 343MB 영상 처리 검증과 원자료 | `12_web_service/verify_343MB/` |
| 기존 발표 시각 자료·웹 화면 캡처 | `13_visuals/` 및 각 폴더의 그래프(아래 §3) |
| 관련 연구·참고문헌 | `14_references/REFERENCES.md` |
| 연구 한계·최종 결론 | `01_summary/LIMITATIONS_AND_CONCLUSION.md` |

## 2. 파일별 내용과 용도

### 01_summary — 발표 전체 요약
| 파일 | 내용 | 용도 |
|---|---|---|
| FINAL_PRESENTATION_SUMMARY_1205.md | 12-05 통합 요약: 공식 모델, 서비스, 블라인드 평가, TC/TS, 연구 성과 대 서비스 한계 | 슬라이드 뼈대 |
| LIMITATIONS_AND_CONCLUSION.md (신규) | 결론 5, 한계 7영역, 향후 과제 | 결론·한계 슬라이드 |
| PRESENTATION_EVIDENCE_1204.md | 평가 기준별 근거 17절, 슬라이드 초안, 예상 질문 | 초안·질의응답 |
| PRESENTATION_FLOW_1204.md | 발표 흐름 | 순서 구성 |
| PRESENTATION_REQUIREMENTS.md | 교수님 발표 평가 기준 | 기준 대응 확인 |
| FINAL_AUDIT_1204.md | ZA·AF 지표별 분모, 정정 사항(§8), 기준선 비교, 실시간 아님 | 수치 인용 전 확인 |

### 02_timeline — 연구 타임라인
| 파일 | 내용 | 용도 |
|---|---|---|
| RESEARCH_TIMELINE_1117_1205.md (신규) | 11-17 ~ 12-05 단계 요약 표 | 타임라인 슬라이드 |
| MASTER_TIMELINE_INTEGRATED_1129.md | 11-17 ~ 11-29 세션 단위 상세 기록 | 세부 근거 |
| timeline.md / timeline.csv | 11-29 GitHub 정리본 타임라인 | 표·도식 재료 |
| PROGRESS_20261201.md | 12-01 ~ 12-05 작업 기록 원문(시각·수치) | 12월 세부 근거 |

### 03_early_model_data — 초기 모델·데이터 구축
| 파일 | 내용 | 용도 |
|---|---|---|
| 1129_evidence/01_PROJECT_OVERVIEW.md | 11-29 기준 프로젝트 개요 | 배경 |
| 1129_evidence/02_MODEL_SELECTION.md | 기반 모델 선택 근거(Qwen3-VL-4B NF4, 12 GB GPU) | 모델 선택 슬라이드 |
| 1129_evidence/03_DATASET_AND_TRAINING.md | 원본 데이터 규모, 초기 학습 | 데이터 슬라이드 |
| 1129_evidence/05_COMMENTARY_SYSTEM.md | 해설 연결기 v1 → v2 | 해설 구조 |
| 1129_evidence/07_ERROR_CASES.md | 초기 오류 사례 | 실패 분석 |
| 1129_evidence/UNVERIFIED_ITEMS.md | 11-29 시점 미검증 항목 | 주장 범위 확인 |
| research_history/*.md (6개) | 데이터·실험·라벨링·모델 선택·결정·실패와 수정 이력 | 초기 단계 근거 |
| dataset_1204/DATASET_DESIGN_RATIONALE.md | A·B·C·D 데이터 설계 근거 | 데이터 확대 설명 |
| dataset_1204/DATA_DISTRIBUTION.md, data_distribution.json, B_distribution_vs_A.json, B_tournament_gender.json | 분할별 분포, 대회·성별 | 데이터 구성 그래프 |
| dataset_1204/split.json, LEAK_CHECK.md, leak_check.json | 경기 단위 분할, 누출 검사 | 평가 공정성 |
| dataset_1204/DATA_TERMS.md, DATA_PERMISSION_INQUIRY_DRAFT.md | TennisVL 이용 조건, 문의 초안 | 데이터 권리 표기 |
| dataset_1204/PLAN_REVISED_20261201.md | 12-01 추가 연구 계획·변경 이력 | 12월 연구 설계 |

### 04_training — QLoRA 설정·Loss
| 파일 | 내용 | 용도 |
|---|---|---|
| config.json | 공식 모델 학습 설정(Qwen3-VL-4B-Instruct, NF4, LoRA r16 등) | 학습 설정 표 |
| training_report.json | 학습 보고(step, 시간, 메모리) | 자원 수치 |
| PROTOCOL.md | 사전 고정 평가 프로토콜, 개선 판정 기준 | 선정 절차 |
| RUN_B.md | B 데이터 학습 실행 기록 | 학습 과정 |
| loss_figures/b_s42_e2_train_loss.png | 공식 모델 Train Loss | **Loss 슬라이드** |
| loss_figures/m1_train_loss.png | M1 Train Loss | M1 설명 |
| loss_figures/r1_train_loss_ko.png / _en.png / r1_train_loss_1558_steps.csv | 11-29 r1 Train Loss(검증 손실 없음) | 이전 모델 비교 |

### 05_model_results — 모델별 결과·공식 선정·test-B
| 파일 | 내용 | 용도 |
|---|---|---|
| FT_BEFORE_AFTER.md, ftba_valB.md/json, compare_ftba_valB.csv, ftba_val340_base_vs_A_s42_e2.md | 파인튜닝 전후 비교(val-B 680, val340) | **전후 비교 슬라이드** |
| THREE_MODEL_COMPARISON.md, three_model_comparison.csv | 후보 모델 비교 | 모델별 결과 표 |
| B_s43_REPORT.md | B seed 43 결과 | seed 비교 |
| DECISIONS_1203.md | 사용자 결정(seed 44 미시행, 4B 유지, 해설 정책) | 선정 근거 |
| FINAL_SELECTION.md/json, FINAL_SELECTION.approved.sha256 | 공식 B_s42_e2 선정과 승인 해시 | **선정 근거 슬라이드** |
| COMMENTARY_POLICY_FREEZE.md | 해설 정책 P0/P1 고정 | 해설 정책 |
| TESTB_FINAL_REPORT.md, compare_testB_final.csv/json | test-B 380 1회 최종 결과 | **test-B 슬라이드** |
| TESTB_EXPOSURE_NOTE_1203.md | test-B 노출 가능성 기록 | 한계 표기(인용 필수) |
| G0_REPORT.md, g0_analysis.json | 영상 의존성 진단 | 영상을 실제로 보는지 |
| answers_before_after/Q0_JSON_BEFORE_AFTER.md | 파인튜닝 전후 실제 답변 원문 | 사례 슬라이드 |
| answers_before_after/SERVICE_REAL_OUTPUT_EXAMPLES.json | 실제 서비스 출력 3클립(07의 integration_result.json과 동일) | 사례 |
| figures/fig_g1_valB_before_after.png, fig_testB_r1_vs_final.png, fig_dataset_B_distribution.png, FIGURES.md | 전후 비교·test-B·데이터 그래프와 값 표 | **PPT 그래프** |
| scale_valB/*.png (8개), scale_valB_summary.md | 데이터 규모 실험(val-B) | 데이터 확대 효과 |

### 06_M1_8B — 음성 결과·실행 가능성
| 파일 | 내용 | 용도 |
|---|---|---|
| M1/M1_PREREG.md | M1(5항목 + 해설 멀티태스크) 사전 등록 | 설계 |
| M1/m1_eval.md/json | 판정: 기준 미충족(음성 결과) | M1 슬라이드 |
| 8B/PLAN_8B.md, FEASIBILITY_8B_REPORT.md, feasibility_summary.json, infer_8b.json, train_probe_8b.json | 8B 추론 가능(7.36 GiB), 같은 QLoRA 설정 OOM | 4B 유지 근거 |

### 07_service_ZA_AF — 실제 경기 평가(12-04)
| 파일 | 내용 | 용도 |
|---|---|---|
| SERVICE_VALIDATION_1204.md, FINAL_SUMMARY_1204.md | ZA 1세트 웹 리허설, AF 3세트 오프라인 결과 | **실제 경기 슬라이드** |
| eval_za.md/json, eval_af.md/json | 행 단위 채점 | 수치 근거 |
| rehearsal_result.json, progress.jsonl, run_meta.json | 처리 시간·진행 기록 | 처리 속도 |
| hash_check.json, parity_result.json | 모델 해시, 평가 코드와 출력 일치 | 재현성 |
| figures/fig_service_winner_vs_baseline.png, fig_service_metric_counts.png | 득점자 대 기준선, 지표별 맞음/틀림 | **PPT 그래프** |

### 08_human_eval — 인간 평가
| 파일 | 내용 | 용도 |
|---|---|---|
| blind_rating_1205/RATING_RESULT_1205.md | 8790 블라인드 해제 집계(원본 대 B_s42_e2, M1) | **인간 평가 슬라이드** |
| blind_rating_1205/rating_result*.md/json | 집계 원자료 | 수치 근거 |
| earlier_1128_1129/06_HUMAN_EVALUATION.md, HUMAN_EVALUATION_HISTORY.md | 11-28 ~ 29 해설 v1/v2 블라인드 평가와 이력 | 해설 개선 근거 |

### 09_label_audit_117_21 — 기술 라벨 검수
| 파일 | 내용 | 용도 |
|---|---|---|
| LABEL_DEFINITIONS_1205.md | 7종 기술 정의 | 정의 슬라이드 |
| AUDIT_RESULT_1205.md, audit_summary.json | 117건 블라인드 검수 집계 | **검수 슬라이드** |
| fig1_label_agreement_by_technique.png, fig2_confusion_meta_vs_seen.png | 기술별 일치율, 혼동 | 그래프 |
| step2_targets_21.csv, STEP2_GUIDE_21.md, step2_summary.json | 21건 추가 검수 대상·안내·집계 | 2단계 근거 |
| FINAL_APPROVAL_REPORT_1205.md, DESIGN_CHANGES_1205.md | 6종 확정(슬라이스 제외)과 설계 변경 기록 | 클래스 결정 근거 |
| TECHNIQUE_FEASIBILITY_1205.md | 기술 학습 가능성 사전 조사 | 배경 |

### 10_frame_sampling_A8_B8_C1 — 프레임 방식 비교
| 파일 | 내용 | 용도 |
|---|---|---|
| FRAME_SAMPLING_COMPARISON_1205.md, compare_summary.json | A8 균등·B8 정답 시각·C1 끝−2 s 비교(포착률 0.30/1.00/0.73) | **프레임 비교 슬라이드** |
| fig3_identifiability_by_method.png | 사람이 8장으로 식별 가능한 비율(30/92/73%) | 그래프 |
| EXPERIMENT_DESIGN_1205.md | TC/TS 실험 설계 | 설계 |

### 11_tc_ts_S1S4_nogo — TC/TS 최종
| 파일 | 내용 | 용도 |
|---|---|---|
| RESULT_TC_1205.md | 최종 보고서: 결과(§2), **S1–S4 판정(§3)**, 혼동행렬(§4), 한계(§7), **NO-GO(§8)** | **TC/TS 슬라이드** |
| fig1_macro_f1_all_runs.png, fig2_recall_by_class_C1.png, fig3_confusion_C1.png | 그래프 3개 | **PPT 그래프** |
| PREREG_TC.md | 사전 등록(실행 전 해시 고정) | 사전 기준 근거 |
| analysis.json, eval_meta.json, pilot_gate.json, TC/TS_training_report.json | 분석·평가·시범·학습 원자료 | 수치 근거 |

### 12_web_service — 최종 서비스·ImportError·343MB
| 파일 | 내용 | 용도 |
|---|---|---|
| WEB_SERVICE_ARCHITECTURE_1205.md (신규) | 구성 요소, 처리 흐름, 자원 제어, 검증 이력, 한계 | **서비스 구조 슬라이드** |
| SERVICE_DEMO_GUIDE_1205.md | 8783 접속·검수 체크리스트·캡처 방법 | 시연 준비 |
| smoke_1205.json | 12-05 재시작 스모크(13.1 s) | 동작 근거 |
| import_error_fix/FIX_IMPORT_ERROR_1205.md | 원인(모듈 이름 충돌), 수정, 수정 후 실측 | **문제 해결 슬라이드** |
| import_error_fix/match_analysis_fix.diff | 수정 전후 코드 차이 | 코드 근거 |
| import_error_fix/failed_jobs/<id>/job.json, error.txt | 실패한 5작업의 상태 원본. error.txt는 5개가 같아서 8c0f372e4b65에만 둠 | 오류 원자료 |
| verify_343MB/verify_large_1205.json | 343 MB 업로드 → 51/51 타임라인, 검증 오류 문구, RSS·GPU | **343MB 검증 슬라이드** |
| verify_343MB/verify_large_1205.py | 검증 스크립트 | 재현 |
| verify_343MB/job_5a6266c0e1e3/job.json, segments.json, timeline.json, point_results/*.json(51) | 343 MB 작업의 상태·분할·최종 타임라인·포인트별 결과 | 원자료 |

### 13_visuals — 기존 발표 시각 자료·웹 화면
- **visual_evidence_1129/**: 11-29 캡처와 카드. **영상·프레임이 없는 파일만** 넣었다(`_novideo`, `_text_only`, 카드, CSV).
  - 02 라벨링 웹(AF·ZA)
  - 03 TennisVL 라벨 검수 화면
  - 04 VLM 입출력 JSON 카드
  - 05 v1/v2 해설 비교
  - 06 8771 데모(저장된 예측, v1 해설)
  - 07 v2 저장 출력
  - 출처는 `MANIFEST.csv`와 `README.md`에 있다.
- **12-04 신규 그래프 5개**는 중복 정리로 `05_model_results/figures/`(3개)와 `07_service_ZA_AF/figures/`(2개)에 있다.

### 14_references
| 파일 | 내용 | 용도 |
|---|---|---|
| REFERENCES.md (신규) | TennisExpert/TennisVL, Qwen3-VL, QLoRA, LoRA, SoccerNet-Caption, MatchTime(12-05 서지 확인) | 참고문헌 슬라이드 |

### 99_appendix
- `rag_exploration/`: 12-05 RAG 탐색(부록용).
- `package_1204_readme/`: 12-04 패키지 원 README(제외 기준 원문).

## 3. PPT 권장 그래프 순서
1. `05_model_results/figures/fig_g1_valB_before_after.png`: 파인튜닝 전후.
2. `04_training/loss_figures/b_s42_e2_train_loss.png`: Loss.
3. `05_model_results/figures/fig_testB_r1_vs_final.png`: test-B.
4. `07_service_ZA_AF/figures/fig_service_winner_vs_baseline.png`: 실제 경기 대 기준선.
5. `09_label_audit_117_21/fig1_label_agreement_by_technique.png`: 라벨 검수.
6. `10_frame_sampling_A8_B8_C1/fig3_identifiability_by_method.png`: 프레임 비교.
7. `11_tc_ts_S1S4_nogo/fig1_macro_f1_all_runs.png`와 `fig3_confusion_C1.png`: TC/TS.
8. 실제 서비스 캡처(아래 주의 참조).

## 4. 제외한 것과 이유
- **모델 가중치·어댑터, 경기 영상(mp4), 업로드 원본, 프레임 PNG(343 MB 작업 157 MB 포함), probe 캐시(.npz), 가상환경, 로그 대용량:** PPT에 불필요하고 용량이 크다. 일부는 재배포 금지 대상이다.
- **방송·TennisVL 영상 프레임이 들어간 화면**(`_original`, `P??_frames_and_json.png`, 11-27 점검 화면): 이용 권한 미확인(`DATA_TERMS.md`). 서버의 `experiments/presentation-visual-evidence-20261129/`에서만 연다.
- **블라인드 판정 대응표·판정표:** 평가 자료이며 발표 자료가 아니다.
- **8783 실제 서비스 화면 캡처:** 서버에서 헤드리스 브라우저를 실행할 수 없어 **아직 없다.**
  - `12_web_service/SERVICE_DEMO_GUIDE_1205.md` §3대로 사용자가 직접 캡처한다.
  - 캡처에는 "실제 모델 추론 화면(B_s42_e2, 12-05)"이라고 표기한다.
- **12-04 패키지의 SHA256SUMS·SOURCES:** 이 패키지의 `SHA256SUMS`·`SOURCES.tsv`로 대체했다.

## 5. 발표 표기 주의
- 전체 경기 처리는 **사후 처리이며 실시간이 아니다.**
- ZA는 개발용, AF는 외부 보조 평가다. AF 득점자 Acc는 기준선과 같다.
- test-B는 1회 평가이며 노출 기록을 인용한다.
- seed 1개라 안정성은 주장하지 않는다.
- TC 기술 인식은 **연구 성공(탐색적)**이지만 **서비스 적용은 NO-GO**다. 서비스 화면에 기술명이 나오지 않는 것이 정상이다.
- 방송 영상 프레임이 들어간 캡처는 내부 발표용으로만 쓰고, 외부 배포본에서는 가린다.
