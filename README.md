# LLMfinal — TennisCast AI: 테니스 포인트 영상 → 경기 정보 인식 → 한국어 해설

LLM 기말과제 제출 저장소입니다. 제출물은 모두 [`LLMfinal/`](LLMfinal/) 폴더에 있습니다.

- 원 연구 저장소: <https://github.com/handrickkim/tennis-ai-commentary> (기준 커밋 `b2546851239bb78a9964c07d75537b06d04ed9bd`)
- 최종 구성: 2026-12-15

## 바로 찾기

| 찾는 것 | 위치 |
|---|---|
| 프로젝트 설명·결과 | 아래 §1, [LLMfinal/docs/final_model.md](LLMfinal/docs/final_model.md) |
| 전체 코드 | [LLMfinal/project/](LLMfinal/project/) (연구 서버 `tennis-commentary/`와 같은 구조) |
| 학습·평가 데이터 | 라벨: [LLMfinal/dataset/](LLMfinal/dataset/) / 모든 실험의 기록·라벨·frame manifest: [공개 Release `v1-submission`](https://github.com/handrickkim/LLMfinal/releases/tag/v1-submission) / 영상·원시 주석: 별도 제출 자료 (§3) |
| 학습된 모델 | 별도 제출 자료 (어댑터 62개, 최종 B_s42/epoch2 포함). SHA-256은 공개 Release의 `SEPARATE_PACKAGE_MANIFEST.tar` |
| 최종 발표자료 | 실제 발표본(39장) 공개용 사본: [LLMfinal/presentation/](LLMfinal/presentation/), 정오표 [ERRATA.md](LLMfinal/presentation/ERRATA.md) |
| 연구 결과·실험 기록 | [LLMfinal/results/](LLMfinal/results/), `LLMfinal/project/experiments/*/results` |
| 데이터·모델 받는 법, 실행·재현 방법 | §4, [LLMfinal/reproduce/README.md](LLMfinal/reproduce/README.md) |
| 검증 결과 | §5 |
| 발표 이후 추가 확인 사항 | [LLMfinal/docs/POST_PRESENTATION_NOTES.md](LLMfinal/docs/POST_PRESENTATION_NOTES.md) |
| 자료 전수 조사표 | [LLMfinal/SUBMISSION_INVENTORY.md](LLMfinal/SUBMISSION_INVENTORY.md) |

## 1. 무엇을 했나

- **입력과 출력:** 테니스 포인트 영상을 넣으면 **Qwen3-VL-4B + QLoRA(B_s42_e2)** 가 5항목 JSON을 출력합니다.
  - 5항목: 서버, 타구 수, 마지막 타구, 종료 국면, 득점자
- **해설 생성:** **규칙 기반 생성기 v2(P0)** 가 JSON을 한국어 해설 한 문장으로 바꿉니다. 웹 서비스는 이 문장을 브라우저 TTS로 읽습니다.
- **데이터:** TennisVL(TennisExpert, Liu et al., 2026)

  | 세트 | 클립 수 | 경기 수 | 용도 |
  |---|---|---|---|
  | 학습 | 6,442 | 165 | 학습 |
  | val-B | 680 | 17 | 모델 선정 |
  | test-B | 380 | 19 | 1회 평가 |

**연구 기록상의 결과** (이번에 다시 학습·추론하지 않았습니다. §5에서 저장된 클립별 예측으로 수치를 다시 계산했습니다)

| test-B 380 | 이전 모델 r1_e2 | 최종 B_s42_e2 |
|---|---|---|
| 득점자 Macro-F1(서버/리시버 역할 기준) | 0.627 | **0.713** (차이 95% CI [+0.037, +0.140]) |
| 득점자 정확도 | 0.674 | 0.726 (McNemar 48:28, p = 0.029) |
| 5항목 모두 정답 | 0.247 | 0.303 |
| P0 해설 4항목 사실 정확도 | 0.434 | 0.511 |

- 학습: NF4 4bit, LoRA r16 / α32, 2 epoch, 3,222 step, 6.6시간, 최대 예약 메모리 10.81 GiB(RTX 4070 12 GB)

## 2. 폴더 구조

```
LLMfinal/
├── README.md, README.ko.md        원 연구 저장소 README(영/한)
├── SUBMISSION_INVENTORY.md        제출 자료 전수 조사표(경로·개수·용량·공개 여부)
├── presentation/                  발표자료 PPTX, 정오표(ERRATA.md)
├── dataset/                       학습 6,442 / val-B 680 / test-B 380 클립 목록과 5항목 정답, 재구성 스크립트
├── reproduce/                     제출용 재현 실행기(repro.py), 환경 목록
├── project/                       연구 서버 tennis-commentary/ 의 코드와 연구 기록(텍스트)
│   ├── experiments/tennisvl-integration-20261127/  TennisVL 원시 주석 파싱·클립 수신
│   ├── experiments/tennisvl-qlora-20261128/         라벨 생성·프레임 추출·학습기·평가기
│   ├── experiments/addl-research-20261201/          B 학습·선정 프로토콜·test-B·S2 감사·M1·TC/TS·서비스 검증
│   ├── experiments/tennisvl-commentary-bridge-v2-20261128/   v2 해설 생성기(P0)
│   ├── inference-web-20261201/                      웹 서비스(브라우저 TTS 포함)
│   └── semiauto-commentary/                         자체 데이터 라벨링 웹 도구
├── configs/, requirements.txt     학습 설정과 의존성
├── results/                       집계 지표·그림
├── docs/                          연구 문서(재현성, 최종 모델, 데이터 이력, 결정 기록, 발표 이후 확인 사항)
├── prior-work/                    초기 단계(Windows) 코드
└── tests/                         CPU 검증 스크립트
```

## 3. 자료와 제출 방식

자료는 세 곳에 나눠 두었습니다.

1. **이 공개 저장소(Git):** 코드, 라벨, 핵심 기록, 발표자료 공개용 사본
2. **공개 Release [`v1-submission`](https://github.com/handrickkim/LLMfinal/releases/tag/v1-submission):** GitHub 로그인 없이 받을 수 있습니다
3. **별도 제출 자료(교수님께 따로 전달):** 학술 목적 이용만 확인되고 공개 재배포 권리가 확인되지 않은 영상·모델·원문 주석

| 자료 | 공개 저장소 | 공개 Release | 별도 제출 자료 | 비고 |
|---|---|---|---|---|
| 전체 소스 코드 | **포함** | 포함 | 포함 | |
| 클립 ID·경기 ID·5항목 정답(최종 7,502) | **포함** | — | 포함 | `dataset/` |
| 모든 실험의 텍스트 기록(데이터 목록·라벨·예측·로그·감사·frame manifest) | 핵심 1,400여 파일 | **포함**(4,339파일, 0.56 GB) | 포함 | 원문 해설 필드는 공개본에서 제거(611파일). 제거 목록은 `FILES.tsv` |
| 실제 발표본 39장 | 공개용 사본 | — | **원본** | 원본에는 방송 영상 2개가 들어 있음 |
| TennisVL 원시 주석, 원문 해설이 든 JSONL | — | — | **포함** | 재배포 조건 미확인 |
| 최종 모델 영상 클립 7,502 | — | — | **포함**(13.17 GB) | 방송 영상 |
| 그 밖의 실험 클립 15,534 | — | — | **포함**(27.27 GB) | 연구에서 실제로 쓴 클립만 |
| 자체 제작·서비스 시연·대용량 평가 영상 240 | — | — | **포함**(2.93 GB) | SHA-256 기준 중복 제거 |
| LoRA 어댑터 62개(최종 B_s42/epoch2, r1, S2, M1, TC, TS 등) | — | — | **포함**(8.20 GB) | 모델 공개 허용이 데이터 조건에 명시되지 않음 |
| 별도 제출 자료의 SHA-256 목록 | — | **포함** | 포함 | 받은 파일을 누구나 검증 가능 |
| 프레임 PNG(약 69 GB) | — | — | — | 영상에서 같은 규칙으로 재생성(§5에서 일치 확인) |
| 기반 모델 Qwen3-VL-4B | — | — | — | Hugging Face 고정 revision에서 받음 |

**공개 Release `v1-submission` 자산**

| 자산 | 내용 |
|---|---|
| `LLMfinal_public_records.tar.part000` | 연구 서버 `tennis-commentary/`의 텍스트 기록 전체(영상·이미지·모델·원문 해설 제외). 서버 경로는 `/__TENNIS_WORKSPACE__` |
| `LLMfinal_public_records.FILES.tsv` | 파일별 SHA-256, 처리 방식(copy/stripped/masked), 제거한 키 |
| `LLMfinal_public_records.KEPT_IN_SEPARATE_PACKAGE.tsv` | 공개본에서 빼고 별도 제출 자료에만 둔 텍스트 파일 목록과 이유 |
| `SEPARATE_PACKAGE_MANIFEST.tar` | 별도 제출 자료 49개 파일의 조각·구성 파일 SHA-256과 복원 안내 |
| `SHA256SUMS.txt` | Release 자산 해시 |

**별도 제출 자료:** 자산 49개, 55.5 GB, 조각은 모두 2 GiB 미만입니다.
- 연구 서버에 보존되어 있으며, 교수님께 따로 전달합니다.
- 구성은 영상 클립 23,036개, 기타 영상 240개, 어댑터 62개, 전체 연구 기록 12,110파일, 발표 원본입니다.

공개 여부를 나눈 근거:
- 교수님은 학술 목적 이용은 문제없다고 안내하셨습니다.
- 그러나 방송 영상과 원문 주석의 **공개 재배포 권리**, 파인튜닝 모델의 공개 허용 여부는 별개이며 확인되지 않았습니다.
- 그래서 이 자료들은 삭제하거나 빼지 않고 공개 저장소와 분리해 제출합니다.
- Git LFS 무료 한도(저장 10 GiB, 월 대역폭 10 GiB)로는 담을 수 없고, 유료 결제는 하지 않았습니다.

## 4. 실행과 재현

자세한 절차는 [LLMfinal/reproduce/README.md](LLMfinal/reproduce/README.md)에 있습니다. 모든 명령은 `LLMfinal/` 폴더에서 실행합니다.

```bash
# 1) 환경 (연구: Python 3.11.18, CUDA 12.6, torch 2.14.1)
python3.11 -m venv .venv && source .venv/bin/activate
pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
# 2) 데이터·모델 확보
#    공개 Release(로그인 불필요):
curl -LO https://github.com/handrickkim/LLMfinal/releases/download/v1-submission/SHA256SUMS.txt
curl -LO https://github.com/handrickkim/LLMfinal/releases/download/v1-submission/LLMfinal_public_records.tar.part000
curl -LO https://github.com/handrickkim/LLMfinal/releases/download/v1-submission/SEPARATE_PACKAGE_MANIFEST.tar
sha256sum -c SHA256SUMS.txt
cat LLMfinal_public_records.tar.part* | tar -xf -
#    영상·어댑터: 별도 제출 자료 49개 파일을 한 폴더(DL)에 둔다
# 3) 무결성 검사
python reproduce/repro.py restore     --release DL --data DATA
python reproduce/repro.py verify-data --release DL --data DATA
# 4) 작업 폴더 구성 + 프레임 전처리 (연구 결과 폴더와 분리된 WORK)
python reproduce/repro.py setup  --data DATA --work WORK --adapters released    # 처음부터 학습: --adapters none
python reproduce/repro.py frames --work WORK --compare DATA --workers 8
# 5) QLoRA 학습 (GPU, 약 6.6시간) — 처음부터 다시 하는 경로에서만
python reproduce/repro.py train --work WORK
# 6) 저장된 최종 어댑터(또는 새로 학습한 어댑터)로 추론 (GPU)
python reproduce/repro.py infer-valB --work WORK
python reproduce/repro.py infer-test --work WORK
# 7) 평가 / 8) 한국어 해설 (CPU)
python reproduce/repro.py evaluate   --pred WORK/experiments/addl-research-20261201/testB/results/eval/tvl_test__B_s42-epoch2.jsonl --pred WORK/experiments/addl-research-20261201/testB/results/eval/tvl_test__r1-epoch2.jsonl
python reproduce/repro.py commentary --pred WORK/experiments/addl-research-20261201/testB/results/eval/tvl_test__B_s42-epoch2.jsonl
# 9) 웹 서비스 (실제 모델은 GPU, --mock 은 CPU 화면·흐름 확인용)
python reproduce/repro.py serve-config --work WORK --out WORK/web.json
python -I -B project/inference-web-20261201/infer_server.py --config WORK/web.json   # http://127.0.0.1:8783/
```

GPU와 영상 없이도 바로 확인할 수 있는 것(CPU):

```bash
python tests/verify_submission.py            # 라벨 해시, test-B·val-B 지표 재계산, McNemar
python tests/verify_presentation_numbers.py  # 발표 수치 19개를 원자료와 대조
python tests/mock_web_check.py /tmp/mockweb  # 웹 서비스 흐름(MOCK, 실제 추론 아님)
bash tests/run_cpu_checks.sh                 # 해설 생성기 전수 검사 등
```

**이전 재현 절차에서 고친 점** (연구 코드는 그대로 두고 `reproduce/repro.py`가 보완합니다)

| 문제 | 해결 |
|---|---|
| `prepare_B.py` 실행 시 `B/logs` 폴더 없음 | `setup`이 생성 |
| `protocol/test_B_ids.jsonl` 누락 | 저장소에 포함하고, `setup`이 작업 폴더에 배치(SHA 확인) |
| `protocol/sealed/test_B_labels.jsonl` 누락 | 저장소에 포함하고, `setup`이 읽기 전용으로 배치 |
| 저장된 test-B 결과 때문에 1회 실행 보호장치가 재실행을 막음 | 작업 폴더에는 저장된 결과를 복사하지 않음 |
| test-B 프레임 manifest 생성, 어댑터 연결 절차 부족 | `frames`가 manifest 생성, `setup --adapters released`가 어댑터 연결 |
| `requirements.txt` 새 환경 설치 미검증 | CPU 전용 새 가상환경에서 설치·import 확인(§5) |
| `rallies_test.jsonl` 재생성 미검증 | 원시 test JSON으로 재생성해 바이트 단위 일치 확인(§5) |
| 기존 결과와 재현 결과의 출력 경로가 같음 | 모든 새 출력은 `WORK/` 아래에만 생김 |

## 5. 검증 결과 (2026-12-15, CPU만 사용)

**실제로 실행해 확인한 것**

| 검증 | 결과 |
|---|---|
| CPU 전용 새 가상환경에 `requirements.txt` 설치 | 성공. torch 2.14.1+cpu, transformers 5.22.2, peft 0.21.3, bitsandbytes 0.50.2 import 성공 ([목록](LLMfinal/reproduce/environment_cpu_verified.txt)) |
| `tests/verify_submission.py` | 전부 PASS |
| `tests/verify_presentation_numbers.py` | 19/19 PASS(재계산 13, 기록 확인 6) |
| `tests/run_cpu_checks.sh` | 5/5 통과(문법, 생성기 v1·v2·v3, 그림 재생성 동일) |
| `tests/mock_web_check.py` | 6/6 PASS. **MOCK이며 실제 VLM 추론 검증이 아님** |
| `tests/check_docs.py` | 문서 링크·README 명령 경로 문제 0 |
| TennisVL 원시 JSON → `parse_tennisvl.py` | `rallies_train.jsonl`, `rallies_test.jsonl`, `field_stats.json` 바이트 단위 일치 |
| 재생성한 rallies → `dataset/rebuild_full_jsonl.py` | 학습·val-B·test-B JSONL 3개 SHA-256 일치 |
| 연구 원래 선정 경로 재실행(`build_eval_sets.py`, `plan_B.py`) | val-B·test-B ID, 라벨, B 학습 목록 바이트 단위 일치 |
| `repro.py evaluate`, `commentary`(저장된 예측) | 0.713 / 0.7263 / 0.3026, McNemar 48:28 p = 0.0286, 해설 문장 생성 |
| 별도 제출 자료 복원 시험(서버에서 조각 결합·해제·파일별 해시) | 5개 그룹 조각 SHA-256 30/30, 파일별 SHA-256 35,572/35,572 일치. `repro.py verify-data` 18/18 PASS(분할 간 중복 0, 라벨 허용값, 연구 JSONL 해시, 클립 해시) |
| 프레임 재생성(`repro.py frames --compare`) | 학습·검증 표본 20클립: 프레임 번호·PNG SHA-256·영상 SHA-256이 연구 당시 manifest와 모두 같음. test-B 380클립 전체: 380/380 동일 |
| test-B 실행 사전 점검(`repro.py infer-test --dry-run`, 연구 보호장치 그대로, GPU 미사용) | ok: ID 해시, 프레임 380, 어댑터 B_s42/epoch2·r1/epoch2, 기존 결과 없음, 봉인 라벨 읽기 전용 |
| 보안 검사 | 공개 저장소 텍스트에 토큰·키·서버 경로·계정 ID 0건. 비공개 연구 기록은 서버 경로를 자리표시자로 바꿨고, 되돌리면 원본 해시와 일치(12,110파일) |

**실행하지 않은 것(재현 완료로 표시하지 않음)**
- QLoRA 학습, 실제 VLM 추론·평가(GPU): 작업 조건에 따라 실행하지 않았습니다. 연구 당시 실행 기록과 클립별 예측만 확인했습니다.
- 실제 모델을 올린 웹 서비스 실행(GPU)
- Windows 초기 코드(`prior-work/`), OCR·자세 추정 보조 환경

## 6. 교수님 제출 조건 확인

| 조건 | 상태 |
|---|---|
| 폴더명 `LLMfinal` | 충족 |
| 코드 포함 | 충족 |
| 데이터 포함 | 공개: 라벨·ID·모든 실험 기록 / 별도 제출: 영상 23,036, 원시 주석, 전체 JSONL, 어댑터 62. 별도 제출 자료의 전달이 필요 |
| 재현 가능한 형태 | 데이터 구성·무결성·지표·해설·웹 흐름은 CPU로 확인. 학습·추론은 실행기와 기록을 제공하며, 이번에 다시 실행하지는 않음(GPU 필요) |
| 최신 발표자료 | [presentation/README.md](LLMfinal/presentation/README.md) 참고 |

## 7. 이용 조건

- TennisVL은 "스포츠 영상 이해와 자동 해설 생성의 학술 연구 목적으로만" 사용할 수 있습니다(논문 부록 0.G). 정식 라이선스 파일은 없습니다. 검토 기록: `LLMfinal/project/experiments/addl-research-20261201/DATA_TERMS.md`
- `dataset/`의 클립 목록과 5항목 정답은 저자 결정으로 수업 제출을 위해 공개했습니다. 같은 학술 목적 범위에서만 사용해 주십시오.
- 별도 제출 자료는 과제 평가를 위한 열람·재현에만 사용하고 다시 배포하지 말아 주십시오.
- Qwen3-VL 가중치에는 모델 허브의 라이선스가 적용됩니다. 코드 라이선스는 아직 정하지 않았습니다.
