# B s42 체인(EVAL_B_s42_DONE, exit 0) 확인 후 실행. 실행 전: nvidia-smi --query-compute-apps=pid --format=csv,noheader 가 비어 있어야 함.
set -e
cd ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
PY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
df -h /data | tail -1
$PY scripts/run_scale.py --exp D probe && echo "PROBE_D_DONE $(date +%T)"
$PY scripts/run_scale.py --exp D train --tag D_s42 --epochs 1 --seed 42 --save-steps 1558,1611,3222,4770 && echo "TRAIN_D_s42_DONE $(date +%T)"
ls -la D/runs/D_s42 D/runs/D_s42/adapters
ln -s ../../D/runs/D_s42 valB/runs/D_s42
$PY scripts/run_scale.py --exp valB eval --systems D_s42/epoch1,D_s42/step3222,D_s42/step1611 --expect 680 && echo "EVAL_D_s42_DONE $(date +%T)"
df -h /data | tail -1
