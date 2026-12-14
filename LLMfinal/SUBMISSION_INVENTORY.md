# 제출 자료 전수 조사 (2026-12-15)

## 범위와 기준

- **조사 대상:** 연구 서버의 `tennis-commentary/` 아래 자료입니다. 이 저장소의 `project/`가 서버의 `tennis-commentary/`에 대응합니다.
- **기준 커밋:** 원 연구 저장소 `handrickkim/tennis-ai-commentary`의 `b2546851239bb78a9964c07d75537b06d04ed9bd`입니다.
  - 그 파일 587개를 모두 이 폴더에 동기화했습니다.
  - 제출 저장소에 먼저 복사돼 있던 17개는 원본과 바이트 단위로 같아 다시 만들지 않았습니다.
- **서버에만 있던 자료 추가:**
  - 코드 52개, 연구 기록 43개를 같은 상대 경로로 추가했습니다.
  - 다운로드 목록, 고정 해시, 실행 기록, 클립별 평가 예측 파일도 추가했습니다.
- **서버 경로 처리:** 서버 절대경로는 원 저장소와 같은 규칙으로 `TENNIS_WORKSPACE` 환경 변수로 바꿨습니다([docs/reproducibility.md](docs/reproducibility.md)).
- **판정 기준:**
  - **포함** = 이 공개 저장소에 들어 있음
  - **비공개** = 권리·조건 미확인 또는 크기 제한으로 넣지 않음. 연구 서버에 보존되어 있고 대체 제출 대상임

## 항목별 현황

### 1. 전체 소스 코드 — 포함

| 서버 경로 | 저장소 경로 | 규모 | 재배포 |
|---|---|---|---|
| `tennis-commentary/experiments/*`, `inference-web-20261201`, `semiauto-commentary` 등 | `project/`, `prior-work/`, `tests/` | 저장소 전체 732파일, 30 MB | 가능(본인 작성 코드) |

저장소 전체 파일 구성:

| 종류 | 파일 수 |
|---|---|
| .py | 459 |
| .sh | 37 |
| .js / .cjs | 23 |
| .html | 16 |
| .css | 12 |
| 그 밖 문서·데이터 | 나머지 |

### 2. 최종 B 모델 학습 코드 — 포함

`project/experiments/` 아래 파일들입니다. 재배포 가능합니다.

| 경로 | 내용 |
|---|---|
| `tennisvl-qlora-20261128/scripts/train.py` | 학습기. B도 수정 없이 사용 |
| `tennisvl-qlora-20261128/scripts/evaluate.py` | 평가기 |
| `addl-research-20261201/scripts/run_scale.py` | B 학습·val-B 평가 실행기 |
| `addl-research-20261201/B/scripts/run.py` | B 실행 래퍼 |
| `addl-research-20261201/B/scripts/prepare_B.py` | B 데이터 준비 |
| `multimodal-core3-20261122/core3_fold.py` | 입력 인코딩 |
| `finetune-20261121-d9de859ba5/common.py` | 기본 모델·캐시 설정 |

실행 기록도 함께 넣었습니다.
- `addl-research-20261201/B/RUN_B.md`
- `addl-research-20261201/B/run_records/B_s42/{config.json, training_report.json}`

### 3. 데이터 전처리 및 라벨링 코드 — 포함

| 대상 | 경로 |
|---|---|
| TennisVL 파싱·원격 ZIP 수신 | `tennisvl-integration-20261127/scripts/` (4개) |
| 5항목 라벨 생성 | `labels.py`, `prep_data.py`, `download_clips.py`, `extract_frames.py` |
| val-B·test-B 선정 | `addl-research-20261201/scripts/build_eval_sets.py` |
| B 목록 생성 | `plan_B.py` |
| 수신·프레임 추출 | `fetch_pool.py`, `prepare_scale_data.py` |
| 자체 데이터 라벨링 웹 도구 | `project/semiauto-commentary/` (43개) |

모두 재배포 가능합니다.

### 4. 학습 데이터 6,442개 — 라벨 포함, 영상 비공개

| 서버 원본 | 공개 파일 | 영상 |
|---|---|---|
| `addl-research-20261201/B/data/train.jsonl` (4,600,715 B, sha `77a1e946…`) | `dataset/train_B_6442.jsonl` (클립 ID + 5항목) | 6,442클립, 11.12 GB → **비공개** |

