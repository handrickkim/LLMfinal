#!/bin/bash
# RAG 탐색 1회 실행(12-05 승인). GPU 60초 연속 비어야 시작. 11 GiB 감시, 전체 60분 timeout. 실패 시 재실행 없음. 종료 후 CPU 채점.
set -u
R=${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201/rag_1205; L=$R/logs; S=$L/status.log; PY=${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python
st() { echo "$(date '+%F %T') $*" >> $S; }
exec 9>$L/run.lock; flock -n 9 || { st DUPLICATE; exit 1; }
export PYTHONDONTWRITEBYTECODE=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
ok=0; for i in $(seq 300); do [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] && ok=$((ok+1)) || ok=0; [ $ok -ge 60 ] && break; sleep 1; done
[ $ok -ge 60 ] || { st "STOP GPU_BUSY"; nvidia-smi >> $S; exit 1; }
st "START $(nvidia-smi --query-gpu=memory.used --format=csv,noheader)"
cd $R; CUDA_VISIBLE_DEVICES=0 OMP_NUM_THREADS=4 taskset -c 16-19 nice -n 10 timeout -s TERM 3600 $PY -I -B scripts/run_rag.py > $L/run.log 2>&1 & P=$!
st "RUN pid=$P"
while kill -0 $P 2>/dev/null; do u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1); echo "$(date +%T) $u" >> $L/gpu_mem.txt
  [ "$u" -gt 11264 ] && { st "WATCHDOG $u MiB — kill $P"; pkill -TERM -P $P; kill -TERM $P; }; sleep 1; done
wait $P; rc=$?; st "RUN_END rc=$rc $(tail -1 $L/run.log)"
sleep 5; st "GPU after: $(nvidia-smi --query-gpu=memory.used --format=csv,noheader) apps=[$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | tr '\n' ' ')]"
[ -s $R/results/outputs.jsonl ] && { OMP_NUM_THREADS=2 taskset -c 16-17 $PY -I -B scripts/score_rag.py > $L/score.log 2>&1; st "SCORE rc=$?"; }
st END
