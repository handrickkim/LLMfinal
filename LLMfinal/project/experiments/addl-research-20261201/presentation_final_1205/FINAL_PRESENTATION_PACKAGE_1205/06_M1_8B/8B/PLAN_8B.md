# Qwen3-VL-8B 검증 — 별도 실험 사전 준비 (12-02, 실행 없음)

기존 A/B/C/D·복수 seed 일정과 분리된 실험이다. 이 문서는 준비 기록일 뿐이며 GPU 작업·다운로드는 하지 않았다.

## 현재 상태(읽기만 확인)
- 로컬 캐시: `Qwen/Qwen3-VL-4B-Instruct` 만 있음(`$TENNIS_WORKSPACE/.cache/tennis-vlm/huggingface/hub`). **8B 가중치 없음** → 실행하려면 다운로드 승인 필요(약 17 GB 추정, 디스크 여유 1.5 TB).
- GPU: RTX 4070 12 GB 1장. 현재 4B QLoRA 학습이 최대 10.8 GiB 사용(감시 한도 11 GiB). 학습과 동시 실행 불가.
- 4B 설정: nf4 + double quant, bf16 연산, 비전 인코더·lm_head 는 양자화 제외, LoRA r16, variable16 프레임(최대 16장, 최대변 640), PROMPT5, greedy 64토큰.

## 메모리 추정(실측 아님)
| 용도 | 추정 | 판단 |
|---|---|---|
| 8B 추론(4B와 같은 양자화) | 가중치 약 6–7 GB + 활성값 약 1 GB → 약 7.5–8.5 GiB | 12 GB 안에 들어갈 가능성 높음. 학습이 없는 시간에만 |
| 8B QLoRA 학습(4B와 같은 설정) | 4B 최대 10.8 GiB + 가중치 증가분 약 3 GB → 약 14 GiB | **같은 설정으로는 12 GB 초과 가능성 높음** |
- 학습하려면 프레임 수·해상도·배치·체크포인트 방식 변경이 필요할 수 있고, 그러면 A/B/D 와 조건이 달라져 공식 비교 대상이 아니라 별도 실험으로만 보고해야 한다.

## 제안 순서(각 단계 별도 승인)
1. 모델 라이선스·이용 조건 확인 후 다운로드 승인(DATA_TERMS.md 기준과 같이 기록).
2. GPU 가 빈 시간에 8B **추론 전용** 메모리·속도 측정: 학습 클립 3개(웹 통합 시험과 같은 클립), test-B·val-B 사용 안 함.
3. (선택) 메모리가 맞으면 val-B 제로샷 평가 — 4B r1 제로샷과 같은 조건 비교. 모델 선정 프로토콜에는 넣지 않음.
4. 8B QLoRA 학습은 설정 변경 필요 여부가 정해진 뒤 별도 계획으로 판단.

## 지켜야 할 조건
- 기존 학습·평가 일정과 GPU 동시 사용 금지(4B 일정 우선), test-B 봉인, 기존 체크포인트·결과 보존, 공식 프로토콜 변경 없음.

## 12-02 갱신 — 다운로드 승인·실행 준비
- 승인(12-02): Qwen/Qwen3-VL-8B-Instruct 공식 모델 다운로드. **GPU 실행(로딩·추론·단기 학습·val-B 평가)은 미승인 — 별도 승인 후.**
- 라이선스: Hugging Face 메타데이터 `apache-2.0`, gated 아님. revision `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b`, 파일 15개 17.55 GB.
- 저장: 기존 4B 와 같은 캐시(`$TENNIS_WORKSPACE/.cache/tennis-vlm/huggingface/hub`), 이미 받은 파일은 다시 받지 않음. 4B·가상환경 변경 없음.
- 무결성: `MODEL_RECORD.json`(파일별 LFS SHA-256 / git blob SHA-1, 크기 비교, all_match). 다운로드는 I/O 최저 우선순위(ionice idle)·CPU 2코어.
- 이용 조건: 비상업 학술 연구, 가중치 재배포 금지(기존 데이터 원칙과 같게 관리).

## 실행 준비된 시험 (`scripts/feasibility_8b.py`, 미실행)
| 명령 | 내용 | 출력 |
|---|---|---|
| `infer --model 8b` | 8B 4bit NF4 로딩 → 웹 통합 시험과 같은 학습 클립 3개 → 5항목 JSON·v2 해설, 로딩·추론 시간, 최대 메모리 | results/infer_8b.json |
| `infer --model 4b` | 같은 조건의 4B **제로샷**(어댑터 없음) | results/infer_4b.json |
| `train-probe` | train.py `probe()` 그대로(가장 긴 학습 클립 3개 × optimizer step 2회), 모델만 8B | results/memory_probe.json |
- 동일 조건: r1 학습 프레임(variable16·최대 16장·640px), PROMPT5, greedy 64토큰, 같은 파서·정규화, 웹과 같은 bridge_v2 입력 규칙, 같은 양자화·LoRA 설정.
- 안전: 시작 전 GPU 사용 중이면 실행 안 함, 예약 메모리 11 GiB 초과 시 즉시 중단·기록, 실패를 다른 결과로 대체하지 않음. 8B 는 무결성 기록 all_match 없이는 로딩 안 함.
- 예상 시간: 각 infer 약 3–5분, train-probe 약 5분. 4B 학습·평가 체인 사이의 빈 시간에만 실행.
- 실행 예: `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True CUDA_VISIBLE_DEVICES=0 taskset -c 16-19 nice -n 10 $TENNIS_WORKSPACE/tennis-vlm-env/bin/python -I -B scripts/feasibility_8b.py infer --model 8b`