- 라벨은 저자 결정으로 공개했습니다.
- 영상은 방송 영상이고 권리가 확인되지 않아 공개하지 않았습니다.

### 5. 검증 데이터 680개 — 라벨 포함, 영상 비공개

| 서버 원본 | 공개 파일 | 영상 |
|---|---|---|
| `addl-research-20261201/protocol/val_B.jsonl` (= `valB/data/val.jsonl`) | `dataset/val_B_680.jsonl` | 680클립, 1.31 GB → **비공개** |

### 6. 테스트 데이터 380개 — 라벨 포함, 영상 비공개

| 서버 원본 | 공개 파일 | 영상 |
|---|---|---|
| `addl-research-20261201/protocol/sealed/test_B_labels.jsonl` (sha `7bc11ca6…`) | `dataset/test_B_380.jsonl` | 380클립, 0.74 GB → **비공개** |

### 7. 최종 B_s42_e2 어댑터 — 비공개

| 서버 경로 | 파일 |
|---|---|
| `addl-research-20261201/B/runs/B_s42/adapters/epoch2/` | `adapter_model.safetensors` 132,195,448 B, `adapter_config.json` 1,194 B |

공개하지 않은 이유는 두 가지입니다.
- 파인튜닝 모델의 배포 조건이 확인되지 않았습니다.
- 파일이 GitHub 단일 파일 한도(100 MB)를 넘습니다.

해시는 [dataset/README.md](dataset/README.md)에 있습니다.

### 8. v2 P0 규칙 기반 해설 생성기 — 포함

| 경로 | 내용 |
|---|---|
| `tennisvl-commentary-bridge-v2-20261128/bridge_v2.py` | 생성기 |
| `tennisvl-commentary-bridge-v2-20261128/test_bridge_v2.py` | 시험 |
| `addl-research-20261201/scripts/pre_test/commentary_policy_eval.py` | 해설 정책 평가 |
| `addl-research-20261201/results/pre_test/COMMENTARY_POLICY_FREEZE.md` | 정책 고정 기록 |

재배포 가능합니다.

### 9. 웹 서비스 코드 — 포함

| 경로 | 내용 |
|---|---|
| `project/inference-web-20261201/` (19개) | 서비스 코드 |
| `addl-research-20261201/service_1205/scripts/` | 실행·검증 스크립트 3개 |

재배포 가능합니다.

### 10. 학습 설정 및 의존성 — 포함

| 경로 | 내용 |
|---|---|
| `requirements.txt` | 의존성 |
| `configs/` (7개) | 실행 설정 |
| `B/run_records/B_s42/config.json` | B 학습 설정 |
| `docs/reproducibility.md` | 버전 표 |

재배포 가능합니다.

### 11. 실험 결과 — 포함

| 경로 | 규모 |
|---|---|
| `results/metrics/` | 40개 |
| `results/figures/` | 18개 |
| `addl-research-20261201/valB/results/eval/` | 21개, 7.2 MB, 클립별 예측 |
| `addl-research-20261201/testB/results/eval/` | 3개, 0.5 MB |

- 재배포 가능합니다.
- 예측 파일에는 정답 5항목과 모델 출력만 들어 있습니다.

### 12. 데이터 정제 및 오류 수정 기록 — 포함

| 경로 | 내용 |
|---|---|
| `tennisvl-decomposed-20261128/` | 득점자 A/C 대조 |
| `tennisvl-decomposed-h24-20261128/` | 사람 판정 24건, 정제 후보 |
| `tennisvl-s2clean-20261128/` | S2 생성·비교 |
| `addl-research-20261201/presentation_label_cleaning_audit/` | 감사 보고서, 재라벨 9·제외 116 CSV, 검증 스크립트 |

재배포 가능합니다. CSV에는 클립 ID, 5항목 정답, 득점자 판정 결과(A/C), 결과 유형 같은 파생 정보만 들어 있고, TennisVL 원문 해설은 없습니다.

### 13. 최신 발표자료 — 포함

