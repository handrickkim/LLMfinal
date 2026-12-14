set -e
cd ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
PY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
df -h /data | tail -1
$PY scripts/run_scale.py --exp B probe && echo "PROBE_B_DONE $(date +%T)"
$PY scripts/run_scale.py --exp B train --tag B_s42 --epochs 2 --seed 42 --save-steps 1558 && echo "TRAIN_B_s42_DONE $(date +%T)"
ls -la B/runs/B_s42
ln -s ../../B/runs/B_s42 valB/runs/B_s42
$PY scripts/run_scale.py --exp valB eval --systems B_s42/epoch1,B_s42/epoch2,B_s42/step1558 --expect 680 && echo "EVAL_B_s42_DONE $(date +%T)"
df -h /data | tail -1
