# 02. Qwen3-VL-4B와 QLoRA 선정 근거

## 1. 왜 Qwen3-VL-4B인가 — 확인된 것과 아닌 것

| 질문 | 답 | 구분 | 근거 |
|---|---|---|---|
| 선정 이유를 적은 문서가 있는가 | **없다.** 첫 실험(2026-11-21)부터 이미 캐시된 Qwen3-VL-4B-Instruct만 썼다 | [실측] | `experiments/eval-20261121-9a6374022a/REPORT.txt` 11행: "이미 캐시된 모델만 사용", `inference-config.json` |
| 다른 VLM과 직접 비교했는가 | **하지 않았다.** InternVL, LLaVA, Qwen2.5-VL, Qwen3-VL-8B/2B 등 비교 실험 파일 없음 | [실측] | 프로젝트 전체 검색(TennisVL 저장소 README 외 해당 없음) |
| → 결론 | **Qwen3-VL-4B의 다른 모델 대비 성능 우위는 입증되지 않았다** | — | — |
| 같은 계열의 근거 | TennisVL 저자(TennisExpert)는 **Qwen3-VL-8B** 기반 모델을 썼다 | [실측] | `experiments/tennisvl-integration-20261127/downloads/github/README.md` 6행 |
| 하드웨어 | GPU는 **NVIDIA GeForce RTX 4070(12 GB, 12,282 MiB)** | [실측] | `runs/r1/config.json` `gpu`, `nvidia-smi` |
| 4B + 4비트의 메모리 | 학습 최대 예약 **11.59 GB**(peak reserved 11,588,861,952 B), 감시 장치 기준 10.79 GiB<br>11 GiB 초과 시 중단하는 장치를 둠 | [실측] | `runs/r1/training_report.json` `training_peak_gpu`, `watchdog_max_reserved_gib`; `train.py` `LIMIT = 11.0 * G` |
| 8B는 불가능했는가 | 4B·NF4에서도 12 GB에 거의 닿았으므로 같은 설정의 8B 학습은 어려웠을 것이다. **실제로 시험하지는 않았다** | [해석]/[미검증] | 위 메모리 수치 |

**발표용 표현**: "12 GB GPU에서 4비트 QLoRA로 학습할 수 있는 크기로 Qwen3-VL-4B를 썼다. 다른 VLM과의 성능 비교는 하지 않았다."

## 2. 영상 입력 방식 [실측]

| 항목 | 값 | 근거 |
|---|---|---|
| 클립 단위 | TennisVL 랠리 클립 1개 = 1포인트(서브 ~ 포인트 종료 무렵) | `prep_data.py`, TennisVL 메타 |
| 프레임 수 | 길이 T ≤ 5초면 8장, ≤ 10초면 12장, 그 외 16장(상한 16) | `extract_frames.py` `var_count16` |
| 샘플링 | T ≤ 5초: 균등<br>T > 5초: 앞 구간 q장, 끝 구간 q장(q = N/4, 각 구간 min(2.5초, T/4)), 가운데는 나머지를 균등 배치 → **시작과 끝 장면에 가중** | `extract_frames_var.py` `var_indices` 32–42행 |
| 해상도 | 긴 변 640px, 32의 배수로 맞춤(예: 640×352) | `extract_frames_var.py` 49–51행, 프레임 파일 확인 |
| 검증 340 프레임 수 분포 | 8장 102, 12장 144, 16장 94 | `data/frame_manifest.json` |
| 모델 입력 | 프레임 묶음을 Qwen 프로세서의 `video` 입력으로 전달(프로세서 재샘플링·리사이즈 끔) | `core3_fold.py` 63–73행 |
| 영상 토큰 | 클립당 880–1,760개(중앙값 1,320) | `results/eval/tvl_val__r1-epoch2.jsonl` `video_tokens` |

## 3. 프롬프트와 출력 형식 [실측]

`train.py` 21–27행(`PROMPT5`), 학습과 평가에 동일하게 사용:

```
테니스 포인트 영상에서 시간 순서대로 뽑은 프레임입니다. 영상만 보고 아래 다섯 항목을 JSON 한 줄로만 출력하세요.
{"server": 서브한 선수, "shot_count": 랠리 타구 수, "last_shot": 마지막 타구 종류, "end_phase": 종료 단계, "point_winner": 포인트를 딴 선수}
- 선수는 화면 기준 '위쪽' 또는 '아래쪽'
- shot_count: 서브를 포함한 타구 수(정수, 12 이상이면 12)
- last_shot: 서브, 포핸드, 백핸드 중 하나
- end_phase: 서브 종료(에이스·더블폴트·리턴 실패) 또는 랠리 종료
JSON 외의 설명은 쓰지 마세요.
```

- 출력 예(r1 epoch2 실제 출력): `{"server":"아래쪽","shot_count":4,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}`
- 생성 설정: greedy, max_new_tokens 64(`evaluate.py` 126–129행).
- JSON 파싱: 340/340 성공. 미학습 모델도 파싱은 340/340이지만 값이 형식 밖이었다.

## 4. 사전학습 모델과 파인튜닝 모델의 차이 — 동일 조건 비교 [실측]

미학습 기반 모델과 r1 epoch2를 **같은 프롬프트, 같은 프레임, 같은 검증 340**에서 평가했다(`results/eval/tvl_val__summary__base_f42_r1-epoch1_r1-epoch2.json`).

| 지표 | 미학습 | r1 epoch2 |
|---|---|---|
| 서버 | 0.544 | 0.997 |
| 득점자 | 0.521 | 0.712 |
| 종료 국면 | 0.000(형식 밖 값) | 0.965 |
| 마지막 타구 | 0.356(모두 '백핸드') | 0.579 |
| 타구 수 정확 / ±1 | 0.062 / 0.068(모두 12로 예측) | 0.638 / 0.924 |

- 이 비교에는 **형식 학습 효과**가 섞여 있다. 미학습 모델은 값의 형식 자체를 몰랐다. [해석]
- 따라서 "영상 이해 능력의 향상"과 "출력 형식 학습"을 분리할 수 없다.

## 5. 왜 QLoRA인가

| 내용 | 구분 |
|---|---|
| 12 GB GPU 1장에서 4B 모델을 학습해야 했다. 4비트 양자화된 동결 가중치에 LoRA만 학습하면 학습 시 GPU 메모리가 약 10.8–11.6 GB로 들어간다 | [실측] 메모리 수치 |
| 전체 미세조정(약 4B 파라미터, bf16 가중치만 약 8 GB + 옵티마이저 상태)은 12 GB에 들어가지 않는다 | [해석] 일반 계산. 시험하지 않음 |
| 학습 파라미터: LoRA 252개 모듈(36층 × 7 투영), 어댑터 파일 132,195,448 B | [실측] `training_report.json` |
| QLoRA와 LoRA(16비트), 전체 미세조정의 성능 비교 | **하지 않음** [미검증] |

### 실제 설정 vs 일반 설명

| 실제 확인한 설정 [실측] | 일반적인 QLoRA 설명(참고) |
|---|---|
| `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=bfloat16, llm_int8_skip_modules=['model.visual','lm_head'])` → **시각 인코더와 lm_head는 양자화 제외** | NF4 4비트 양자화된 기반 가중치는 동결하고, LoRA 어댑터만 bf16으로 학습. 이중 양자화로 메모리 추가 절감 |
| `prepare_model_for_kbit_training`, gradient checkpointing(non-reentrant) | 일반적으로 함께 쓰는 메모리 절감 기법 |
