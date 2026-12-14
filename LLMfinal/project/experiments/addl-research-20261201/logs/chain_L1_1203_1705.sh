# 승인(12-02 22시): D s43 학습·평가 정상 완료 후 자동 실행. 탐색적 개선 실험(공식 선정 후보 아님). 결과는 L1/ 아래에만 저장(공식 valB/results 와 분리).
set -e
cd ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
PY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
df -h /data | tail -1
$PY scripts/run_l1.py train && echo "TRAIN_L1_DONE $(date +%T)"
ls -la L1/runs/L1_s42 L1/runs/L1_s42/adapters
$PY scripts/run_l1.py eval && echo "EVAL_L1_DONE $(date +%T)"
OMP_NUM_THREADS=2 taskset -c 2-3 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B scripts/analyze_l1.py && echo "ANALYZE_L1_DONE $(date +%T)"
df -h /data | tail -1
