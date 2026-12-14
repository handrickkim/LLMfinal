# dataset/ — 학습·검증·테스트 데이터 (최종 B 모델)

이 폴더에는 최종 모델 **B_s42_e2**의 학습·평가에 쓴 클립 목록과 5항목 정답이 그대로 들어 있습니다.

## 1. 파일

| 파일 | 행 수 | 내용 |
|---|---|---|
| `train_B_6442.jsonl` | 6,442 | 학습 데이터 B. `in_r1_train=true`인 3,113행이 11월 모델 r1의 학습 데이터입니다 |
| `val_B_680.jsonl` | 680 | val-B. 17경기 × 40개이며 모델 선정에만 썼습니다 |
| `test_B_380.jsonl` | 380 | test-B. 19경기 × 20개이며 12-04에 1회만 평가했습니다 |
| `MANIFEST.json` | — | 아래 두 종류의 SHA-256과 행 수 |
| `build_public_labels.py` | — | 연구 서버 원본에서 공개 파일을 만든 스크립트(서버에서 1회 실행) |
| `rebuild_full_jsonl.py` | — | TennisVL 원시 주석으로 연구 원본 JSONL을 바이트 단위로 재구성하는 스크립트 |
| `selection_input_referenced_clip_ids.json` | — | val-B·test-B 선정 때 제외 판단에 쓴 '과거 실험에서 참조한 클립 ID' 목록 |

`MANIFEST.json`에 기록된 SHA-256은 두 종류입니다.
- `source_files_sha256`: 연구에 실제로 쓴 원본 JSONL
- `public_files_sha256`: 이 폴더의 공개 파일

## 2. 한 행의 형식

```json
{"clip_id": "<TennisVL 클립 이름>", "match_id": "<경기 ID>",
 "target": {"server": "위쪽|아래쪽", "shot_count": 1-12, "last_shot": "서브|포핸드|백핸드",
            "end_phase": "서브 종료|랠리 종료", "point_winner": "위쪽|아래쪽"},
 "in_r1_train": true}
```

- `in_r1_train`은 train 파일에만 있습니다.
- val/test 파일에는 대신 `video_sha256`(원본 mp4의 SHA-256)이 있습니다.
- `target`은 `project/experiments/tennisvl-qlora-20261128/scripts/labels.py`의 `target()`이 TennisVL 원시 주석에서 결정적으로 만든 값입니다.

## 3. 공개하지 않은 것과 이유

| 자료 | 이유 | 대체 방법 |
|---|---|---|
| TennisVL 영상 클립(mp4)과 추출 프레임(png) | 방송 영상입니다. TennisVL 저자도 "원본 영상을 배포하지 않는다"고 밝혔고, 권리자의 이용 조건은 확인되지 않았습니다 | 저자가 공개한 배포처에서 받습니다(§4). 받은 파일은 val/test의 `video_sha256`으로 확인합니다 |
| TennisVL 원문 필드(`commentary_en`, 선수 이름 필드, 원시 메타데이터) | TennisVL 주석의 재배포 조건이 명시되어 있지 않습니다 | TennisVL에서 받은 뒤 `rebuild_full_jsonl.py`로 재구성합니다 |
| LoRA 어댑터 B_s42_e2 (`adapter_model.safetensors`, 132,195,448 B) | 파인튜닝 모델의 배포 조건이 확인되지 않았습니다. 파일도 GitHub 한도(100 MB)를 넘습니다 | 교수님께 비공개로 따로 제출합니다(아래 해시로 동일성 확인) |

**비공개 자료의 SHA-256**

| 파일 | SHA-256 |
|---|---|
| `adapter_model.safetensors` | `1a6fd43cc800714b8d8d44c8d2fd7713edb24bb5dc5dc622b7997d6671049d00` |
| `adapter_config.json` | `0a8f7bc81c1dc46fffe8b187d56c937ac488babc0602b5b45fa7fc97cdbc8273` |

