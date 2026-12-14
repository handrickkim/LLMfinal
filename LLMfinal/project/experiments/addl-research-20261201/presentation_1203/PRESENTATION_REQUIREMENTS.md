# 최종 발표(12-08) 평가 기준과 근거 자료 대응표

이 문서를 최종 PPT 제작 기준으로 쓴다. 12-03에 교수님 평가 기준을 확인해 작성했다.

## 1. 평가 기준
1. 프로젝트 개발 목적
2. 데이터 확보 경로와 방법
3. 실제 학습 데이터의 종류, 규모, 다양성, 충분성
4. 모델 전체 파이프라인
5. 파인튜닝 방법과 학습 과정
6. 실제 경기 영상을 입력하고 모델에 직접 질문하는 과정
7. 파인튜닝 전후 모델의 실제 답변 변화
8. 테니스 도메인 전문성 향상 여부
9. 실제 서비스 작동 화면과 결과

기존 A/B/C/D 비교는 파인튜닝된 모델끼리의 비교다. 그래서 **원본 Qwen3-VL-4B와 최종 모델의 직접 비교**를 핵심 결과로 추가한다.

## 2. 근거 자료 대응
상태 표기:
- ✅ 기존 기록으로 확보
- 🟡 CPU로 만들 수 있음(아직 만들지 않음)
- 🔴 GPU나 승인이 필요

| 기준 | 근거 자료 | 상태 | 위치와 비고 |
|---|---|---|---|
| 1 | 개발 목적 | ✅ | `final-presentation-evidence-20261129/01_PROJECT_OVERVIEW.md` |
| 2 | 데이터 다운로드와 확보 기록 | ✅ | 다운로드 로그 위치: `tennisvl-qlora-20261128/logs/download.jsonl`과 `logs_download.txt`, `addl-research/pool/logs/download.jsonl`(풀 19,183클립), `B/plan/download_plan.json` |
| 3 | 학습 데이터 구성과 분포 | ✅ / 🟡 | 기존 분포 파일: A 3,113(`tennisvl-qlora/data/distribution.json`), B 6,442(`B/plan/B_distribution_vs_A.json`). 최종 모델 기준 표와 그림은 CPU로 만든다 |
| 3 | 원본 데이터와 변환된 학습 데이터 예시 | ✅ | 원본 메타(`tennisvl-integration/meta/rallies_*.jsonl`, 영문 해설 포함)와 변환 결과(`train.jsonl` target 5항목) |
| 4 | 모델 전체 파이프라인 | ✅ / 🟡 | 기존 `architecture.md`, `05_COMMENTARY_SYSTEM.md`. 최종 구성(B 데이터 + v2 + P1 정책)에 맞춘 그림 갱신이 필요하다 |
| 5 | 파인튜닝 코드와 설정 | ✅ | `tennisvl-qlora/scripts/train.py`, `B/scripts/run.py`, `B/runs/B_s42/config.json`. FINAL_SELECTION에 해시가 고정된다 |
| 5 | Training Loss 그래프 | ✅ / 🟡 | r1 그래프는 `presentation-visual-evidence/01_r1_train_loss`에 있다. 최종 모델(B_s42 예정)의 `steps.jsonl` 그래프는 FINAL_SELECTION 뒤 CPU로 약 1분이면 만든다 |
| 6 | 원본 모델에 실제 질문하고 답을 받은 화면 | 🔴 | 기존 기록은 PROMPT5 JSON 원출력뿐이다(val340). 자유형 질문 답변은 G2가 필요하다 |
| 6 | 파인튜닝 모델에 실제 질문하고 답을 받은 화면 | ✅ / 🔴 | JSON 원출력은 `04_vlm_input_output`(r1)과 val-B 저장 예측에 있다. 자유형 답변은 G2가 필요하다 |
| 7 | 파인튜닝 전후 성능 비교표 | ✅ (val340, 대 r1) / 🔴 (val-B, 대 최종) | `FT_BEFORE_AFTER.md` §1-1. 최종 모델과의 같은 val-B 비교는 G1이 필요하다 |
| 7 | 실제 답변 변화 사례 | ✅ / 🔴 | 미학습 모델의 상수 출력 붕괴 사례(val340)는 있다. 대표 8클립 사례는 G2가 필요하다 |
| 8 | 전문가 해설 비교표 | 🟡 / 🔴 | TennisVL 참조 해설과 최종 모델 v2 해설은 있다. 원본 모델 해설은 G2, 중계 전사는 도구 승인이나 사람 전사가 필요하다 |
| 9 | 최종 서비스 실제 시연 화면 | 🔴 | `SERVICE_EVAL_PLAN.md` §5(GPU, 새 설정과 포트, 승인 필요). 기존 8771 화면은 r1 저장 예측과 v1 해설이므로 최종 구성이 아니다 |

## 3. 발표에서 지킬 표현 원칙
- 파인튜닝 전후 향상에는 **출력 형식과 어휘 학습 효과**가 섞여 있다. 예를 들어 미학습 모델은 종료 국면을 '라리 종료'처럼 허용 어휘 밖으로 써서 0점을 받았다. 서버와 득점자처럼 형식 문제가 없는 항목으로 인식 향상을 말한다.
- 최종 모델은 **구조화된 5항목 예측**만 학습했다. 자유형 해설 전문성이 향상됐다고 가정하지 않으며, G2 출력에서 확인된 범위만 말한다.
- 해설 문장은 규칙 기반 v2가 만든다. 모델이 직접 해설을 쓰는 것이 아니다.
- val-B는 선정용 데이터다. 독립 성능은 test-B 1회 결과(승인 후)로만 말한다. AF는 외부 보조 평가다.
- 두 seed로는 안정성을 주장하지 않는다. Mock 결과와 실제 결과는 구분해서 표시한다.
- 기존 `final-presentation-evidence-20261129`는 r1을 최종으로 가정하고 작성됐다. FINAL_SELECTION에 맞춰 갱신해야 한다.

## 4. 추가 근거 (12-03 오후)
- 데이터셋 선정과 학습 설계 근거: `DATASET_DESIGN_RATIONALE.md`
  - 참조 해설의 영상 밖 정보 의존(93.2%는 자동 키워드 추정치이며 전문가 검수 전)
  - 참조 해설과 메타 불일치 사례
  - 5항목을 고른 이유
  - 학습 효과, 해설 전문성 한계, 향후 확장의 구분표
- 확장 후보(6항목) 준비: `../domain_1203/FINISH_CAUSE_PREP.md` (미승인, 향후 과제)
- test-B 노출 가능성 기록: `../results/pre_test/TESTB_EXPOSURE_NOTE_1203.md` (판정 미확인, test-B 결과 보고 때 인용)
