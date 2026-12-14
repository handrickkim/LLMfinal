# 01. 프로젝트 개요와 실제 구현 범위

> - 근거 원칙: 코드, 설정, 로그, 원자료를 우선한다.
> - 표기 구분: **[실측]** 파일에서 직접 확인한 값 / **[해석]** 연구자 해석 / **[미검증]** 확인 못 함.
> - 경로는 `$TENNIS_WORKSPACE/tennis-commentary/` 기준 상대경로다.

## 1. 목적과 해결하려는 문제

- **목적**: 테니스 포인트 영상 클립 1개를 입력받아 한국어 중계 해설 1문장을 자동 생성한다.
- **해결하려는 문제**
  - 범용 VLM은 테니스 포인트의 핵심 사실을 형식에 맞게 내지 못한다. [실측] 미학습 Qwen3-VL-4B의 종료 국면 정확도는 0.000(형식 밖 값 출력), 타구 수 정확도는 0.062다.
  - 생성형 해설은 영상에 없는 사실을 지어낼 위험이 있다.
- **접근**: 두 단계로 분리한다.
  1. **경기 인식(VLM)**: 5개 사실 필드를 JSON으로 출력.
  2. **해설 생성(규칙)**: 입력 사실을 바꾸지 않는 문장 생성 + 사후 점검.

## 2. 실제 파이프라인 — 실행 코드와 체크포인트

| 단계 | 실제 코드·파일 | 비고 |
|---|---|---|
| 클립 | `experiments/tennisvl-qlora-20261128/data/clips/<clip_id>.mp4`(3,853개) | TennisVL `output_clips.zip`에서 필요한 것만 추출 |
| 프레임 추출 | `experiments/tennisvl-qlora-20261128/scripts/extract_frames.py` → `fullmatch-zverev-alcaraz-20261123/extract_frames_var.py`(`var_indices`, `save`) | 8/12/16장, 긴 변 640px, PNG. `data/frame_manifest.json` |
| 입력 인코딩 | `multimodal-core3-20261122/core3_fold.py`의 `encode` | 프레임 묶음을 `video` 입력으로 전달(`do_sample_frames=False`, `do_resize=False`) |
| 기반 모델 로딩 | `finetune-20261121-d9de859ba5/common.py`의 `load_base` | Qwen/Qwen3-VL-4B-Instruct rev `ebb281ec…`, NF4 |
| 학습 | `experiments/tennisvl-qlora-20261128/scripts/train.py`(직접 작성한 학습 루프, HF Trainer 미사용) | 설정: `runs/r1/config.json` |
| **최종 VLM 어댑터** | `experiments/tennisvl-qlora-20261128/runs/r1/adapters/epoch2/adapter_model.safetensors` | sha256 `26748489…`(`runs/r1/training_report.json`) |
| 추론·평가 | `experiments/tennisvl-qlora-20261128/scripts/evaluate.py` | greedy, max_new_tokens 64 |
| 저장 예측 | `experiments/tennisvl-qlora-20261128/results/eval/tvl_val__r1-epoch2.jsonl` | 검증 340 |
| **최종 해설 생성기(연구 결정)** | `experiments/tennisvl-commentary-bridge-v2-20261128/bridge_v2.py`(+ v1 `commentary-bridge-tvl-20261128/bridge.py`의 `validate`, `check_text` import) | 규칙 기반 36문형 |
| 데모(8771) | `service-demo-tvl-20261128/build_demo_tvl.py`, `demo_tvl_server.py`, `demo_tvl_data.json` | **v1 연결기**(`import bridge as BR`)와 **저장 예측**을 사용 |

[실측] 데모와 연구 결정의 차이
- 8771 데모는 해설 생성에 v2가 아니라 **v1**을 쓴다(`build_demo_tvl.py` 13–14행).
- 데모의 VLM 결과는 **저장된 예측**이고, 실시간 추론이 아니다(README: "화면의 OCR·Qwen·해설은 모두 저장 결과. 실시간은 POST /api/bridge(CPU 규칙 문장+점검)뿐").
- 데모 경로 집계: `rule_5field` 680, `hold` 44, `qlora_v2` **0**.

## 3. 구현된 것 / 구현되지 않은 것

| 구현됨 [실측] | 구현되지 않음 [실측] |
|---|---|
| TennisVL 원시 주석 → 5필드 정답 생성(`labels.py`), 경기 단위 분할(`prep_data.py`) | **영상 → 해설 실시간 엔드투엔드 서비스**(데모는 저장 예측 사용) |
| 가변 프레임 추출, QLoRA 학습 루프·메모리 감시·LoRA 검사·재로딩 검증(`train.py`) | **종료 원인**(아웃·네트·위너·더블폴트) 인식과 해설 |
| 검증 340 평가, 쌍대 통계(`evaluate.py`, 각 비교 스크립트) | 선수 이름 자동 인식. 이름은 TennisVL 메타데이터를 사용(OCR은 실험적, 22쌍) |
| 규칙 해설 생성기 v1·v2·v3·v3.1과 전수 시험 | 점수·경기 상황 해설 |
| 블라인드 평가 웹(8776, 8777), 사전 등록 분석 | 해설 LLM(해설 QLoRA)의 최종 시스템 연결 |
| 저장 결과 데모(8771) | 공식 테스트 380 평가 |

## 4. 사전학습 모델 활용 vs 직접 구현

| 사전학습·외부 자원 | 직접 구현(이 프로젝트) |
|---|---|
| Qwen3-VL-4B-Instruct 가중치(동결, 4비트 로딩) | LoRA 어댑터 학습(언어 모델 252개 모듈, 시각 인코더 동결 검증) |
| Hugging Face transformers 5.22.2 / peft 0.21.3 / bitsandbytes 0.50.2 / torch 2.14.1 | 학습 루프(그래디언트 누적, 토큰 가중 손실, 메모리 감시, 어댑터 재로딩 비트 일치 검사) |
| TennisVL 데이터(영상, 랠리 주석, 영어 해설) | 5필드 정답 규칙과 제외 규칙, 경기 단위 분할, 프레임 추출 규칙 |
| — | 해설 생성기 v1–v3.1, 사실 재해석 점검, 전수 시험 |
| — | 평가 서버, 사전 등록 분석 코드, 통계 분석 |

[해석] 코드 작성에는 AI 코딩 도구(Claude Code)가 사용됐다. "직접 구현"은 이 프로젝트에서 새로 작성·실행한 코드라는 뜻이며, 사람이 손으로 모두 작성했다는 뜻이 아니다. 발표에서 '직접 구현'의 의미를 이렇게 명확히 해야 한다. [미검증] 코드별 작성 주체의 비율.

## 5. 최종 구성 (2026-11-29 기준)

| 구성요소 | 최종 | 근거 문서 |
|---|---|---|
| 경기 인식 | Qwen3-VL-4B + QLoRA **r1 epoch2** | `tennisvl-commentary-eval-20261128/REPORT.md` §7 |
| 해설 생성 | 규칙 생성기 **v2** | `tennisvl-commentary-indep-eval-final-analysis-20261129/REPORT.md` §8 + 연구자 결정 |
| 비교 보존 | S2 epoch2(VLM), v3·v3.1(생성기), 해설 QLoRA v2(미연결) | 각 폴더 |