두 값은 연구 당시의 승인 해시 목록(`project/experiments/addl-research-20261201/results/pre_test/FINAL_SELECTION.approved.sha256`)과 같습니다.

**사용한 영상의 규모**

| 세트 | 클립 수 | 용량 |
|---|---|---|
| 학습 | 6,442 | 11.12 GB |
| val-B | 680 | 1.31 GB |
| test-B | 380 | 0.74 GB |

연구 서버에 모두 보존되어 있습니다.

## 4. 연구 원본 JSONL 재구성 (검증됨)

**1단계: TennisVL 원시 주석을 받습니다.** 출처는 TennisExpert 저장소(`LZYAndy/TennisExpert`)의 README에 공개된 링크입니다.

| 원본 파일 | 둘 위치 |
|---|---|
| `tennis_data_train_stats_.json` | `project/experiments/tennisvl-integration-20261127/downloads/gdrive/` |
| `tennis_vl_test.json`, `tennis_data_test_stats_.json` | `project/experiments/tennisvl-integration-20261127/downloads/github/data/` |

연구에 쓴 `tennis_data_train_stats_.json`의 SHA-256은 `dd14027989b93b8eb011cbcb32f0d4146fad5ccf97e7bd2d68d8ade94e72e078`입니다.

**2단계: 랠리 표를 만듭니다.**

```bash
python project/experiments/tennisvl-integration-20261127/scripts/parse_tennisvl.py
```

`meta/rallies_train.jsonl`과 `meta/rallies_test.jsonl`이 생깁니다.

**3단계: 연구 원본 JSONL을 재구성합니다.**

```bash
python dataset/rebuild_full_jsonl.py --rallies project/experiments/tennisvl-integration-20261127/meta --out /tmp/rebuilt
```

출력의 SHA-256이 연구 원본과 같으면 `ALL MATCH`가 나옵니다.

**4단계: 재구성한 파일을 실험 폴더에 둡니다.**

| 재구성한 파일 | 둘 위치 |
|---|---|
| `train_B_6442.jsonl` | `project/experiments/addl-research-20261201/B/data/train.jsonl` |
| `val_B_680.jsonl` | `.../valB/data/val.jsonl` |
| `test_B_380.jsonl` | `.../testB/data/test.jsonl` |

**검증 결과 (2026-12-15, 연구 서버, CPU)**
- `rebuild_full_jsonl.py`의 출력 3개가 연구 원본과 SHA-256이 같았습니다(ALL MATCH).
- TennisVL 원본 학습 JSON에서 `parse_tennisvl.py`가 만든 `rallies_train.jsonl`도 연구 당시 파일과 바이트 단위로 같았습니다.
- 연구 원래의 선정 경로(`build_eval_sets.py` → `plan_B.py`)를 서버에서 임시 폴더로 다시 실행했습니다.
  - val-B ID, test-B ID, val-B 라벨, test-B 봉인 라벨, B 학습 6,442 모두 원본과 바이트 단위로 같았습니다.
  - 다만 이 경로는 서버의 과거 실험 파일 일부(serve-context 폴더 등)를 읽습니다. 그래서 서버 밖에서는 이 폴더의 공개 목록을 기준으로 쓰는 것을 권장합니다.
- **확인하지 못한 것:** test 쪽 원본 JSON(`tennis_vl_test.json` 등)은 연구 서버에 남아 있지 않습니다. 그래서 `rallies_test.jsonl`의 재생성은 검증하지 못했습니다.

## 5. 이용 조건

- TennisVL 논문(arXiv:2603.13397) 부록의 조건은 "스포츠 영상 이해와 자동 해설 생성의 **학술 연구 목적으로만** 사용, 상업·비연구 이용 금지"입니다. 정식 라이선스 파일은 없습니다. 검토 기록은 `project/experiments/addl-research-20261201/DATA_TERMS.md`에 있습니다.
- 이 폴더의 클립 ID와 5항목 정답은 저자(연구자) 결정에 따라 수업 제출 목적으로 공개합니다(2026-12-15). 같은 학술 목적 조건으로만 사용해 주십시오.
