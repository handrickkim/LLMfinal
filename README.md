# LLMfinal — TennisCast AI: 테니스 포인트 영상 → 경기 정보 인식 → 한국어 해설

LLM 기말과제 제출 저장소입니다. 제출물은 모두 [`LLMfinal/`](LLMfinal/) 폴더에 있습니다.

- 원 연구 저장소: <https://github.com/handrickkim/tennis-ai-commentary> (기준 커밋 `b2546851239bb78a9964c07d75537b06d04ed9bd`)
- 구성일: 2026-12-15

## 1. 무엇을 했나

- **입력과 출력:** 테니스 포인트 영상을 넣으면 **Qwen3-VL-4B + QLoRA(B_s42_e2)** 가 5항목 JSON을 출력합니다.
  - 5항목: 서버, 타구 수, 마지막 타구, 종료 국면, 득점자
- **해설 생성:** **규칙 기반 생성기 v2(P0)** 가 JSON을 한국어 해설 한 문장으로 바꿉니다.
- **데이터:** TennisVL(TennisExpert, Liu et al., 2026)

  | 세트 | 클립 수 | 구성 | 용도 |
  |---|---|---|---|
  | 학습 | 6,442 | 165경기 | 학습 |
  | val-B | 680 | 17경기 | 모델 선정 |
  | test-B | 380 | 19경기 | 1회 평가 |

**연구 기록상의 결과** (이번에 다시 학습·추론하지 않음. §5에서 공개 예측 파일로 수치만 재계산)

| test-B 380 | 이전 모델 r1_e2 | 최종 B_s42_e2 |
|---|---|---|
| 득점자 Macro-F1(서버/리시버 역할 기준) | 0.627 | **0.713** (차이 95% CI [+0.037, +0.140]) |
| 득점자 정확도 | 0.674 | 0.726 (McNemar 48:28, p = 0.029) |
| 5항목 모두 정답 | 0.247 | 0.303 |

자세한 내용:
- 연구 전체: [`LLMfinal/README.ko.md`](LLMfinal/README.ko.md) (영문 [`README.md`](LLMfinal/README.md))
- 최종 모델: [`LLMfinal/docs/final_model.md`](LLMfinal/docs/final_model.md)

## 2. 폴더 구조

```
LLMfinal/
├── README.md, README.ko.md        원 연구 저장소 README(영/한)
├── SUBMISSION_INVENTORY.md        제출 자료 13항목 전수 조사표(경로·개수·용량·재배포 여부)
├── presentation/                  최종 발표자료 PPTX
├── dataset/                       학습 6,442 / val-B 680 / test-B 380 클립 목록과 5항목 정답, 재구성 스크립트
├── project/                       연구 서버 tennis-commentary/ 에 대응하는 전체 코드와 연구 기록
│   ├── experiments/tennisvl-qlora-20261128/     라벨 생성·학습기·평가기
│   ├── experiments/addl-research-20261201/      B 학습·선정 프로토콜·test-B·M1·정제 감사·클립별 평가 예측
│   ├── experiments/tennisvl-commentary-bridge-v2-20261128/   v2 해설 생성기
│   ├── experiments/tennisvl-s2clean-…, tennisvl-decomposed-…  데이터 정제·라벨 오류 수정
│   ├── inference-web-20261201/                  웹 서비스
│   └── semiauto-commentary/                     자체 데이터 라벨링 웹 도구
├── configs/, requirements.txt     학습 설정과 의존성
├── results/                       집계 지표(metrics 40) · 그림(figures 18)
├── docs/                          연구 문서(재현성, 최종 모델, 데이터 이력, 결정 기록 등)
├── prior-work/                    초기 단계(Windows) 코드
└── tests/                         CPU 검증 스크립트
```

- 규모: 732파일, 약 30 MB. 가장 큰 파일은 4.7 MB입니다(GitHub 100 MB 한도 이내).
- 파일별 상세: [`SUBMISSION_INVENTORY.md`](LLMfinal/SUBMISSION_INVENTORY.md)

## 3. 무엇이 들어 있고 무엇이 빠졌나

