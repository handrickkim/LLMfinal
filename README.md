# TennisCast AI — 테니스 포인트 영상을 보고 한국어로 해설하는 멀티모달 LLM

[![LLMfinal CPU checks](https://github.com/handrickkim/LLMfinal/actions/workflows/ci.yml/badge.svg)](https://github.com/handrickkim/LLMfinal/actions/workflows/ci.yml)

LLM 기말 프로젝트 제출 저장소입니다. 제출물은 모두 [`LLMfinal/`](LLMfinal/) 폴더에 있습니다. **이 페이지만 읽어도 연구 목적, 데이터, 학습, 결과, 서비스, 한계를 확인할 수 있게 정리했습니다.** 설치, GPU, 대용량 다운로드, 복호화가 필요 없습니다.

| 바로 보기 | 링크 |
|---|---|
| 실제 발표자료 39장 (PDF, 브라우저에서 바로 열림) | [TennisCast_AI_presentation_public_39slides.pdf](LLMfinal/presentation/TennisCast_AI_presentation_public_39slides.pdf) |
| 슬라이드 이미지 39장 | [LLMfinal/presentation/slides/](LLMfinal/presentation/slides/) |
| 교수님 평가 기준 9개별 근거 링크 | [§15](#15-교수님-평가-기준별-근거) |
| 검증 상태 (CPU 검증과 GPU 실행 구분) | [§16](#16-검증-상태-cpu-검증과-실제-gpu-실행-구분) |
| 전체 데이터·모델 (재현할 때만) | [§17](#17-전체-데이터와-모델-재현할-때만) |

> **PDF에 대하여.** 실제 발표에 쓴 파일의 공개용 사본(`.pptx`, 39장)을 LibreOffice로 PDF 변환했습니다. 원본 PPT와 연구 수치는 바꾸지 않았습니다. 공개용 사본은 방송 영상 2개(7·25번 슬라이드)만 회색 안내 화면으로 바꾼 것입니다([차이 설명](LLMfinal/presentation/README.md)). 원본 글꼴(맑은 고딕)이 변환 서버에 없어 Noto Sans CJK KR로 표시되므로 줄바꿈이 원본과 조금 다를 수 있습니다. 발표 표현 오류는 [정오표](LLMfinal/presentation/ERRATA.md)에 적었습니다.

## 한눈에 보는 결과

| 무엇을 | 결과 (연구 기록, 이번에 다시 학습·추론하지 않음) |
|---|---|
| 최종 모델 | **Qwen3-VL-4B + QLoRA 어댑터 B_s42_e2** (TennisVL 학습 6,442클립) |
| 최종 1회 평가 test-B 380클립 | 득점자 Macro-F1 **0.627 → 0.713** (이전 모델 r1 대비 +0.086, 95% CI [0.037, 0.140]), 정확도 67.4% → 72.6% (McNemar p = 0.029) |
| 파인튜닝 전후 val-B 680클립 | 득점자 Macro-F1 0.478 → 0.704, 5항목 모두 정답 0.0% → 31.8% |
| 한국어 해설 | 규칙 기반 생성기 v2(P0). 해설이 진술한 사실 4개가 모두 맞은 비율 43.4% → 51.1% (test-B) |
| 웹 서비스 | 영상 업로드 → 실제 모델 추론 → 5항목·해설·타임라인·음성. 343 MiB 경기 영상 자동 분할 51/51 구간 처리 |
| 한계 | 실경기(AF) 득점자 정확도 72.3%는 "항상 서버" 기준선과 같음. 자유형 해설 전문성은 입증하지 못함 |

![test-B 결과](LLMfinal/results/figures/test_b_r1_vs_b_s42_e2.png)

## 목차

1. [연구 배경과 목적](#1-연구-배경과-목적)
2. [전체 시스템 파이프라인](#2-전체-시스템-파이프라인)
3. [데이터 확보와 정제](#3-데이터-확보와-정제)
4. [실제 학습 입력 X와 정답 Y](#4-실제-학습-입력-x와-정답-y)
5. [Qwen3-VL-4B를 고른 이유](#5-qwen3-vl-4b를-고른-이유)
6. [QLoRA 파인튜닝](#6-qlora-파인튜닝)
7. [최종 모델 선정 근거](#7-최종-모델-선정-근거)
8. [파인튜닝 전후 실제 답변](#8-파인튜닝-전후-실제-답변)
9. [Val-B와 Test-B 성능](#9-val-b와-test-b-성능)
10. [한국어 해설 생성](#10-한국어-해설-생성)
11. [추가 실험: G2, M1, TC/TS](#11-추가-실험-g2-m1-tcts)
12. [실제 경기 평가](#12-실제-경기-평가)
13. [웹 서비스 구현과 실행 결과](#13-웹-서비스-구현과-실행-결과)
14. [실패 사례와 연구 한계](#14-실패-사례와-연구-한계)
15. [교수님 평가 기준별 근거](#15-교수님-평가-기준별-근거)
16. [검증 상태](#16-검증-상태-cpu-검증과-실제-gpu-실행-구분)
17. [전체 데이터와 모델](#17-전체-데이터와-모델-재현할-때만)

---

## 1. 연구 배경과 목적

시청자 댓글에서 "감탄사 위주 해설, 기술 설명 부족"이라는 아쉬움을 확인했습니다(사용자 제공 댓글 5건이며, 전체 시청자 조사는 아닙니다). 그래서 **경기 영상만 보고 어떤 포인트였는지 설명할 수 있는가**를 연구 질문으로 정했습니다.

| ![slide 2](LLMfinal/presentation/slides/slide-02.jpg) | ![slide 4](LLMfinal/presentation/slides/slide-04.jpg) |
|---|---|
| 슬라이드 2: 연구 배경 | 슬라이드 4: 진행 과정 (자체 데이터 → 도메인 파인튜닝 → 기술 분류 → 웹 서비스) |

## 2. 전체 시스템 파이프라인

해설을 모델이 바로 쓰게 하지 않고 **두 단계로 나눴습니다.** 영상에서 확인할 수 있는 사실만 모델이 예측하고, 문장은 예측한 사실만 써서 만듭니다.

```
포인트 영상 (또는 녹화 경기 → 자동 분할)
  → 8~16장 프레임 추출
  → Qwen3-VL-4B + QLoRA 어댑터 B_s42_e2
  → 5항목 JSON {서버, 타구 수, 마지막 타구, 종료 국면, 득점자}
  → 규칙 기반 한국어 해설 v2(P0)
  → 웹 화면 · 타임라인 · 브라우저 음성(TTS)
```

![slide 3](LLMfinal/presentation/slides/slide-03.jpg)

- 코드: 학습기 [train.py](LLMfinal/project/experiments/tennisvl-qlora-20261128/scripts/train.py), 해설 생성기 [bridge v2](LLMfinal/project/experiments/tennisvl-commentary-bridge-v2-20261128/), 웹 서버 [infer_server.py](LLMfinal/project/inference-web-20261201/infer_server.py)
- 구조 문서: [docs/architecture.md](LLMfinal/docs/architecture.md)

## 3. 데이터 확보와 정제

| 데이터 | 규모 | 라벨 | 용도 |
|---|---|---|---|
| TennisVL 공식 원본 (TennisExpert, Liu et al., 2026) | 202경기, train 35,480 / test 4,827클립 | 원시 타구별 주석 | 원격 ZIP에서 필요한 클립만 Range 다운로드 |
| **학습 B** | **6,442클립 · 165경기** | 자동 변환 | 최종 모델 학습 |
| Val-B / Test-B | 680클립 · 17경기 / 380클립 · 19경기 | 자동 변환 | 모델 선정 / 선정 후 1회 평가 |
| 자체 제작 ZA·AF | ZA 매칭 30, AF 매칭 119 | 사람 검수 | 실경기 평가 (학습 미사용) |
| TC / TS (기술 분류) | 학습 898 / 평가 240 | 메타 라벨 (평가 101 검수) | 기술 분류 연구 |

- 경기 단위로 나눠 학습·검증·테스트 사이 **클립·경기 중복 0**입니다. 선수는 겹칩니다(Test-B 21명 모두 학습 경기에 등장).
- 정제: 첫 서브 실패만 있는 영상 등 오류 제외, 경기당 최대 40클립, 정렬 불일치 테스트 1경기 제외. B 정답 6,442/6,442를 규칙으로 다시 변환해 일치 확인.
- 다운로드·파싱 코드: [parse_tennisvl.py](LLMfinal/project/experiments/tennisvl-integration-20261127/scripts/parse_tennisvl.py), 데이터 설명: [dataset/README.md](LLMfinal/dataset/README.md)

| ![slide 5](LLMfinal/presentation/slides/slide-05.jpg) | ![slide 10](LLMfinal/presentation/slides/slide-10.jpg) |
|---|---|
| 슬라이드 5: 데이터 출처와 용도 | 슬라이드 10: 최종 학습 데이터 6,442개와 다양성 |
| ![slide 6](LLMfinal/presentation/slides/slide-06.jpg) | ![slide 9](LLMfinal/presentation/slides/slide-09.jpg) |
| 슬라이드 6: 원본 필드와 사용 여부 | 슬라이드 9: 실제로 적용한 정제 |

## 4. 실제 학습 입력 X와 정답 Y

실제 B 학습 클립 하나(2025 롤랑가로스 여자 준결승, 3구 랠리)로 본 학습 쌍입니다. 출처: [DATA_PAIR_VERIFICATION.md](LLMfinal/project/experiments/addl-research-20261201/presentation_evidence_final/DATA_PAIR_VERIFICATION.md), [ANNOTATION_TO_TARGET_TABLE.md](LLMfinal/project/experiments/addl-research-20261201/presentation_evidence_final/ANNOTATION_TO_TARGET_TABLE.md)

**입력 X = 영상 프레임 12장 + 지시문(PROMPT5).** 선수 이름, 점수, 참조 해설은 넣지 않습니다. 프레임 이미지는 방송 화면이라 재배포 권한이 확인되지 않아 공개하지 않습니다(Release에 암호화).

```text
테니스 포인트 영상에서 시간 순서대로 뽑은 프레임입니다. 영상만 보고 아래 다섯 항목을 JSON 한 줄로만 출력하세요.
{"server": 서브한 선수, "shot_count": 랠리 타구 수, "last_shot": 마지막 타구 종류, "end_phase": 종료 단계, "point_winner": 포인트를 딴 선수}
- 선수는 화면 기준 '위쪽' 또는 '아래쪽'
- shot_count: 서브를 포함한 타구 수(정수, 12 이상이면 12)
- last_shot: 서브, 포핸드, 백핸드 중 하나
- end_phase: 서브 종료(에이스·더블폴트·리턴 실패) 또는 랠리 종료
JSON 외의 설명은 쓰지 마세요.
```

**원시 주석 (TennisVL) → 정답 Y**: [labels.py](LLMfinal/project/experiments/tennisvl-qlora-20261128/scripts/labels.py)의 `target()` 규칙으로 자동 변환합니다.

| 타구 | 친 선수 | type | wing | shot_outcome | 선수 y좌표 |
|---|---|---|---|---|---|
| 1 | Sabalenka | second serve | – | in | −11.88 (먼 쪽 = 위쪽) |
| 2 | Swiatek | return | backhand | in | 13.23 |
| 3 | Sabalenka | stroke | backhand | unforced-error | −11.76 |

```json
{"server": "위쪽", "shot_count": 3, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "아래쪽"}
```

이 예측을 해설 생성기에 넣으면 "3구 랠리 끝에 아래쪽 선수가 위쪽 선수의 서브 포인트를 빼앗습니다."가 나옵니다.

**공개 정답 파일의 실제 행** ([dataset/train_B_6442.jsonl](LLMfinal/dataset/train_B_6442.jsonl), val/test도 같은 형식):

```json
{"clip_id": "20240114-M-Australian_Open-R128-Dino_Prizmic-Novak_Djokovic_11403_11507", "target": {"server": "아래쪽", "shot_count": 1, "last_shot": "서브", "end_phase": "서브 종료", "point_winner": "아래쪽"}}
{"clip_id": "20240114-M-Australian_Open-R128-Dino_Prizmic-Novak_Djokovic_108913_109126", "target": {"server": "위쪽", "shot_count": 6, "last_shot": "포핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}}
```

학습 6,442행의 종료 국면·마지막 타구 분포: 랠리 종료+포핸드 2,620 / 랠리 종료+백핸드 1,849 / 서브 종료+서브 793 / 서브 종료+포핸드 608 / 서브 종료+백핸드 572.

| ![slide 8](LLMfinal/presentation/slides/slide-08.jpg) | ![slide 28](LLMfinal/presentation/slides/slide-28.jpg) |
|---|---|
| 슬라이드 8: 입력 X와 정답 Y | 부록 28: 학습 데이터 분포 |

## 5. Qwen3-VL-4B를 고른 이유

- 영상(여러 프레임)과 텍스트를 함께 입력받고, 가중치가 공개되어 있습니다.
- RTX 4070 12 GB에서 NF4 4-bit + LoRA로 **실제 학습에 성공**했습니다(최대 예약 메모리 10.81 GiB, 약 6.6시간).
- 8B는 추론은 됐지만 같은 QLoRA 설정에서 GPU 메모리가 부족해 학습에 실패했습니다([qwen3vl_8b_feasibility_summary.json](LLMfinal/results/metrics/qwen3vl_8b_feasibility_summary.json)).

![slide 11](LLMfinal/presentation/slides/slide-11.jpg)

## 6. QLoRA 파인튜닝

| 설정 | 값 |
|---|---|
| 기반 모델 | Qwen3-VL-4B, NF4 4-bit, 시각 인코더 동결 |
| LoRA | r = 16, α = 32 |
| 학습률·누적 | 1e-4, gradient accumulation 4 |
| 규모 | 6,442클립 × 2 epoch = 3,222 optimizer step |
| epoch 평균 학습 손실 | 0.0687 → 0.0578 |

- 설정 파일: [B_s42/config.json](LLMfinal/project/experiments/addl-research-20261201/B/runs/B_s42/config.json), 실행기: [B/scripts/run.py](LLMfinal/project/experiments/addl-research-20261201/B/scripts/run.py), step별 손실: [training_loss_tennisvl_b_s42.csv](LLMfinal/results/metrics/training_loss_tennisvl_b_s42.csv)

![B_s42 학습 손실](LLMfinal/results/figures/b_s42_e2_training_loss.png)

## 7. 최종 모델 선정 근거

**선정 규칙은 12월 1일에 미리 고정**했습니다([PROTOCOL.md](LLMfinal/project/experiments/addl-research-20261201/protocol/PROTOCOL.md)). Val-B 680클립 득점자 Macro-F1에서 기준 모델 A보다 0.0592(A의 두 seed 차이) 넘게 높고, 95% CI 하한이 0보다 크며, 다른 항목이 허용 범위 안이어야 합니다. 통과한 후보는 B_s42_e2 하나였고, test-B는 선정한 뒤 한 번만 평가했습니다.

| 후보 | 학습 클립 · epoch | Val-B Macro-F1 | A 대비 Δ [95% CI] | 판정 |
|---|---|---|---|---|
| A_s42_e2 (= r1) | 3,113 · 2 | 0.625 | 기준 | — |
| **B_s42_e2** | 6,442 · 2 | **0.704** | +0.079 [0.037, 0.119] | **선정** |
| B_s43_e2 | 6,442 · 2 | 0.680 | +0.055 [0.021, 0.095] | 임계값 미달 |
| D_s42_e1 | 21,236 · 1 | 0.642 | +0.017 [−0.016, 0.048] | 미달 |

- B_s43도 올랐지만 임계값에 못 미쳐 seed 편차가 있습니다. D는 1 epoch만 학습해 데이터 규모 효과를 통제한 비교가 아닙니다.

![slide 13](LLMfinal/presentation/slides/slide-13.jpg)

## 8. 파인튜닝 전후 실제 답변

같은 영상, 같은 프레임, 같은 PROMPT5로 12월 4일에 저장한 실제 응답입니다(대표 8클립 중 클립 4). **대표 성공 사례이며 정확도 100%가 아닙니다.** 8클립 전체 원문: [Q0_JSON_BEFORE_AFTER.md](LLMfinal/project/experiments/addl-research-20261201/presentation_final_1205/FINAL_PRESENTATION_PACKAGE_1205/05_model_results/answers_before_after/Q0_JSON_BEFORE_AFTER.md)

| | 출력 | 정답 일치 |
|---|---|---|
| 정답 | `{"server":"아래쪽","shot_count":5,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}` | |
| 파인튜닝 전 (원본 4B) | `{"server":"아래쪽","shot_count":12,"last_shot":"백핸드","end_phase":"래리 종료","point_winner":"아래쪽"}` | 1/5 |
| 파인튜닝 후 (B_s42_e2) | `{"server":"아래쪽","shot_count":5,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}` | 5/5 |

원본 모델은 8클립 모두 타구 수 12, 종료 국면을 허용 어휘 밖("라리/래리 종료")으로 썼습니다. 그래서 파인튜닝 효과에는 **출력 형식 학습 효과가 섞여 있고**, 인식 향상은 형식 문제가 없는 서버·득점자로 판단해야 합니다.

![slide 14](LLMfinal/presentation/slides/slide-14.jpg)

## 9. Val-B와 Test-B 성능

**Val-B 680클립 (선정용): 원본 4B vs 최종 B** — [val_b_finetune_before_after.json](LLMfinal/results/metrics/val_b_finetune_before_after.json)

![val-B 전후 비교](LLMfinal/results/figures/val_b_finetune_before_after.png)

- 득점자 Macro-F1 0.478 → 0.704, 정확도 50.3% → 73.5%. 5항목 모두 정답 0/680 → 216/680.
- "항상 서버 득점" 기준선은 65.6%입니다.

**Test-B 380클립 (선정 후 1회): 이전 모델 r1 vs 최종 B** — [test_b_final_compare.json](LLMfinal/results/metrics/test_b_final_compare.json)

| test-B 380 | r1_e2 | B_s42_e2 |
|---|---|---|
| 득점자 Macro-F1 (서버/리시버 역할 기준) | 0.627 | **0.713** (차이 95% CI [+0.037, +0.140]) |
| 득점자 정확도 | 67.4% | 72.6% (McNemar 48:28, p = 0.029; 항상 서버 기준선 60.3%) |
| 5항목 모두 정답 | 24.7% | 30.3% |
| 마지막 타구 정확도 | 56.6% | 51.3% (하락, Macro-F1은 0.503 → 0.580) |
| P0 해설 4개 사실 모두 정답 | 43.4% | 51.1% |

## 10. 한국어 해설 생성

모델이 예측한 5항목만 입력으로 받는 **규칙 기반 생성기 v2(P0)** 가 문장을 만듭니다. 입력에 없는 정보를 지어내지 않도록 설계했습니다. 코드: [bridge v2](LLMfinal/project/experiments/tennisvl-commentary-bridge-v2-20261128/)

| 지표 (val340, r1 저장 예측 340개) | v1 → v2 |
|---|---|
| 종료 국면 표현 정확 | 80.6% → 96.5% |
| 한 문장 안 선수 이름 반복 | 79.7% → 0% |
| 입력 근거 없는 표현 | 64건 → 0건 |
| 사람 평가 자연스러움 (5점, 정답 5항목 입력) | v2 4.565, v3.1 4.201 |

예: v1 "Zverev 선수가 서브한 포인트에서 2구 랠리 끝에 Zverev 선수가 포인트를 가져갑니다." → v2 "리턴 단계에서 끝난 2구 포인트, Zverev 선수가 자신의 서브 포인트를 가져갑니다."

![해설 평가](LLMfinal/results/figures/commentary_evaluation.png)

## 11. 추가 실험: G2, M1, TC/TS

**G2 — 자유형 질문 답변 (val-B 8클립 × 5질문, 연구자 1인 평가, 완전 블라인드 아님)**

| 지표 | 원본 4B | B_s42_e2 | M1 (별도 판정) |
|---|---|---|---|
| 질문 준수 평균 (0–2) | 1.20 | 0.90 | 1.30 |
| 5항목 사실 정답률 | 58% (11/19) | 81% (13/16) | 45% (58/128) |
| 판단 불가 진술 | 113 | 65 | 5 |

- 사실 정확도는 올랐지만 자유형 답변 품질은 오르지 않았습니다. 그래서 VLM은 5항목 인식만 맡기고 문장은 규칙 기반 v2가 만듭니다.
- **M1 (JSON + 해설 다중 과제 학습)**: val-B 득점자 정확도가 대조군보다 4.1%p 낮아 사전 허용치(−1.5%p)를 못 지켜 채택하지 않았습니다([m1_multitask_eval_val_b.json](LLMfinal/results/metrics/m1_multitask_eval_val_b.json)).

**TC/TS — 타구 기술 6종 분류 (학습 898, 평가 240·39경기)** — 문서: [docs/shot_technique.md](LLMfinal/docs/shot_technique.md)

- 정상 라벨 TC Macro-F1 **0.533** (95% CI 0.468–0.586). 라벨을 섞은 TS와 비교하는 등 사전 성공 기준 4/4를 통과했습니다.
- 마지막 타구 근처 프레임(C1)이 균등 추출(A8 0.253)보다 훨씬 좋았습니다.
- 정확도 58%, 그라운드 30%, 로브 10%라서 **서비스에는 적용하지 않았습니다(NO-GO).** 평가 39경기는 B 학습 경기와 겹쳐 새 경기 일반화 평가는 아닙니다.

| ![TC/TS Macro-F1](LLMfinal/results/figures/technique_tc_ts_macro_f1.png) | ![기술별 재현율](LLMfinal/results/figures/technique_tc_recall_by_class.png) |
|---|---|
| TC/TS Macro-F1 | 기술별 재현율 |

## 12. 실제 경기 평가

TennisVL이 아닌 자체 제작 경기 영상으로 전체 시스템을 평가했습니다. 출처: [full_match_eval_za_af_1204.json](LLMfinal/results/metrics/full_match_eval_za_af_1204.json)

| 경기 | 결과 |
|---|---|
| AF 3세트 (외부 보조, 매칭 119) | 득점자 정확도 72.3% = 항상 서버 기준선 72.3%. Macro-F1은 기준선보다 +0.244 [0.141, 0.340]. 해설 사실 전부 정답 68.1% (타구 수 정답이 없어 제외) |
| ZA 1세트 (분할기 개발용, 매칭 30) | 타구 수 정확도 20.7% (6/29), 마지막 타구 42.9% (12/28). 해설 사실 전부 정답 20.0% |

**실경기에서는 아직 오류가 많습니다.** 방송 클립에서 얻은 성능이 촬영 조건이 다른 실제 경기로 그대로 옮겨지지 않았습니다.

![실경기 결과](LLMfinal/results/figures/full_match_winner_vs_baseline.png)

## 13. 웹 서비스 구현과 실행 결과

최종 B_s42_e2 + v2 P0로 실제 GPU 추론을 한 서비스 화면입니다(12월 9일 캡처, 방송 화면·서버 경로 가림). 코드: [inference-web-20261201/](LLMfinal/project/inference-web-20261201/), 문서: [docs/web_service.md](LLMfinal/docs/web_service.md)

| ![slide 24](LLMfinal/presentation/slides/slide-24.jpg) | ![slide 35](LLMfinal/presentation/slides/slide-35.jpg) |
|---|---|
| 슬라이드 24: 포인트 1개 실제 추론. 5/5 일치(학습 포함 클립이라 기능 시연용), 모델 생성 4.54초, GPU 최대 4,444 MiB | 부록 35: 업로드 → 추론 진행 → 타임라인 → 음성·다운로드 |
| ![slide 26](LLMfinal/presentation/slides/slide-26.jpg) | ![slide 34](LLMfinal/presentation/slides/slide-34.jpg) |
| 슬라이드 26: 343 MiB 경기 영상(679초)을 426초에 분석, 자동 분할 51/51 구간 해설 | 부록 34: 전체 경기 분석 ImportError 원인과 최소 수정 |

- 다운로드 API 3종(result.json, commentary.txt, timeline.json)은 HTTP 200이고 저장 파일과 바이트 단위로 같았습니다. 음성은 `speechSynthesis.speaking = true`까지만 확인했고 실제 소리는 검증하지 않았습니다.
- 시연 녹화 영상(약 24초, 슬라이드 25)은 방송 화면이 들어 있어 공개 사본에서 뺐고, 원본은 Release에 암호화해 두었습니다.

## 14. 실패 사례와 연구 한계

**파인튜닝 후에도 틀린 사례 (대표 클립 3)**: 2구째 포핸드로 끝난 랠리를 B는 백핸드·서브 종료로 읽고 득점자도 반대로 예측했습니다(2/5). 대표 8클립 중 5/5 일치는 3클립뿐입니다.

![slide 30](LLMfinal/presentation/slides/slide-30.jpg)

**한계**

- 실경기 일반화가 약합니다. AF 득점자 정확도가 "항상 서버" 기준선과 같습니다(§12).
- 5항목 모두 정답은 test-B 30.3%에 그칩니다. 마지막 타구 정확도는 r1보다 떨어졌습니다.
- 선수는 학습·테스트에 겹칩니다. 새 선수 일반화는 평가하지 않았습니다.
- seed 2개로는 안정성을 주장할 수 없습니다(B_s43은 임계값 미달).
- 파인튜닝 전후 차이에는 출력 형식 학습 효과가 섞여 있습니다(§8).
- 해설 문장은 규칙 기반입니다. 자유형 해설의 전문성은 입증하지 못했고, 사람 평가는 연구자 1인 또는 소수입니다.
- 기술 분류(TC)는 서비스에 넣을 수준이 아닙니다.
- 데이터 이용 조건 때문에 영상·원시 주석·어댑터는 공개하지 않고 암호화해 두었습니다(§17).

더 자세한 내용: [docs/limitations.md](LLMfinal/docs/limitations.md), [발표 이후 추가 확인 사항](LLMfinal/docs/POST_PRESENTATION_NOTES.md)

## 15. 교수님 평가 기준별 근거

12월 3일에 확인한 9개 기준([PRESENTATION_REQUIREMENTS.md](LLMfinal/project/experiments/addl-research-20261201/presentation_final_1205/FINAL_PRESENTATION_PACKAGE_1205/01_summary/PRESENTATION_REQUIREMENTS.md))입니다. 슬라이드 번호는 [PDF](LLMfinal/presentation/TennisCast_AI_presentation_public_39slides.pdf) 기준이며, "자체 점검"은 발표 부록 37의 판단입니다(실제 평가 점수 아님).

| # | 평가 기준 | 슬라이드 | 코드 | 데이터 | 실험 결과 | 자체 점검 |
|---|---|---|---|---|---|---|
| 1 | 프로젝트 개발 목적 | [2](LLMfinal/presentation/slides/slide-02.jpg)–[4](LLMfinal/presentation/slides/slide-04.jpg) | — | — | §1 | 충족 |
| 2 | 데이터 확보 경로와 방법 | [5](LLMfinal/presentation/slides/slide-05.jpg)–[9](LLMfinal/presentation/slides/slide-09.jpg), [39](LLMfinal/presentation/slides/slide-39.jpg) | [parse_tennisvl.py](LLMfinal/project/experiments/tennisvl-integration-20261127/scripts/parse_tennisvl.py), [rebuild_full_jsonl.py](LLMfinal/dataset/rebuild_full_jsonl.py) | [dataset/](LLMfinal/dataset/) | [DATA_PAIR_VERIFICATION.md](LLMfinal/project/experiments/addl-research-20261201/presentation_evidence_final/DATA_PAIR_VERIFICATION.md) | 충족 |
| 3 | 학습 데이터 종류·규모·다양성·충분성 | [5](LLMfinal/presentation/slides/slide-05.jpg)–[10](LLMfinal/presentation/slides/slide-10.jpg), [28](LLMfinal/presentation/slides/slide-28.jpg) | [labels.py](LLMfinal/project/experiments/tennisvl-qlora-20261128/scripts/labels.py) | [train_B_6442.jsonl](LLMfinal/dataset/train_B_6442.jsonl) | §3, §4 | 부분 (충분성 미입증) |
| 4 | 모델 전체 파이프라인 | [3](LLMfinal/presentation/slides/slide-03.jpg), [7](LLMfinal/presentation/slides/slide-07.jpg)–[8](LLMfinal/presentation/slides/slide-08.jpg) | [train.py](LLMfinal/project/experiments/tennisvl-qlora-20261128/scripts/train.py), [infer_server.py](LLMfinal/project/inference-web-20261201/infer_server.py) | — | [architecture.md](LLMfinal/docs/architecture.md) | 충족 |
| 5 | 파인튜닝 방법과 학습 과정 | [11](LLMfinal/presentation/slides/slide-11.jpg)–[13](LLMfinal/presentation/slides/slide-13.jpg), [29](LLMfinal/presentation/slides/slide-29.jpg) | [run.py](LLMfinal/project/experiments/addl-research-20261201/B/scripts/run.py), [config.json](LLMfinal/project/experiments/addl-research-20261201/B/runs/B_s42/config.json) | [학습 손실 CSV](LLMfinal/results/metrics/training_loss_tennisvl_b_s42.csv) | §6, §7 | 충족 |
| 6 | 실제 경기 영상 입력과 직접 질문 과정 | [7](LLMfinal/presentation/slides/slide-07.jpg)–[8](LLMfinal/presentation/slides/slide-08.jpg), [14](LLMfinal/presentation/slides/slide-14.jpg), [18](LLMfinal/presentation/slides/slide-18.jpg), [24](LLMfinal/presentation/slides/slide-24.jpg)–[25](LLMfinal/presentation/slides/slide-25.jpg), [35](LLMfinal/presentation/slides/slide-35.jpg) | [PROMPT5 (train.py)](LLMfinal/project/experiments/tennisvl-qlora-20261128/scripts/train.py) | — | [G2 집계](LLMfinal/results/metrics/human_eval_blind_g2_1205.json) | 부분 (자유 질문 시연 없음) |
| 7 | 파인튜닝 전후 실제 답변 변화 | [14](LLMfinal/presentation/slides/slide-14.jpg)–[16](LLMfinal/presentation/slides/slide-16.jpg), [30](LLMfinal/presentation/slides/slide-30.jpg) | [compare_models.py](LLMfinal/project/experiments/addl-research-20261201/scripts/compare_models.py) | [Q0 답변 원문](LLMfinal/project/experiments/addl-research-20261201/presentation_final_1205/FINAL_PRESENTATION_PACKAGE_1205/05_model_results/answers_before_after/Q0_JSON_BEFORE_AFTER.md) | [val-B](LLMfinal/results/metrics/val_b_finetune_before_after.json), [test-B](LLMfinal/results/metrics/test_b_final_compare.json) | 충족 |
| 8 | 테니스 도메인 전문성 향상 여부 | [17](LLMfinal/presentation/slides/slide-17.jpg)–[22](LLMfinal/presentation/slides/slide-22.jpg) | [bridge v2](LLMfinal/project/experiments/tennisvl-commentary-bridge-v2-20261128/), [technique_1205/](LLMfinal/project/experiments/addl-research-20261201/technique_1205/) | — | [TC/TS 분석](LLMfinal/results/metrics/technique_tc_ts_analysis.json) | 평가 수행, 전문가 수준 미입증 |
| 9 | 실제 서비스 작동 화면과 결과 | [23](LLMfinal/presentation/slides/slide-23.jpg)–[26](LLMfinal/presentation/slides/slide-26.jpg), [34](LLMfinal/presentation/slides/slide-34.jpg)–[35](LLMfinal/presentation/slides/slide-35.jpg) | [inference-web-20261201/](LLMfinal/project/inference-web-20261201/), [match_analysis.py](LLMfinal/project/inference-web-20261201/match_analysis.py) | — | [대용량 검증](LLMfinal/results/metrics/web_large_video_verification_1205.json), [실경기](LLMfinal/results/metrics/full_match_eval_za_af_1204.json) | 충족 |

## 16. 검증 상태: CPU 검증과 실제 GPU 실행 구분

| 구분 | 내용 | 상태 |
|---|---|---|
| **GPU 실제 실행 (연구 당시 기록)** | QLoRA 학습, val-B·test-B 추론, G2 답변 생성, 웹 서비스 실제 추론 | 연구 기간(2026-11 ~ 12-09)에 실행. 로그·클립별 예측·화면이 기록으로 남아 있음. **제출 정리 때 다시 실행하지 않음** |
| **CPU 검증 (제출 정리 때 실행)** | 저장된 예측으로 지표 재계산(0.713 / 72.63% / 30.26%, McNemar p = 0.0286), 발표 수치 27/27 대조, 라벨 해시, 해설 생성기 전수 검사, 문서 링크 | 전부 PASS. GitHub Actions에서 push마다 실행(위 배지) |
| **MOCK 웹 흐름 (CPU)** | 업로드·결과 화면 흐름만 확인 | 6/6 PASS. **실제 모델 추론 검증이 아님** |
| **데이터 무결성 (CPU)** | 원시 JSON → 라벨 재생성 바이트 일치, 프레임 재생성 SHA 일치, Release 전체 받기·복호화·복원 | 전부 PASS (2026-12-15) |

- CI 정의: [.github/workflows/ci.yml](.github/workflows/ci.yml), 실행 기록: [Actions](https://github.com/handrickkim/LLMfinal/actions)
- 검증 항목 전체와 실행하지 않은 것: [docs/SUBMISSION_DETAILS.md §5](LLMfinal/docs/SUBMISSION_DETAILS.md)

## 17. 전체 데이터와 모델 (재현할 때만)

평가에는 위 내용으로 충분합니다. 직접 재현하려는 경우에만 받으면 됩니다.

| 자료 | 위치 |
|---|---|
| 코드 전체, 클립 목록과 5항목 정답, 집계 지표, 그림 | 이 저장소 (평문) |
| 모든 실험의 텍스트 기록 | [Release `v1-submission`](https://github.com/handrickkim/LLMfinal/releases/tag/v1-submission) (평문) |
| 영상 클립 23,036개, 원시 주석, LoRA 어댑터 62개(최종 B_s42/epoch2 포함), 실제 발표 원본 | 같은 Release, **암호화** (약 56 GB, 비밀번호는 제출자가 따로 전달) |

```bash
cd LLMfinal
bash reproduce/get_all_data.sh DL DATA     # 받기 → SHA 확인 → 복호화 → 복원 → 검사 (약 45분)
```

- 받는 방법과 데이터 이용 조건 검토: [docs/DATA_ACCESS.md](LLMfinal/docs/DATA_ACCESS.md)
- 실행·재현 절차(학습·추론은 GPU 필요): [reproduce/README.md](LLMfinal/reproduce/README.md)
- 폴더 구조, 자료 제공 방식, 검증 기록, 이용 조건 전체: [docs/SUBMISSION_DETAILS.md](LLMfinal/docs/SUBMISSION_DETAILS.md)
- 원 연구 저장소: <https://github.com/handrickkim/tennis-ai-commentary> (기준 커밋 `b2546851239bb78a9964c07d75537b06d04ed9bd`)

**이용 조건.** TennisVL은 학술 연구 목적으로만 쓸 수 있습니다. 암호화 자료와 비밀번호는 과제 평가를 위한 열람·재현에만 쓰고 다시 배포하지 말아 주십시오. Qwen3-VL 가중치에는 모델 허브의 라이선스가 적용됩니다.
