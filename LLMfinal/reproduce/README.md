# 제출용 재현 실행기 (`reproduce/repro.py`)

## 원칙

- 연구 코드(`project/`)는 수정하지 않습니다.
- 실행기는 `project/experiments`를 새 작업 폴더(`WORK`)에 복사한 뒤 그 안에서 원래 스크립트를 실행합니다.
- 저장소에 보관된 연구 결과(`testB/results`, `valB/results`)는 작업 폴더로 복사하지 않습니다.
  - 그래서 새 평가 결과와 섞이지 않습니다.
  - test-B 1회 실행 보호장치도 빈 상태에서 시작합니다.

모든 명령은 `LLMfinal/` 폴더에서 실행합니다.

## 0. 준비물

| 항목 | 받는 곳 | 비고 |
|---|---|---|
| 코드, 라벨, 실행 기록, 예측 결과 | 이 저장소 | 공개 |
| 모든 실험의 텍스트 기록·frame manifest | Release [`v1-submission`](https://github.com/handrickkim/LLMfinal/releases/tag/v1-submission) | 로그인 없이 받음, 평문 |
| 영상 클립 23,036개, 어댑터 62개, 기타 영상, 전체 연구 기록, 발표 원본 | 같은 Release (`*.enc`) | 로그인 없이 받음, **암호화**. 비밀번호는 제출자가 따로 전달. 자세히: [docs/DATA_ACCESS.md](../docs/DATA_ACCESS.md) |
| 기반 모델 `Qwen/Qwen3-VL-4B-Instruct` | Hugging Face, revision `ebb281ec70b05090aa6165b016eac8ec08e71b17` | 가중치는 중복 저장하지 않음 |

- Release 자산은 그룹별로 2 GiB 미만 조각으로 나뉘어 있습니다.
- 그룹마다 `<group>.PARTS.sha256`(조각 해시)과 `<group>.MEMBERS.sha256`(파일별 해시)이 있습니다. 연구 기록 그룹은 `research_tree.FILES.tsv`를 씁니다.
- 암호화된 조각은 `<group>.tar.partNNN.enc`입니다. 복호화한 평문 SHA-256이 `<group>.PARTS.sha256`과 같아야 합니다.
- `repro.py fetch`가 모든 자산을 한 폴더(`DL`)에 받습니다. 받은 자산은 Git의 [`RELEASE_SHA256SUMS.txt`](RELEASE_SHA256SUMS.txt)와 비교합니다.

```bash
bash reproduce/get_all_data.sh DL DATA [PASSWORD_FILE]   # fetch → restore → verify-data 를 한 번에
```

## 1. 환경 설치

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126   # CPU만 쓸 때: .../whl/cpu
pip install -r requirements.txt
export TENNIS_WORKSPACE=/path/to/workspace   # 기반 모델 캐시: $TENNIS_WORKSPACE/.cache/tennis-vlm/huggingface/hub
python -c "import os; from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-VL-4B-Instruct', revision='ebb281ec70b05090aa6165b016eac8ec08e71b17', cache_dir=os.environ['TENNIS_WORKSPACE']+'/.cache/tennis-vlm/huggingface/hub')"
```

설치 기록:
- 연구 환경 전체 목록: [environment_research_gpu.txt](environment_research_gpu.txt)
- CPU 검증 환경 목록: [environment_cpu_verified.txt](environment_cpu_verified.txt)

## 2. 데이터·모델 확보와 무결성 검사 (CPU)

```bash
python reproduce/repro.py fetch   --release DL                  # Release 자산 전부(로그인 불필요) + 자산별 SHA-256
python reproduce/repro.py restore --release DL --data DATA      # 복호화(비밀번호 질문) → 평문 조각 SHA-256 → 해제 → 파일별 SHA-256, 발표 원본 복호화
python reproduce/repro.py verify-data --data DATA --release DL  # 클립 해시, 라벨 허용값, 분할 간 중복 0, 연구 JSONL 해시
```

## 3. 작업 폴더 구성과 프레임 전처리 (CPU)

```bash
python reproduce/repro.py setup  --data DATA --work WORK --adapters released   # 학습부터: --adapters r1-only(비교 기준 r1만) 또는 none
python reproduce/repro.py frames --work WORK --compare DATA --workers 8          # 연구 규칙(variable16, 긴 변 640)으로 추출
```

`setup`이 보완하는 연구 코드의 빈 부분:
- `B/logs` 폴더를 만듭니다.
- `protocol/test_B_ids.jsonl`과 `protocol/sealed/test_B_labels.jsonl`(읽기 전용)을 놓습니다.
- 클립 폴더를 연결합니다.
- 공개 어댑터 경로를 연결합니다.

`frames`는 프레임과 frame manifest를 만듭니다. `--compare`를 주면 연구 당시 manifest와 비교합니다.
- 비교 항목: 프레임 번호, PNG SHA-256, 영상 SHA-256

## 4. 두 가지 경로

| 경로 | 명령 | 장비 |
|---|---|---|
| A. 저장된 최종 어댑터로 바로 추론 | `setup --adapters released` → `frames` → `infer-test` / `infer-valB` | GPU 12 GB |
| B. 처음부터 다시 학습 | `setup --adapters r1-only` → `frames` → `train` → `infer-test` (r1 없이 B만: `setup --adapters none`, `infer-test --systems B_s42/epoch2`) | GPU 12 GB, 약 6.6시간 |

```bash
python reproduce/repro.py train      --work WORK      # run_scale.py --exp B train --tag B_s42 --epochs 2 --seed 42 --save-steps 1558
python reproduce/repro.py infer-valB --work WORK      # val-B 680
python reproduce/repro.py infer-test --work WORK      # test-B 380, 연구 보호장치(run_testB_final.py --run) 그대로
# 각 명령에 --dry-run 을 붙이면 실행할 명령과 사전 점검만 출력합니다
```

## 5. 평가와 한국어 해설 (CPU)

```bash
P=WORK/experiments/addl-research-20261201/testB/results/eval
python reproduce/repro.py evaluate --pred $P/tvl_test__B_s42-epoch2.jsonl --pred $P/tvl_test__r1-epoch2.jsonl
python reproduce/repro.py commentary --pred $P/tvl_test__B_s42-epoch2.jsonl --n 5
# 저장된 연구 예측으로 같은 계산:  --pred project/experiments/addl-research-20261201/testB/results/eval/tvl_test__B_s42-epoch2.jsonl
```

## 6. 웹 서비스

```bash
python reproduce/repro.py serve-config --work WORK --out WORK/web.json          # 실제 모델 (GPU)
python reproduce/repro.py serve-config --work WORK --out WORK/web_mock.json --mock   # 화면·흐름만 (CPU, 추론 아님)
python -I -B project/inference-web-20261201/infer_server.py --config WORK/web.json
```

- 브라우저 TTS는 서비스 화면에 포함되어 있습니다(`project/inference-web-20261201/static/`).
- 접속 주소: `http://127.0.0.1:8783/`
