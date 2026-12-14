# 승인(12-02 22시): B s43 학습·val-B 평가 정상 완료(exit 0, EVAL_B_s43_DONE) 후 자동 실행. D s42 체인과 같은 명령, seed 만 43.
# 메모리 검사는 기존 D 결과(ok) 재사용(덮어쓰지 않음). 중간 저장 1558,1611,3222,4770 / 평가 epoch1·step3222·step1611 = D s42 와 동일.
set -e
cd ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
PY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
df -h /data | tail -1
python3 -c "import json;assert json.load(open('D/results/memory_probe.json'))['ok']" && echo "PROBE_D_REUSED_OK $(date +%T)"
$PY scripts/run_scale.py --exp D train --tag D_s43 --epochs 1 --seed 43 --save-steps 1558,1611,3222,4770 && echo "TRAIN_D_s43_DONE $(date +%T)"
ls -la D/runs/D_s43 D/runs/D_s43/adapters
ln -s ../../D/runs/D_s43 valB/runs/D_s43
$PY scripts/run_scale.py --exp valB eval --systems D_s43/epoch1,D_s43/step3222,D_s43/step1611 --expect 680 && echo "EVAL_D_s43_DONE $(date +%T)"
df -h /data | tail -1
