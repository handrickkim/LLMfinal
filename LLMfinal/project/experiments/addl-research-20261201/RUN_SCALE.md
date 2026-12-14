# 규모 실험 실행 명령과 순차 GPU 계획 (준비만, 승인 전 실행 금지)

```bash
cd $TENNIS_WORKSPACE/tennis-commentary/experiments/addl-research-20261201
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
PY="taskset -c 16-19 nice -n 10 $TENNIS_WORKSPACE/tennis-vlm-env/bin/python -I -B"
# 공통: 시작 전 nvidia-smi --query-compute-apps=pid --format=csv,noheader 가 비어 있어야 한다(train.py 의 gpu_free_or_exit 도 검사)

# [승인 1] 다운로드·프레임(CPU·네트워크)
taskset -c 0-11 nice -n 10 $TENNIS_WORKSPACE/tennis-vlm-env/bin/python -I -B scripts/fetch_pool.py --approved --sets valB,testB,S6k

# 1) A 체크포인트 val-B 평가(680, 4개 ≈ 3.0 h)
ln -s ../../../tennisvl-qlora-20261128/runs/r1 valB/runs/r1; ln -s ../../aprime/runs/aprime_s43 valB/runs/aprime_s43
$PY scripts/run_scale.py --exp valB eval --systems r1/epoch1,r1/epoch2,aprime_s43/epoch1,aprime_s43/epoch2 --expect 680

# 2) B seed 42 (≈ 6.5 h) + 평가(epoch1·epoch2·step1558 ≈ 2.2 h)
$PY scripts/run_scale.py --exp B probe
$PY scripts/run_scale.py --exp B train --tag B_s42 --epochs 2 --seed 42 --save-steps 1558
ln -s ../../B/runs/B_s42 valB/runs/B_s42
$PY scripts/run_scale.py --exp valB eval --systems B_s42/epoch1,B_s42/epoch2,B_s42/step1558 --expect 680

# [승인 2] D·C 다운로드(학습 중 CPU 코어를 나눠 병행 가능: taskset 0-11)
taskset -c 0-11 nice -n 10 $TENNIS_WORKSPACE/tennis-vlm-env/bin/python -I -B scripts/fetch_pool.py --approved --sets S9k,S21k

# 3) D seed 42, 1 epoch (≈ 10.7 h) + 평가(epoch1 + step 1611·3222 우선, 1558·4770 선택 ≈ 2.2–3.7 h)
$PY scripts/run_scale.py --exp D probe
$PY scripts/run_scale.py --exp D train --tag D_s42 --epochs 1 --seed 42 --save-steps 1558,1611,3222,4770
ln -s ../../D/runs/D_s42 valB/runs/D_s42
$PY scripts/run_scale.py --exp valB eval --systems D_s42/epoch1,D_s42/step3222,D_s42/step1611 --expect 680

# 4) B seed 43 / 5) D seed 43 — 위와 같은 명령에서 tag·seed만 바꾼다(B_s43 --seed 43, D_s43 --seed 43)
# 6) C seed 42 (선택, ≈ 9.6 h + 1.5 h): --exp C --tag C_s42 --epochs 2 --seed 42 --save-steps 1558,3222
```

## 순차 GPU 일정(승인 1이 12-01 밤일 때의 예)

| 순서 | 작업 | GPU 시간 | 누적 |
|---|---|---|---|
| 1 | A val-B 평가 4개 | 3.0 h | 3.0 h |
| 2 | B s42 학습 + 평가 3개 | 8.7 h | 11.7 h |
| 3 | D s42 학습 + 평가 3개 | 12.9 h | 24.6 h |
| 4 | B s43 학습 + 평가 3개 | 8.7 h | 33.3 h |
| 5 | D s43 학습 + 평가 3개 | 12.9 h | 46.2 h |
| 6 | (선택) C s42 학습 + 평가 | 11.1 h | 57.3 h |
| 8 | 최종 평가(부록 B: test-B 7모델 2.9 h, test-380 2모델 0.8 h, 외부·AF·ZA 7모델 약 2.5 h) | 약 6.2 h | 52.4 / 63.5 h |

