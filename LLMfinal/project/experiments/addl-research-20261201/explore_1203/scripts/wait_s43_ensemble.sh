#!/bin/bash
# 12-03 승인: D s43 체인 정상 종료 후 seed 43 결합·해설 정책 분석(사전 고정 규칙, 같은 스크립트) 1회 + seed 42 비교. CPU 2코어, GPU 미사용.
set -u
A=${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201; cd $A; S=logs/recover_1203_status.log; E=explore_1203
VPY="taskset -c 2-3 nice -n 15 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
st() { echo "$(date '+%F %T') $*" >> $S; }
exec 9>$E/logs/wait_s43.lock; flock -n 9 || { st "S43_ENSEMBLE_DUPLICATE pid=$$"; exit 1; }
st "S43_ENSEMBLE_WAIT_START pid=$$ sid=$(ps -o sid= -p $$) ppid=$PPID"
end=$(date -d '2026-12-09 00:00' +%s)
until grep -q "chain_D_s43 EXIT rc=0" $S; do
  grep -q "chain_D_s43 FAILED\|chain_D_s43 EXIT rc=[1-9]\|chain_D_s43 GPU_BUSY" $S && { st "S43_ENSEMBLE_NOT_RUN (D s43 체인 실패)"; exit 1; }
  [ $(date +%s) -gt $end ] && { st "S43_ENSEMBLE_TIMEOUT"; exit 1; }; sleep 300; done
sleep 30; grep -q "chain_D_s43 FAILED" $S && { st "S43_ENSEMBLE_NOT_RUN (완료 표시 없음)"; exit 1; }
for i in $(seq 12); do grep -q '"D_s43_e1"' results/compare_svcfit_valB.json 2>/dev/null && break; sleep 300; done   # 서비스 갱신이 끝난 뒤 읽기(최대 1시간)
sleep 60
$VPY $E/scripts/ensemble_reliability.py --seed 43 > $E/logs/s43_ensemble.log 2>&1; rc=$?; st "S43_ENSEMBLE EXIT rc=$rc ($E/results/s43/REPORT.md)"
[ $rc -eq 0 ] || exit $rc
$VPY $E/scripts/compare_seeds.py $E/results/s42/analysis.json $E/results/s43/analysis.json $E/results/COMPARE_s42_s43.md > $E/logs/compare_seeds.log 2>&1; rc=$?
st "S43_COMPARE EXIT rc=$rc ($E/results/COMPARE_s42_s43.md)"
