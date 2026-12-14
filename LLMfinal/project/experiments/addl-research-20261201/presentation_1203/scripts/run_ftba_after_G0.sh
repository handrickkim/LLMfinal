#!/bin/bash
# 12-03 사용자 승인: D s43 → 공식 최종 선정 → L1·G0 완료 → GPU 반환 확인 → G1(미학습 4B val-B 680) → G2(8클립 직접 질문) → GPU 반환 확인.
# test-B 미사용. 재시도 없음. 선행 단계 실패 시 실행하지 않고 기록만 남긴다(수동 판단).
set -u
A=${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201; P=$A/presentation_1203; cd $A; S=logs/recover_1203_status.log
st() { echo "$(date '+%F %T') $*" >> $S; }
exec 9>logs/ftba_after_G0.lock; flock -n 9 || { st "FTBA_WAIT_DUPLICATE pid=$$"; exit 1; }
st "FTBA_WAIT_START pid=$$ sid=$(ps -o sid= -p $$) ppid=$PPID"
end=$(date -d '2026-12-09 00:00' +%s)
until grep -q "G0_DONE" $S; do
  grep -q "G0_FAILED\|G0_NOT_STARTED\|G0_TIMEOUT" $S && { st "FTBA_NOT_STARTED (G0 미완료 — 수동 판단 필요)"; exit 1; }
  [ $(date +%s) -gt $end ] && { st "FTBA_TIMEOUT"; exit 1; }; sleep 120; done
grep -q "FINAL_SELECTION EXIT rc=0" $S && [ -f results/pre_test/FINAL_SELECTION.json ] || { st "FTBA_NOT_STARTED (FINAL_SELECTION 없음)"; exit 1; }
(cd $P && sha256sum -c qa/QA_PREREG.sha256 && sha256sum -c qa/EVAL_CRITERIA_PREREG.sha256) >> $S 2>&1 || { st "FTBA_NOT_STARTED (사전 고정 해시 불일치)"; exit 1; }
gpu_wait() { ok=0; for i in $(seq 600); do
  if [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; then ok=$((ok+1)); else ok=0; fi
  [ $ok -ge 60 ] && return 0; sleep 1; done; return 1; }
gpu_wait || { st "FTBA_NOT_STARTED GPU_BUSY"; nvidia-smi >> $S; exit 1; }
st "FTBA GPU 반환 확인($(nvidia-smi --query-gpu=memory.used --format=csv,noheader), 60초 연속 비어 있음)"
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
GPY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
CPY="env OMP_NUM_THREADS=2 taskset -c 2-3 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
TS=$(date +%m%d_%H%M); L1=logs/ftba_G1_$TS.log; L2=logs/ftba_G2_$TS.log; LP=logs/ftba_post_$TS.log
st "G1 START log=$L1"; $GPY $P/scripts/run_base_valB.py > $L1 2>&1; rc=$?; st "G1 EXIT rc=$rc"
[ $rc -eq 0 ] || { st "FTBA_STOP (G1 실패 — G2 미실행, 재시도 없음)"; exit 1; }
SYSN=$(python3 -c "import json;print(json.load(open('results/pre_test/FINAL_SELECTION.json'))['system'].replace('/','-'))")
NAME=$(python3 -c "import json;print(json.load(open('results/pre_test/FINAL_SELECTION.json'))['model_name'])")
BASEF=$P/base_valB/results/eval/tvl_val__base.jsonl; FTF=valB/results/eval/tvl_val__$SYSN.jsonl; mkdir -p $P/results
{ $CPY scripts/compare_models.py ftba_valB $NAME base=$BASEF $NAME=$FTF > /dev/null && echo COMPARE_OK
  $CPY $P/scripts/ftba_analyze.py $BASEF $FTF $P/results/ftba_valB.json > /dev/null && echo ANALYZE_OK
  $CPY scripts/pre_test/commentary_policy_eval.py $BASEF $P/results/policy_base_valB.json > /dev/null && echo POLICY_BASE_OK
  $CPY scripts/pre_test/commentary_policy_eval.py $FTF $P/results/policy_final_valB.json > /dev/null && echo POLICY_FINAL_OK; } > $LP 2>&1
st "G1_POST $(grep -c _OK $LP)/4 OK (log=$LP)"
gpu_wait || { st "FTBA_STOP (G1 뒤 GPU 미반환 — G2 미실행)"; nvidia-smi >> $S; exit 1; }
st "G2 START log=$L2"; (cd $P && $GPY scripts/qa_compare.py) > $L2 2>&1; rc=$?; st "G2 EXIT rc=$rc"
[ $rc -eq 0 ] || { st "FTBA_STOP (G2 실패 — 재시도 없음)"; exit 1; }
$CPY $P/scripts/build_qa_report.py $P/qa/qa_outputs.jsonl $P/qa/report >> $LP 2>&1; st "G2_REPORT rc=$?"
sleep 30; [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] && st "FTBA_DONE GPU 반환 확인($(nvidia-smi --query-gpu=memory.used --format=csv,noheader))" || { st "FTBA_DONE 그러나 GPU 사용 중"; nvidia-smi >> $S; }
