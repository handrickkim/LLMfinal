# G0 GPU 실행(미예약 — 사용자 별도 승인 후 GPU 가 비어 있을 때만 수동 실행). 예상 약 1.5 h(204클립 × 2조건 × 3모델 + 재현 20).
set -e
cd ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201
[ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ] || { echo GPU_BUSY; exit 1; }
sha256sum -c g0/FREEZE_g0.sha256
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=0
PY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
for c in normal black swap; do $PY scripts/run_g0.py $c && echo "G0_${c}_DONE $(date +%T)"; done
OMP_NUM_THREADS=2 taskset -c 2-3 nice -n 10 ${TENNIS_WORKSPACE:?set TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B scripts/g0_analyze.py && echo "G0_ANALYZE_DONE $(date +%T)"