- 학습 사이에 probe(약 5분)와 모델 로딩 시간이 더 든다.
- **12-02 00시에 시작하면 5번까지 12-03 밤, C 포함 시 12-04 오전에 끝난다.** 이후 최종 평가 6 h, 웹 통합(GPU 시연)은 12-05 이후다.
- 외부 테스트 영상 확보·라벨링·봉인(사람 10–12 h)은 GPU 작업과 병행하고, **12-04까지 봉인**해야 12-05 평가에 맞출 수 있다.
- D 2 epoch(21.5 h/seed)는 이 일정에 들어가지 않는다. D 1 epoch 결과와 남은 시간을 보고 따로 결정한다.

## 학습 안정성·복구 절차 (2026-12-01 점검, 코드 확인 결과. GPU 시험은 하지 않음)

| 항목 | 현재 동작(코드 근거) | 대응 |
|---|---|---|
| 중단 시 기록 | `steps.jsonl`은 step마다 flush된다. `training_report.json`은 로그 줄마다 다시 쓴다. 어댑터는 epoch 끝과 `--save-steps` 지점에만 저장된다 | 중단돼도 그때까지의 step 기록과 저장된 어댑터는 남는다. 지우지 않는다 |
| 이어서 학습 | **불가능하다.** `train.py`는 옵티마이저 상태를 저장하지 않고, 같은 `runs/<tag>`가 있으면 시작을 거부한다(`FileExistsError`) | 처음부터 새 tag로 다시 학습한다(예: `B_s42_retry1`, 같은 seed). 중단 원인과 이전 폴더는 그대로 두고 기록한다. 설정은 바꾸지 않는다 |
| GPU 메모리 초과 | watchdog이 예약 메모리 11 GiB를 넘으면 중단한다. `expandable_segments`, 클립마다 `empty_cache`. 실행 전 probe가 가장 긴 3클립을 시험한다 | probe 결과를 확인하고 다른 GPU 프로세스가 없는지 본다. 학습 설정(누적·프레임 수)은 바꾸지 않는다. 반복되면 중단하고 보고한다 |
| GPU 동시 실행 | `gpu_free_or_exit`가 다른 compute 프로세스가 있으면 시작을 거부한다. 체인은 `&&`로 순서대로 실행한다 | 사람이 직접 동시에 실행하지 않는다 |
| 데이터·프레임 누락 | `train.py`는 manifest에 없는 학습 행을 **조용히 뺀다.** `evaluate.load_data`도 같다 | `run_scale.py train`이 학습 전에 전체 행에 프레임이 있는지 확인하고, 하나라도 없으면 중단한다(12-01 추가). `eval --expect N`은 평가 수가 다르면 중단한다. 다운로드 후에는 `verify_pool.py`로 검사한다 |
| 디스크 | 어댑터 1개 약 132 MB. D는 epoch 1개 + step 4개 = 약 0.7 GB. pool 클립+프레임은 약 89 GB(전체) | 각 단계 전후로 `df -h /data`를 단계 로그에 남긴다 |
| 평가 연결 | 학습 성공 → `valB/runs/<tag>` 심볼릭 링크 → `run_scale.py --exp valB eval --systems … --expect 680` | 체인 명령은 위 단계별 명령 그대로(`&&` 연결). 실패하면 다음 단계로 넘어가지 않는다 |
| 순차 조건 | B s42 → D s42 → B s43 → D s43 → (C s42). 앞 실행의 평가 완료가 다음 학습의 시작 조건이다 | `aggregate_scale.py --set valB`로 결과를 갱신하고, 실험별 핵심 결과를 보고한 뒤 다음으로 넘어간다 |