| 자료 | 이 저장소 | 비고 |
|---|---|---|
| 전체 소스 코드(학습·전처리·라벨링·생성기·웹 서비스) | **포함** | |
| 학습·검증·테스트 클립 목록과 5항목 정답 | **포함** | `dataset/` |
| 실험 결과(집계·클립별 예측), 정제·오류 수정 기록, 연구 문서 | **포함** | |
| 최종 발표자료 | **포함** | 방송 화면 영역은 가려져 있음 |
| TennisVL 영상 클립·프레임 (사용분 7,502클립, 13.2 GB) | **비공개** | 방송 영상, 권리 미확인. TennisVL 저자도 원본 영상을 배포하지 않는다고 밝힘 |
| TennisVL 원문 필드(`commentary_en`, 원시 메타) | **비공개** | 재배포 조건 미확인. 원시 주석을 받으면 `dataset/rebuild_full_jsonl.py`로 정확히 재구성됨 |
| LoRA 어댑터 B_s42_e2 (132 MB) | **비공개** | 배포 조건 미확인, GitHub 100 MB 한도 초과. 해시는 `dataset/README.md`에 있음 |

**비공개 자료의 대체 제출**
- 연구 서버에 비공개 제출 패키지가 준비되어 있습니다.
  - 어댑터
  - 연구 원본 JSONL
  - `SHA256SUMS`
- 영상(13.2 GB)도 서버에 모두 보존되어 있습니다.
- 교수님 지침에 따라 공개 저장소가 아닌 방법으로 제출합니다. 예: 학교 LMS, 접근 제한 드라이브, 직접 전달.
- **다운로드 스크립트만으로는 데이터 제출 조건을 채웠다고 보지 않습니다.** 영상과 어댑터는 이 저장소에 없습니다.

## 4. 재현 절차

모든 명령은 `LLMfinal/` 폴더에서 실행합니다. 각 단계에는 이번 제출에서 실제로 검증했는지를 함께 적었습니다.

### 4.1 환경 설치

