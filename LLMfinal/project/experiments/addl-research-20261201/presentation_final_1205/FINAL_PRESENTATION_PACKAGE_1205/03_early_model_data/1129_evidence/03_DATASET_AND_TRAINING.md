# 03. 데이터셋과 학습

## 1. 데이터 출처와 사용 권한

| 항목 | 내용 | 구분 | 근거 |
|---|---|---|---|
| 출처 | TennisVL(TennisExpert, GitHub LZYAndy/TennisExpert)<br>그랜드슬램 4개 대회, 2019–2025, 202경기 | [실측] | `experiments/tennisvl-integration-20261127/README.md` §1, §3 |
| 원본 규모 | 공식 train 182경기 · 35,480 랠리 클립 / 공식 test 20경기 · 4,827 클립<br>ZIP 66.8 GB, 40,522 클립 | [실측] | 같은 문서 |
| 사용 권한 | 저장소에 LICENSE 파일과 데이터 사용 조건이 **없다**(Apache-2.0은 LLaMA-Factory 코드의 라이선스). 영상은 방송 중계 화면 | [실측] | 같은 문서 §2 |
| → | **데이터의 연구 목적 사용 조건은 확인되지 않음.** 이후 문서의 "학술 연구 전용"이라는 표현은 근거 문서가 없다 → `UNVERIFIED_ITEMS.md` | [미검증] | — |
| 내려받기 | 필요한 3,853 클립만 원격 ZIP에서 HTTP Range로 받음(CRC 검사) | [실측] | `tennisvl-qlora-20261128/scripts/download_clips.py` |

## 2. 정답 라벨 생성 방식 [실측] (`tennisvl-qlora-20261128/scripts/labels.py`)

TennisVL 원시 메타데이터(`rally[]`, `score_state`, `point_outcome`)에서 규칙으로 만든다. 임의 라벨은 생성하지 않는다.

| 필드 | 규칙 |
|---|---|
| server | 첫 타구 `hitter_pos_xy`의 y < 0 → '위쪽', 아니면 '아래쪽'. 서브 위치가 베이스라인 근처(\|y\| ≥ 9 m)가 아니면 제외 |
| shot_count | **`len(rally)`**: 주석된 타구 수. 서브 포함, **아웃·네트로 끝난 마지막 타구도 포함**. 12 이상은 12 |
| last_shot | 마지막 타구가 서브면 '서브', 아니면 wing(포핸드/백핸드). wing이 없으면 제외 |
| end_phase | 타구 1개, 또는 타구 2개이면서 마지막 결과가 winner가 아님 → '서브 종료'. 그 외 '랠리 종료'(**2구 리턴 위너는 '랠리 종료'**) |
| point_winner | 마지막 타구가 winner면 친 선수, error(forced/unforced)면 상대 |

**처리 기준**

| 상황 | 처리 |
|---|---|
| 첫 서브 폴트 클립 | 타구 1개이고 type이 first serve이며 winner가 아님 → `first_serve_fault_clip`으로 **제외**(train 원본 8,909개) |
| 더블폴트 | rally가 second serve 1개이고 결과가 error → 서버가 친 타구의 error이므로 득점자 = 리시버. shot_count 1, end_phase 서브 종료 |
| 첫 서브 폴트 후 두 번째 서브 포인트 | 첫 서브 폴트는 rally에 타구로 들어가지 않는 것으로 보임(두 번째 서브부터 계수) | [미검증] 원시 주석 구조로 추정, 전수 확인 안 함 |
| 아웃·네트로 끝난 마지막 타구 | shot_count에 포함. 결과는 error → 상대 득점. **아웃·네트 구분은 라벨에 없다** |
| 기타 제외 사유 | 타구자 교대 불일치, 중간 타구 결과가 in이 아님, 선수 불일치, 랠리 중 서브 등. 사유별 개수는 `data/split.json`의 `exclusion_reasons_*` |

- **라벨 신뢰도**: 공식 test의 독립 기술형 주석과 비교했다(n = 3,125, `data/split.json`).
  - server 1.000
  - shot_count 0.894(MAE 0.14)
  - last_shot 0.927
  - end_phase 0.981
  - point_winner **0.930**
