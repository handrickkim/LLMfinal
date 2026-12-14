# 승인(12-02): D s42 체인 완료 → 8B 실행 가능성 시험(≤30분) → GPU 반환 확인 후 실행. B s42 체인과 같은 명령(seed만 43). 메모리 검사는 기존 B 결과(ok) 재사용(덮어쓰지 않음).
set -e
cd ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
PY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
df -h /data | tail -1
python3 -c "import json;assert json.load(open('B/results/memory_probe.json'))['ok']" && echo "PROBE_B_REUSED_OK $(date +%T)"
$PY scripts/run_scale.py --exp B train --tag B_s43 --epochs 2 --seed 43 --save-steps 1558 && echo "TRAIN_B_s43_DONE $(date +%T)"
ls -la B/runs/B_s43
ln -s ../../B/runs/B_s43 valB/runs/B_s43
$PY scripts/run_scale.py --exp valB eval --systems B_s43/epoch1,B_s43/epoch2,B_s43/step1558 --expect 680 && echo "EVAL_B_s43_DONE $(date +%T)"
df -h /data | tail -1