| 서버 경로 | 저장소 경로 | 크기 |
|---|---|---|
| `presentation_review/테니스_AI해설_최종발표_최종본.pptx` | `presentation/` | 1,434,681 B, sha `2c0fe9cc…` |
| (2026-12-15 추가) 공개용 사본 39장을 LibreOffice 26.8.3으로 변환한 PDF | `presentation/TennisCast_AI_presentation_public_39slides.pdf` | 2,717,702 B, sha `fa9e20eb…` |
| (2026-12-15 추가) 같은 PDF의 슬라이드별 JPEG(1281×720) | `presentation/slides/slide-01.jpg` … `slide-39.jpg` | 39개, 약 3.1 MB |

- 방송 화면이 들어간 영역은 모두 단색으로 가려져 있습니다. 이미지 13장을 직접 확인했습니다.
- 표지에 이름과 학번이 있으며, 저자 승인에 따라 원본 그대로 공개했습니다.

## 최종 제출 구성 (2026-12-15 갱신)

위 항목 4–7, 13의 "비공개"는 아래처럼 바뀌었습니다.
- 영상, 어댑터, 원문 주석, 발표 원본은 조각마다 **암호화해 같은 Release `v1-submission`에** 올렸습니다. 비밀번호는 교수님께 따로 전달합니다.
- 공개 가능한 기록은 평문으로 올렸습니다.
- 받는 방법은 [docs/DATA_ACCESS.md](docs/DATA_ACCESS.md)에 있습니다.

### 암호화 자료 (Release `*.enc`, 평문 공개 재배포 불가)

| 그룹 | 파일 수 | 크기 | 조각 |
|---|---|---|---|
| `clips_final`: B 학습 6,442 + val-B 680 + test-B 380 클립 | 7,502 | 13,172,039,712 B | 7 |
| `clips_extra`: 그 밖의 실험에서 쓴 TennisVL 클립 | 15,534 | 27,267,967,014 B | 14 |
| `adapters`: 서버에 보존된 LoRA 어댑터 62개 폴더 | 186 | 8,196,514,445 B | 5 |
| `media_other`: 자체 제작·ZA·AF·서비스 시연·대용량 평가 영상(해시 기준 중복 제거, 원래 경로 337곳) | 240 | 2,926,712,289 B | 2 |
| `research_tree`: 영상·프레임·어댑터를 뺀 연구 서버 기록 전체(서버 IP·개인 경로 2건 가림) | 12,110 | 약 3.9 GB | 2 |
| `presentation_original`: 실제 발표본 39장 | 1 | 5,706,978 B | — |

- 모든 조각은 2 GiB 미만입니다(최대 1.86 GiB).
- 조각별·파일별 SHA-256을 기록했습니다.
- 조각·파일 해시 목록은 Release에 평문으로 있고, 암호문 해시는 Git의 `reproduce/RELEASE_SHA256SUMS.txt`에 있습니다.
- 빠진 것:
  - 프레임 PNG(약 69 GB): 영상에서 재생성
  - 기반 모델 가중치: Hugging Face 고정 revision
  - 제3자 도구 바이너리(ffmpeg, pose 모델)
  - `.git` 폴더

### 공개 Release `v1-submission`

| 자산 | 내용 |
|---|---|
| `LLMfinal_public_records.tar.part000` | 텍스트 연구 기록 4,339파일(0.56 GB). 원문 해설 필드를 뺀 JSON/JSONL 611개 포함 |
| `LLMfinal_public_records.FILES.tsv` | 파일별 SHA-256과 처리 방식 |
| `LLMfinal_public_records.KEPT_IN_SEPARATE_PACKAGE.tsv` | 공개본에서 뺀 텍스트 파일과 이유. 원시 주석, Codex 대화 이력, 원문 해설 언급 문서 |
| `<group>.tar.partNNN.enc`, `presentation_original.pptx.enc` | 위 암호화 자료(AES-256-CBC, PBKDF2-SHA256 600,000회) |
| `<group>.PARTS.sha256`, `<group>.MEMBERS.sha256`, `<group>.SUMMARY.json`, `research_tree.FILES.tsv`, `media_other_LOCATIONS.tsv`, `RELEASE_MANIFEST.json`, `presentation_original.sha256` | 평문 조각·파일 해시와 구성 |
| `SHA256SUMS.txt` | 자산 해시 |