- 타구 수 정의 차이 사례: 평가 B의 E060. 평가자가 "아웃된 5구째도 포함하면 5구"라고 지적했지만 라벨은 4였다.
  - 원시 주석에서 마지막 아웃 타구가 빠졌을 가능성이 있다.

## 3. 분할과 규모 [실측] (`prep_data.py`, `data/split.json`, 재계산 `tables/` 참고)

| 분할 | 포인트 | 경기 | 선수(이름 기준) | 서버 득점 | 리시버 득점 | 경기당 상한 |
|---|---|---|---|---|---|---|
| train | 3,113 | 165 | 92 | 1,997 (64.2%) | 1,116 (35.8%) | 19 |
| val | 340 | 17 | 29 | 228 (**67.1%**) | 112 (32.9%) | 20 |
| test(공식) | 400 → 제외 후 380 | 20 → 19 | 22 | 250 (62.5%, 400 기준) | 150 | 20 |

- **분할 방법**
  - 공식 train 182경기를 대회 × 성별로 층화해 검증 경기를 뽑았다(시드 42). 코드 목표는 18경기, 실제는 17경기.
  - test는 공식 test 20경기를 그대로 썼다.
  - Ruud–Alcaraz 1경기는 시간 정렬 불일치로 제외했다. **테스트 평가 전에 결정**했다(`decided_before_any_test_eval: true`).
- **중복 검사**
  - 클립 ID 3,853개는 모두 고유하다.
  - 영상 sha256 중복 0, 클립 중복 0.
  - 경기 중복: train–val 0, train–test 0, val–test 0.
  - 학습 시작 전에 `train.py`가 다시 검사한다(`runs/r1/config.json` `split_checks`).
- **선수 중복**
  - val 선수 29명 중 **27명**, test 22명 중 **22명**이 train에도 나온다.
  - val 340 중 100개는 train에 같은 선수 조합(다른 경기)이 있다.
  - → 분할은 **경기 단위**이며, 선수 단위로는 분리되지 않았다.
- **데이터 누출 판단**
  - 같은 클립·같은 경기 누출은 없다.
  - 같은 선수, 같은 대회 코트, 같은 중계 화면 양식은 공유한다. → 선수 외형이나 코트 단서를 학습했을 가능성은 배제할 수 없다. [해석]
- **검증 340의 반복 사용**
  - 검증 340은 epoch 선택, r1/S2/balanced_pw 비교, 해설 생성기 개발에 반복 사용됐다. → 검증 수치는 낙관적일 수 있다.

## 4. 인간 검수에서 발견된 라벨 충돌

| 출처 | 내용 | 근거 |
|---|---|---|
| 라벨 vs 점수 전이(검증 340) | 일치 265, **불일치 18(5.3%)**, 판정 불가 57. 불일치 중 모델 오답 7건은 모두 모델 예측이 점수 전이와 일치. AD → 듀스 모순 8건 | `tennisvl-r1-error-analysis-20261128/REPORT.md` §4, `label_quality_review.csv` |
| 학습 데이터 정제(S2 준비) | 후보 검토: 사람 확인 재라벨 9, 사람 확인 유지 13, 사람 확인 제외 2, 패턴 의심 39, 불일치 75 | `tennisvl-s2clean-20261128/results/s2_precheck.json`, `scripts/build_s2.py` |
| 평가 A(40쌍) | 평가자 영상 판단 ↔ 원본 정답 불일치 4건: P04 서버, P06 서브 폴트, P32 타구 수, P35 득점자 | `tennisvl-commentary-naturalness-analysis-20261128/REPORT.md` |
| 평가 B(108 × 3) | 3명 모두 '틀림': 득점자 E035, E065, E070, E090, E108 / 타구 수 E039. 2명 '틀림' 6항목 | `tables/eval_B_label_doubt_items.csv` |

## 5. QLoRA 학습 설정 [실측] (`runs/r1/config.json`, `mm-retrain-prep-20261124/config.json`, `train.py`)