연구 환경:
- GPU: RTX 4070 12 GB
- Python 3.11.18, CUDA 12.6
- torch 2.14.1, transformers 5.22.2, peft 0.21.3, bitsandbytes 0.50.2

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
export TENNIS_WORKSPACE=/path/to/workspace      # 모델 캐시: $TENNIS_WORKSPACE/.cache/tennis-vlm/huggingface/hub
# 코드는 오프라인(HF_HUB_OFFLINE=1)·고정 revision으로만 모델을 읽으므로 먼저 받아 둔다
python -c "import os; from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-VL-4B-Instruct', revision='ebb281ec70b05090aa6165b016eac8ec08e71b17', cache_dir=os.environ['TENNIS_WORKSPACE']+'/.cache/tennis-vlm/huggingface/hub')"
```

검증 상태: 새 환경 설치는 **미검증**입니다. 버전은 연구 환경 기록(`docs/reproducibility.md`)입니다.

### 4.2 데이터 확보

TennisVL은 저자 배포처에서 받습니다(GitHub `LZYAndy/TennisExpert` README의 링크). 받은 파일의 위치는 다음과 같습니다.

| 원본 파일 | 둘 위치 |
|---|---|
| `tennis_data_train_stats_.json` | `project/experiments/tennisvl-integration-20261127/downloads/gdrive/` |
| `tennis_vl_test.json`, `tennis_data_test_stats_.json` | `.../downloads/github/data/` |

```bash
I=project/experiments/tennisvl-integration-20261127/scripts
python $I/parse_tennisvl.py                      # → meta/rallies_{train,test}.jsonl
python $I/remote_zip.py list                     # → meta/clips_zip_index.json (영상 ZIP 목록, Range 요청)
python dataset/rebuild_full_jsonl.py --rallies project/experiments/tennisvl-integration-20261127/meta --out /tmp/rebuilt
#   → train_B_6442 / val_B_680 / test_B_380 을 연구 원본과 SHA-256 비교, ALL MATCH 출력
A=project/experiments/addl-research-20261201
mkdir -p $A/B/data $A/valB/data $A/testB/data
cp /tmp/rebuilt/train_B_6442.jsonl $A/B/data/train.jsonl
cp /tmp/rebuilt/val_B_680.jsonl    $A/valB/data/val.jsonl
cp /tmp/rebuilt/test_B_380.jsonl   $A/testB/data/test.jsonl
```

검증 상태:
- 연구 서버에서 원본 JSON으로 실행했을 때 `rallies_train.jsonl`, B 학습 6,442, val-B 680, test-B 380이 모두 원본과 바이트 단위로 같았습니다.
- test 쪽 원본 JSON은 서버에 남아 있지 않아 `rallies_test.jsonl` 재생성은 **미검증**입니다.

### 4.3 데이터 전처리(영상 수신과 프레임 추출)

연구에서 실행한 순서입니다. 영상은 HTTP Range로 필요한 항목만 받고, ZIP의 CRC32로 확인합니다.

```bash
Q=project/experiments/tennisvl-qlora-20261128/scripts
python $Q/prep_data.py           # r1 분할(train 3,113 / val 340 / test 400)과 split.json
python $Q/download_clips.py      # r1 클립 3,853개
python $Q/extract_frames.py      # variable16: 길이에 따라 8/12/16장, 긴 변 640px
python $A/B/scripts/prepare_B.py --approved              # B 추가 3,329클립 + 프레임 + B/data/frame_manifest.json
python $A/scripts/fetch_pool.py --approved --sets valB,testB   # val-B·test-B 클립과 프레임
```

검증 상태:
- **이번에 재실행하지 않았습니다**(영상 재다운로드 없음).
- 연구 당시 실행 기록과 해시가 남아 있습니다(`B/FREEZE_B_prep.sha256`, `FREEZE_scale_data.sha256`).
- val-B와 test-B 영상은 `dataset/*_B_*.jsonl`의 `video_sha256`으로 확인할 수 있습니다.

### 4.4 QLoRA 학습 (GPU)

```bash
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=0
python -I -B $A/scripts/run_scale.py --exp B probe                     # 메모리 사전 점검
python -I -B $A/scripts/run_scale.py --exp B train --tag B_s42 --epochs 2 --seed 42 --save-steps 1558
```

설정:
- NF4 4bit, LoRA r16 / α32 / dropout 0.05, vision encoder 고정
- lr 1e-4, 누적 4, 3,222 step
- 연구 실측: 23,629초(6.6시간), 최대 reserved 10.81 GiB
- 실행 기록: `$A/B/run_records/B_s42/`

검증 상태: **미재실행**(GPU 사용 금지 조건). 연구 당시 실행 기록만 확인했습니다.

### 4.5 모델 평가

```bash
# val-B (모델 선정)
mkdir -p $A/valB/runs && ln -s ../../B/runs/B_s42 $A/valB/runs/B_s42
python -I -B $A/scripts/run_scale.py --exp valB eval --systems B_s42/epoch2 --expect 680
# test-B: 연구에서는 run_testB_final.py --run(1회 실행 보호장치 포함)으로 evaluate.py 를 ROOT=testB 로 호출했다
python -I -B $A/scripts/pre_test/run_testB_final.py --dry-run --systems B_s42/epoch2,r1/epoch2
```

- `run_testB_final.py`는 연구 서버의 봉인 해시를 확인한 뒤 1회만 실행하도록 만들어져 있습니다.
- 다른 환경에서 다시 평가하려면, 같은 코드가 내부에서 하는 일을 직접 실행합니다.
  - `evaluate.py`의 `ROOT`를 `$A/testB`로 바꿉니다.
  - `--data tvl_test --systems B_s42/epoch2 --final`로 실행합니다.

검증 상태:
- 추론은 **미재실행**입니다.
- 공개된 클립별 예측 파일로 지표를 다시 계산하면 기록과 일치합니다(§5의 `verify_submission.py`).

### 4.6 한국어 해설 생성 (CPU)

```python
import sys; sys.path.insert(0, "project/experiments/tennisvl-commentary-bridge-v2-20261128")
import bridge_v2
r = bridge_v2.bridge_v2({"server": "아래쪽", "point_winner": "위쪽", "rally_count": 7, "serve_or_rally": "랠리 종료",
                         "players": {"위쪽": "Player A 선수", "아래쪽": "Player B 선수"}}, seed_key="demo")
print(r["text"])   # Player B 선수의 서브로 시작된 7구 랠리, 마지막에 Player A 선수가 포인트를 가져갑니다.
```

검증 상태: **실행 검증 완료**(2026-12-15). 출력은 위 주석과 같습니다.

### 4.7 웹 서비스

`project/inference-web-20261201/config_final_test.json`을 복사해 설정 파일을 만듭니다.
- `"adapter"`: 어댑터 폴더의 **절대경로**
- `"jobs_dir"`: 쓰기 가능한 폴더

설정 파일의 `$TENNIS_WORKSPACE` 문자열은 자동으로 펼쳐지지 않으므로 직접 바꿔야 합니다.

```bash
python -I -B project/inference-web-20261201/infer_server.py --config my_config.json   # → http://127.0.0.1:8783/
# GPU·어댑터 없이 화면만 확인: 설정에서 "backend": "mock"
```

- 연구 서버에서는 `$A/service_1205/scripts/start_8783.sh`로 실행했습니다.
  - 고정 파일 17개의 해시를 확인합니다.
  - 포트와 GPU가 비어 있는지 확인합니다.
- 서버 디렉터리 배치를 가정한 스크립트입니다.

검증 상태: 이번 제출에서는 **미실행**입니다(서비스 실행 금지 조건). 12-09 녹화 세션의 실행 기록이 `$A/service_1205/logs/recording_session_1209.md`에 있습니다.

### 4.8 서버 절대경로 의존 부분

| 위치 | 필요한 조치 |
|---|---|
| `finetune-20261121-d9de859ba5/common.py`의 모델 캐시 | `TENNIS_WORKSPACE` 설정 |
| 웹 서비스 설정 JSON의 `adapter`, `jobs_dir` | 직접 절대경로 입력 |
| 11월 초기 실험 스크립트와 `addl-research-20261201/logs/*.sh` 실행 체인 | `$TENNIS_WORKSPACE/tennis-commentary/` = 이 저장소의 `project/`라는 서버 배치를 가정(`docs/reproducibility.md` §Paths) |
| `frame_manifest.json` | 프레임 추출 시 그 기기의 절대경로로 새로 만들어지므로 조치 불필요 |

메인 파이프라인(라벨, 학습, 평가, 생성기, 웹 서비스)은 `Path(__file__)` 기준 상대경로로 동작합니다.

## 5. 검증 결과 (2026-12-15, 연구 서버, CPU만 사용)

**실제로 실행해 확인한 것**

| 검증 | 결과 |
|---|---|
| `bash tests/run_cpu_checks.sh` | 5/5 통과: Python 문법 오류 0, 생성기 v1 11/11, v2 9,216입력 ALL PASS(문형 36), v3 ALL PASS, 그림 18개 재생성 결과가 저장소 파일과 동일 |
| `python tests/verify_submission.py` | 13/13 PASS: 공개 라벨 해시·행 수, test-B 지표 재계산(0.713 / 0.726 / 0.303, r1 0.627 / 0.674 / 0.247, McNemar 48:28 p = 0.029), val-B MF1(0.704 / 0.625), 459개 .py 문법, 서버 경로 잔존 0 |
| `dataset/rebuild_full_jsonl.py`(TennisVL 원시 주석 → 연구 원본) | 3개 파일 SHA-256 일치 |
| 연구 원래 선정 경로 재실행(`build_eval_sets.py`, `plan_B.py`, 임시 폴더 출력) | val-B·test-B ID, 라벨, B 학습 6,442가 모두 바이트 단위로 일치 |
| `parse_tennisvl.py`(train 원본 JSON) | `rallies_train.jsonl` 바이트 단위로 일치 |
| 해설 생성기 예시(§4.6) | 기록된 출력과 동일 |
| 보안 검사(토큰·키·이메일·서버 경로·계정 ID) | 텍스트 파일 0건. 발표자료에는 저자 승인에 따라 이름·학번이 있음 |

**실행하지 않은 것(재현 완료로 표시하지 않음)**
- QLoRA 학습, GPU 추론·평가, 웹 서비스 실행. 작업 제한 조건 때문입니다.
- 영상 재다운로드와 프레임 재추출
- 새 환경에서의 설치
- `rallies_test.jsonl` 재생성. test 원본 JSON이 서버에 없습니다.
- Windows 초기 코드(`prior-work/`)
- OCR·자세 추정 보조 환경

## 6. 교수님 제출 조건 확인

| 조건 | 상태 |
|---|---|
| 폴더명 `LLMfinal` | 충족 |
| 코드 포함 | 충족: 원 연구 저장소 587파일 + 서버 전용 코드·기록 추가 |
| 데이터 포함 | **부분 충족**: 클립 목록·5항목 정답·평가 예측은 포함. 영상·어댑터는 권리·조건 미확인으로 비공개(대체 제출 필요) |
| 재현 가능한 형태 | **부분 충족**: 데이터 구성, 지표, 해설 생성기는 CPU로 재현을 확인함. 학습·추론은 절차와 기록을 제공하지만 이번에 다시 실행하지 않았고, 영상·기본 모델·GPU가 필요함 |
| 업데이트된 최종 발표자료 | 포함: 연구 서버의 최신본 `테니스_AI해설_최종발표_최종본.pptx`(12-09) |

## 7. 이용 조건

- TennisVL은 "스포츠 영상 이해와 자동 해설 생성의 학술 연구 목적으로만" 사용할 수 있습니다(논문 부록). 정식 라이선스 파일은 없습니다. 검토 기록은 `project/experiments/addl-research-20261201/DATA_TERMS.md`에 있습니다.
- `dataset/`의 클립 목록과 5항목 정답은 저자 결정으로 수업 제출을 위해 공개했습니다. 같은 학술 목적 범위에서만 사용해 주십시오.
- Qwen3-VL 가중치에는 모델 허브의 라이선스가 적용됩니다.
- 코드 라이선스는 아직 정하지 않았습니다(원 연구 저장소와 동일).
