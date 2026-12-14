"""미학습 Qwen3-VL-4B val-B 680 제로샷 평가(GPU, **별도 승인 후 실행**). evaluate.py 수정 없이 ROOT만 이 폴더의 base_valB로 바꾼다.
usage: PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True python -I -B run_base_valB.py
- data/val.jsonl, data/frame_manifest.json = valB와 같은 파일(심볼릭 링크) → 같은 680클립·variable16 프레임·PROMPT5·greedy 64·같은 revision.
- 출력은 base_valB/results/eval/ (공식 valB/results와 분리). evaluate.py가 기존 출력 덮어쓰기를 거부한다.
- 후처리(CPU): compare_models.py ftba_valB <최종> base=... <최종>=valB/results/eval/... → 9개 지표 + v2 해설 사실."""
import sys
from pathlib import Path
A = Path(__file__).resolve().parents[2]; X = A.parent
sys.path.insert(0, str(X / 'tennisvl-qlora-20261128/scripts')); sys.path.insert(0, str(X / 'multimodal-core3-20261122'))
import train as T  # noqa: E402
import evaluate as E  # noqa: E402
T.ROOT = E.ROOT = A / 'presentation_1203/base_valB'
sys.argv = ['evaluate.py', '--data', 'tvl_val', '--systems', 'base']; E.main()