| 항목 | 값 |
|---|---|
| 기반 모델 | `Qwen/Qwen3-VL-4B-Instruct`, revision `ebb281ec70b05090aa6165b016eac8ec08e71b17` |
| 양자화 | bitsandbytes 4비트 **NF4**, double quant, compute dtype bf16. `model.visual`, `lm_head`는 양자화 제외 |
| LoRA | r 16, alpha 32, dropout 0.05 |
| target modules | `model.language_model.layers.*.self_attn.{q,k,v,o}_proj`, `mlp.{gate,up,down}_proj` → 36층 × 7 = **252 모듈**<br>학습 후 검사: `targeted_modules 252`, `all_in_language_model True`, `only_lora_trainable True`, `visual_frozen True`, `visual_unchanged True` |
| optimizer | `torch.optim.AdamW`, lr 1e-4 |
| scheduler | **없음(상수 lr)**. 설정 파일 `"scheduler": "constant"`, 코드에 스케줄러 호출 없음 |
| batch | 마이크로 배치 1(클립 1개씩 forward/backward) × gradient accumulation 4 → **유효 배치 4**. 손실은 감독 토큰 수로 가중 |
| grad clip | max norm 1.0 |
| epoch | 2. 각 epoch 끝에 어댑터 저장. epoch 선택은 검증 340으로 함 |
| 정밀도 | bf16 autocast, gradient checkpointing(non-reentrant) |
| 입력 | variable16 프레임(8/12/16장, 긴 변 640). 영상 토큰 880–1,760 + 프롬프트 |
| 샘플링 순서 | natural(seed 42 셔플). balanced_pw 실행만 득점자 균형 |
| 소프트웨어 | torch 2.14.1+cu126, transformers 5.22.2, peft 0.21.3, bitsandbytes 0.50.2, accelerate 1.15.0 |
| GPU | NVIDIA GeForce RTX 4070, 12,282 MiB(12,457,410,560 B) |

## 6. 학습 과정과 결과 [실측]

| 실행 | 데이터 | 옵티마이저 스텝 | 학습 시간 | 최대 메모리(peak allocated / reserved) | train loss ep1 → ep2 | 재로딩 검사 |
|---|---|---|---|---|---|---|
| r1 | 3,113 | 1,558 | 11,237 s(약 3.1시간) | 10.19 GB / 11.59 GB | 0.0768 → **0.0621** | 504/504 비트 일치 |
| S2 | 2,997 | 1,500 | 10,722 s(약 3.0시간) | 10.19 GB / 11.61 GB | 0.0757 → 0.0619 | 504/504 비트 일치 |
| balanced_pw | 2,232/epoch | — | — | — | 0.0825 → 0.0652 | — |

- 최종 체크포인트: `experiments/tennisvl-qlora-20261128/runs/r1/adapters/epoch2/adapter_model.safetensors`(132,195,448 B, sha256 `26748489…c7027`).
- S2 epoch2: `tennisvl-s2clean-20261128/runs/s2/adapters/epoch2`(sha256 `79dd2888…516b`).
- 스텝별 손실: `runs/r1/steps.jsonl`(1,558줄, 손실·grad norm·메모리).
- **검증 손실은 기록하지 않았다.** 검증은 epoch 끝 어댑터로 생성 평가만 했다.

검증 340 성능 변화(생성 평가)

| | 득점자 | Macro-F1 | 종료 국면 | 타구 수 ±1 |
|---|---|---|---|---|
| r1 epoch1 | 0.694 | 0.613 | 0.932 | 0.962 |
| r1 epoch2 | 0.712 | 0.632 | 0.965 | 0.924 |

- 추론 속도(검증 평가 로그 기준)
  - 4개 시스템 × 340 = 1,360회 생성에 2,078.9초 → 약 1.5초/클립.
  - S2 2개 × 340에 1,188.3초 → 약 1.75초/클립.
  - 추론 최대 예약 메모리는 4.55 GB.
- 위 시간은 프레임 인코딩을 포함하고, 프레임 추출은 포함하지 않는다.
