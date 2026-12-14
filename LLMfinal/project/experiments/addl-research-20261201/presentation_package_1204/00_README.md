# 최종 발표(12-08) PPT 제작용 자료 폴더 (12-04 구성)

- **구성 방식:** 기존 결과 파일은 **복사본**이고 원본은 수정하지 않았다. 신규 추론과 학습은 하지 않았다. 각 파일의 원본 경로는 `SOURCES.tsv`에, 해시는 `SHA256SUMS`에 있다.
- **신규 생성물(CPU, 기존 결과 값만 사용):**
  - `01_evidence/FINAL_AUDIT_1204.md`
  - `02_figures/new/*.png`와 `02_figures/FIGURES.md`(그래프 값 표)
  - `03_dataset/B_tournament_gender.json`
  - `06_answers_before_after/Q0_JSON_BEFORE_AFTER.md`
  - 재생성 스크립트: `_build/build_package.py`
- **표기:** [실측]은 결과 파일 수치, [해석]은 연구자 해석, [미검증]은 확인하지 못한 항목이다.

## 먼저 읽을 것
1. `01_evidence/PRESENTATION_EVIDENCE_1204.md`: 평가 기준별 근거 17절, 슬라이드 초안 18장, 예상 질문.
2. `01_evidence/FINAL_AUDIT_1204.md`: ZA·AF 지표별 분모, 타구 수 오류 정정, AF 부분 검증, 누락 처리, 기준선 비교, 속도와 실시간의 차이. **§8 정정 사항을 PPT에 반영한다.**

## 폴더
| 폴더 | 내용 |
|---|---|
| `01_evidence/` | 발표 근거, 흐름, 교수님 평가 기준(`PRESENTATION_REQUIREMENTS.md`), 최종 검토 |
| `02_figures/new/` | 신규 그래프 5개: G1 전후 비교(val-B), test-B 비교, B 데이터 구성, 서비스 득점자 대 기준선, 서비스 지표별 맞음/틀림과 분모 |
| `02_figures/existing/` | 기존 그래프: 최종 모델·M1 학습 손실, 데이터 규모 실험(val-B, 12-02) 8개와 `scale_valB_summary.md` |
| `03_dataset/` | 데이터 설계 근거, 이용 조건, 분포(A·B·C·D·val-B), 대회·성별, 분할 누출 검사, 원본 규모(11-29 문서) |
| `04_training/` | 최종 모델 학습 설정(`config.json`), 학습 보고(`training_report.json`), 사전 고정 프로토콜, 최종 선정, 후보 비교, M1 사전 등록·평가 |
| `05_model_results/` | G1 파인튜닝 전후(val-B·val340), test-B 최종 1회와 노출 기록, G0 영상 의존성 |
| `06_answers_before_after/` | 파인튜닝 전후 실제 답변 원문(Q0 JSON, 8클립), 실제 서비스 출력 예(실시간 추론 3클립) |
| `07_service/` | 서비스 검증 보고, ZA·AF 채점(행 단위), 통합·일관성 결과, 해시 확인, 진행률과 처리 시간 기록 |

## 포함하지 않은 것과 이유
- **블라인드 판정 대응표**(`qa/report/rating_key.csv`, `qa/report_m1/rating_key_m1.csv`): 지시에 따라 제외했다.
- **판정표·판정 화면**(`rating_sheet*.csv`, `RATING_CLIPS.md`, `RATING_GUIDE.md`): 판정 자료이며 발표 자료가 아니다.
- **모델 표시가 붙은 G2 자유형 답변(Q1–Q5)과 M1 답변**(`qa_outputs.jsonl`의 Q1–Q5, `qa_table.md`, `expert_table.md`, `qa_auto.csv`, `qa/report/screens/`, `M1/results/qa_outputs_m1.jsonl`, `screens_1204/m1_answers.html`): 블라인드 판정 대상이라 대응표와 같은 정보다. **판정 완료 후** 원본 위치에서 추가한다.
- **방송 영상·프레임:** 외부 배포 금지(`03_dataset/DATA_TERMS.md`). 사례 화면은 원본 위치에서만 연다(아래).
- **11-29 이전 시스템 그래프**(`tennis-commentary-final-presentation-evidence-20261129/figures/`): 이전 모델(r1)과 이전 사람 평가 기준이라 현재 결과와 섞이지 않게 제외했다.

## 원본 위치에서 열 화면 (저장 결과 재현, 실시간 추론 아님)
- `experiments/addl-research-20261201/presentation_1203/screens_1204/za_cases.html`, `af_cases.html`: 성공·실패 사례(프레임·모델 JSON·정답·해설). 프레임을 상대 경로로 연결하므로 복사하지 않았다.
- 실제 서비스 화면 캡처는 아직 없다(헤드리스 브라우저 실행 불가). 사용자가 8783에서 직접 캡처해야 한다. 접속 방법은 `07_service/FINAL_SUMMARY_1204.md`에 있다.

## 발표에서 지킬 표기
- **실시간 추론 화면과 저장 결과 재현 화면을 구분한다.** 전체 경기 처리는 **사후 처리이며 실시간 중계가 아니다**(`FINAL_AUDIT_1204.md` §7).
- **ZA**는 개발용이다(분할 정답이 순환 구조).
- **AF**는 외부 보조 평가다(완전한 독립 아님). AF 해설 0.681은 타구 수를 뺀 **부분 검증**이다. AF 득점자 Acc는 **기준선과 같다**.
- **test-B**는 1회만 평가했고 노출 기록(`05_model_results/TESTB_EXPOSURE_NOTE_1203.md`)을 인용한다. 재평가와 추가 접근은 금지다.
- **M1**은 사전 등록 기준을 충족하지 못한 음성 결과다. 지정 해설 형식 학습과 인식 저하를 나눠 말한다. D·R3의 유사성은 출력 수준의 관찰이다.
- seed 1–2개로는 안정성을 주장하지 않는다. 사람 블라인드 판정은 미완료다.
