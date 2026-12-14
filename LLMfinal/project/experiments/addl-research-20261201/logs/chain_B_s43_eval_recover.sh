# 복구(12-03 승인): VSCode 서버 재시작(01:19)으로 중단된 B s43 val-B 평가 재실행. 학습 없음. 원래 체인과 같은 평가 명령·조건(체크포인트 3개, 680).
set -e
cd ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
PY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
df -h /data | tail -1
$PY scripts/run_scale.py --exp valB eval --systems B_s43/epoch1,B_s43/epoch2,B_s43/step1558 --expect 680 && echo "EVAL_B_s43_DONE $(date +%T)"
df -h /data | tail -1