## 비교 분석 원칙
- 4B 파인튜닝(r1·B 등)과 8B 제로샷의 차이를 **모델 규모 효과라고 쓰지 않는다**(학습 여부가 다름).
- 규모 비교는 같은 조건끼리만: ① 4B 제로샷 vs 8B 제로샷(같은 프롬프트·프레임·디코딩), ② (가능하면) 4B QLoRA vs 8B QLoRA 같은 데이터·설정.
- 제로샷 val-B 비교(승인 시): val-B 680, 기존 evaluate 지표·compare_models.py 그대로, 공식 선정 프로토콜에는 넣지 않음(별도 실험 보고). 3클립 결과는 학습 데이터라 정확도 비교에 쓰지 않음.
- 8B 학습이 11 GiB 안에 안 들어가면: train-probe 최대 메모리·초과 시점·필요 추정 메모리(≥ 측정값)와 설정을 바꿔야 할 항목(프레임 수·해상도 등)을 기록 → 같은 GPU 에서 4B 를 선택한 근거로 보고.
- 10:39 다운로드 완료(293초): 파일 16개(.gitattributes 포함) 17,545,915,883 B, **무결성 16/16 일치**(MODEL_RECORD.json all_match=true).
  - huggingface_hub 2.4 는 큰 파일을 캐시 루트의 공유 저장소 `hub/blobs/`(해시 이름)에 두고 `models--Qwen--Qwen3-VL-8B-Instruct/snapshots/<rev>/` 에서 링크한다(정상 동작). 4B 폴더(8.3 GB)는 변경 없음.

## 12-02 13:47 실행 가능성 시험 승인·예약
- 승인: D s42 학습·val-B 평가 완료 후, B s43 시작 전. 전체 ≤30분, 11 GiB 자동 중단, 4B·venv 변경 없음, test-B·val-B 미사용. 8B 전체 학습·val-B 680 평가는 미승인.
- feasibility_8b.py 수정(원본: logs/feasibility_8b.prep_v1.py.bak): infer 의 watchdog 기록 위치를 이 폴더로; train-probe 를 승인 조건으로 교체 — train.build_model 그대로(시각 인코더 동결, LoRA r16·alpha32·dropout 0.05, AdamW lr 1e-4, grad clip 1.0, 클립별 empty_cache), 배치1×누적4×5 step, step1=16프레임 클립 4개(최악 메모리), step2–5=r1 학습 클립 seed42 무작위 16개. forward/backward/optimizer 시간·loss·grad norm·최대 메모리, 시험 어댑터 results/adapter_probe_8b 저장 → 해제 → 재로딩 비트 일치. 실패 시 재시도 없이 단계·원인 기록.
- 순서 스크립트 scripts/after_D_8b_then_B_s43.sh(백그라운드): D 체인 exit 0·EVAL_D_s42_DONE 확인 → GPU 빈지 확인 → 8B 추론(timeout 600 s, nvidia-smi 1초 기록) → GPU 반환 → 추론 성공 시 별도 프로세스 단기 학습(남은 예산 내 timeout) → GPU 반환 확인 → summarize_feasibility.py(CPU) → addl-research logs/chain_B_s43_prepared.sh(B s42 와 같은 명령, seed 43; 메모리 검사는 기존 B 결과 재사용).
- 4B 비교값은 기존 기록만 사용: 웹 통합 시험(로딩 4.31 s, 추론 평균 3.94 s, 예약 4.09 GiB, nvidia-smi 4,444 MiB), B_s42 steps.jsonl(7.33 s/step, 10.81 GiB). 파라미터: 4B 4.44B(시각 0.42B), 8B 8.77B(시각 0.58B).

## 12-02 17:34 실행 가능성 시험 결과 (17:28–17:34, 6분 1초, 30분 한도 내)
- 추론: 성공. 4bit NF4 로딩 180.5 s(17.5 GB 첫 디스크 읽기 포함, 4B 4.31 s는 캐시된 상태라 직접 비교 불가), 로딩 후 예약 6.77 GiB, 최대 예약 7.36 GiB, nvidia-smi 최대 7,788 MiB, 클립 3.31–7.x s(평균 5.57 s), 5항목 JSON 3/3, v2 해설 3/3, 11 GiB 감시 미작동. 3클립은 r1 학습 데이터·제로샷 → 정확도 해석 안 함.
- 단기 QLoRA: 실패(재시도 없음). 단계 = build_model 의 peft prepare_model_for_kbit_training — 양자화하지 않는 파라미터(시각 인코더 0.58B, 임베딩·lm_head)를 fp32 로 바꾸는 중 2.32 GiB 할당 실패(이미 8.96 GiB 할당, 장치 11.60 GiB). forward 이전 단계. 최대 예약 10.4 GiB(nvidia-smi 9,664 MiB), watchdog 미작동(CUDA OOM 이 먼저).
- 결론: 현재 4B 와 같은 학습 설정(prepare_model_for_kbit_training fp32 변환 + 16프레임 활성화)으로는 RTX 4070 12 GB 에서 8B QLoRA 학습 불가. 모델 준비 단계만으로 >11.3 GiB 필요, 여기에 학습 활성화(4B 기준 약 +5–7 GiB)가 더해짐 → 16 GB 이상 GPU 필요(추정, 미측정). 4B 선택 근거로 기록. 학습 설정 변경(fp32 변환 생략 등)은 기존 설정 임의 변경이라 시도하지 않음.
- GPU 17:34:19 반환 확인 → B s43 체인 자동 시작. 요약: results/FEASIBILITY_8B_REPORT.md, feasibility_summary.json.
