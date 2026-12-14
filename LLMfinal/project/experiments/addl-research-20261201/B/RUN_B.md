# 실험 B 실행 절차 (다운로드 승인 후에만)

```bash
cd ${TENNIS_WORKSPACE}/tennis-commentary/experiments/addl-research-20261201/B
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True PYTHONDONTWRITEBYTECODE=1
PY="taskset -c 16-19 nice -n 10 ${TENNIS_WORKSPACE}/tennis-vlm-env/bin/python -I -B"
# 0) GPU 확인: nvidia-smi --query-compute-apps=pid --format=csv,noheader 가 비어 있어야 함
$PY scripts/prepare_B.py --approved        # 3,329 클립 다운로드(5.78GB) + 프레임 추출 + manifest 병합 (CPU·네트워크)
$PY scripts/run.py probe                   # 메모리 검사(가장 긴 3클립)
$PY scripts/run.py train --tag B_s42 --epochs 2 --sampler natural --seed 42    # 약 6.5시간, epoch1(1,611 step)·epoch2(3,222 step) 어댑터 저장
$PY scripts/run.py eval --data tvl_val --systems B_s42/epoch1,B_s42/epoch2       # validation 340
```
- 학습 설정: r1과 같은 train.py(수정 없음). LoRA r16/α32/dropout 0.05, lr 1e-4, 누적 4, grad clip 1.0, 2 epoch, natural, seed 42, variable16, PROMPT5.
- r1과 다른 것: `data/train.jsonl`(6,442)과 `data/frame_manifest.json`(r1 항목 + 신규 3,329)뿐.
- 같은 step 보조 비교: B epoch1(1,611 step) ↔ A epoch2(1,558 step).
- val-B 평가는 val-B 클립 다운로드 승인 후 별도 eval 폴더에서 한다(A·A'·B 같은 클립).
