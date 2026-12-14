# 승인(12-02): B s42 체인 완료 후 → 실제 웹 추론 통합 시험(≤15분) → GPU 반환 확인 → D s42 체인. 통합 시험 실패해도 D는 진행(일정 우선), 단 GPU가 비어야 시작.
set -u
A=${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201; WEB=${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/inference-web-20261201; VPY=${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python
BLOG=$A/logs/chain_B_s42_1201_1940.log
gpu_free() { [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; }
until grep -q "^exit " $BLOG; do sleep 60; done
if ! grep -q "EVAL_B_s42_DONE" $BLOG || ! grep -q "^exit 0" $BLOG; then echo "B_CHAIN_FAILED $(date +%T) — 통합 시험·D 시작 안 함"; exit 1; fi
echo "B_CHAIN_OK $(date +%T)"; sleep 20; gpu_free || { echo "GPU_BUSY_AFTER_B $(date +%T)"; nvidia-smi; exit 1; }
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
T0=$(date +%s); echo "INTEGRATION_START $(date +%T)"
(while :; do echo "$(date +%T) $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)"; sleep 1; done) > $WEB/logs/gpu_mem_integration_1202.txt 2>&1 & SAMP=$!
cd $WEB; taskset -c 16-19 nice -n 10 $VPY -I -B infer_server.py --config config_qwen_test.json >> logs/server_8782_qwen.log 2>&1 & SRV=$!
for i in $(seq 60); do python3 -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8782/api/config')" 2>/dev/null && break; sleep 1; done
timeout 600 python3 -I -B tests/run_qwen_integration.py http://127.0.0.1:8782 $WEB/logs/qwen_integration_result.json; RC1=$?
echo "WEB_TEST_RC $RC1 $(date +%T)"; kill $SRV 2>/dev/null; for i in $(seq 30); do kill -0 $SRV 2>/dev/null || break; sleep 1; done; kill -9 $SRV 2>/dev/null
for i in $(seq 30); do gpu_free && break; sleep 1; done; gpu_free && echo "GPU_RELEASED_AFTER_WEB $(date +%T)" || echo "GPU_NOT_RELEASED_AFTER_WEB"
RC2=skip; if [ $RC1 -eq 0 ] && gpu_free; then timeout 300 taskset -c 16-19 nice -n 10 $VPY -I -B tests/eval_parity_3clips.py $WEB/logs/qwen_integration_result.json $WEB/logs/qwen_eval_parity.json; RC2=$?; fi
echo "PARITY_RC $RC2 $(date +%T)"; for i in $(seq 30); do gpu_free && break; sleep 1; done
kill $SAMP 2>/dev/null; gpu_free && echo "GPU_RELEASED $(date +%T)" || { echo "GPU_NOT_RELEASED — D 시작 안 함"; nvidia-smi; exit 1; }
echo "INTEGRATION_WINDOW_DONE $(( $(date +%s) - T0 ))s web=$RC1 parity=$RC2"
cd $A; TS=$(date +%m%d_%H%M); cp logs/chain_D_s42_prepared.sh logs/chain_D_s42_$TS.sh
bash logs/chain_D_s42_$TS.sh > logs/chain_D_s42_$TS.log 2>&1; echo "exit $? $(date '+%F %T')" >> logs/chain_D_s42_$TS.log; echo "D_CHAIN_EXIT $(tail -1 logs/chain_D_s42_$TS.log)"
