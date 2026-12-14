"""발표용 직접 질문 비교(GPU, **별도 승인 후 실행**). 같은 클립·같은 질문을 미학습 Qwen3-VL-4B(base)와 최종 선정 어댑터(ft)에 준다.
usage: PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True python -I -B qa_compare.py   → qa/qa_outputs.jsonl, qa/qa_meta.json (있으면 거부)
- 사전 고정 확인: qa/QA_PREREG.sha256 의 파일 해시가 맞지 않으면 종료. FINAL_SELECTION.json 이 없거나 어댑터 해시가 다르면 종료.
- 입력: valB frame_manifest(variable16), evaluate.py와 같은 encode·generate(greedy). 질문·생성 길이는 qa_questions.json 그대로.
- 원출력 그대로 저장. Q0(JSON)은 c3.parse 결과를 따로 기록하되 정답 형식으로 고치지 않는다(파싱 실패 = 실패).
- base는 같은 모델 객체에서 disable_adapter()로 생성한다(evaluate.py의 base 경로와 같음)."""
import hashlib, json, subprocess, sys, time
from pathlib import Path
A = Path(__file__).resolve().parents[2]; X = A.parent; P = A / 'presentation_1203'; QA = P / 'qa'
OUTJ, OUTM = QA / 'qa_outputs.jsonl', QA / 'qa_meta.json'
if OUTJ.exists() or OUTM.exists(): raise SystemExit('qa 출력 이미 있음 — 덮어쓰지 않음')
r = subprocess.run(['sha256sum', '-c', 'qa/QA_PREREG.sha256'], cwd=P, capture_output=True, text=True)
if r.returncode: raise SystemExit('사전 고정 해시 불일치:\n' + r.stdout + r.stderr)
FS = A / 'results/pre_test/FINAL_SELECTION.json'
if not FS.exists(): raise SystemExit('FINAL_SELECTION.json 없음 — 최종 모델 확정 후 실행')
fs = json.loads(FS.read_text()); tag, ck = fs['system'].split('/')
ADIR = {'r1': X / 'tennisvl-qlora-20261128/runs/r1', 'aprime_s43': A / 'aprime/runs/aprime_s43'}
AD = ADIR.get(tag, A / tag[0] / 'runs' / tag) / 'adapters' / ck
key = str((AD / 'adapter_model.safetensors').relative_to(X))
if hashlib.sha256((AD / 'adapter_model.safetensors').read_bytes()).hexdigest() != fs['sha256'][key]: raise SystemExit('어댑터 해시가 FINAL_SELECTION과 다름')
sys.path.insert(0, str(X / 'tennisvl-qlora-20261128/scripts')); sys.path.insert(0, str(X / 'multimodal-core3-20261122'))
import train as T  # noqa: E402
c3 = T.c3; ft = c3.ft
Q = json.loads((QA / 'qa_questions.json').read_text())['questions']; C = json.loads((QA / 'qa_clips.json').read_text())['clips']
MAN = json.loads((A / 'valB/data/frame_manifest.json').read_text())['clips']
T.gpu_free_or_exit()
import torch  # noqa: E402
from peft import PeftModel  # noqa: E402
t_load = time.time(); processor = ft.load_processor(); model = PeftModel.from_pretrained(ft.load_base(training=False), AD, adapter_name='ft'); model.eval()
t_load = round(time.time() - t_load, 1); torch.cuda.reset_peak_memory_stats(0); t0 = time.time()
with open(OUTJ, 'w') as fo:
    for c in C:
        for q in Q:
            c3.PROMPT = T.PROMPT5 if q['prompt'] == '@PROMPT5' else q['prompt']
            b, info = c3.encode(processor, MAN[c['clip_id']]); b = {k: v.to(0) for k, v in b.items()}
            for sysname in ('base', 'ft'):
                t1 = time.time()
                if sysname == 'base':
                    with model.disable_adapter(): text, st = ft.generate(model, processor, b, max_new_tokens=q['max_new_tokens'])
                else: text, st = ft.generate(model, processor, b, max_new_tokens=q['max_new_tokens'])
                rec = {'clip_id': c['clip_id'], 'question': q['id'], 'system': sysname, 'prompt': c3.PROMPT, 'output': text, 'seconds': round(time.time() - t1, 2),
                       'generated_tokens': st['generated_tokens'], 'ended_with_eos': st['ended_with_eos'], 'reached_token_limit': st['reached_token_limit'],
                       'video_tokens': info['video_tokens'], 'frames': len(MAN[c['clip_id']]['frames'])}
                if q['kind'] == 'structured':
                    strict, p = c3.parse(text); rec.update(parsed=p is not None, strict=strict, pred=p)
                fo.write(json.dumps(rec, ensure_ascii=False) + '\n'); fo.flush()
        print(c['clip_id'], f'{time.time() - t0:.0f}s', flush=True)
OUTM.write_text(json.dumps({'final_system': fs['system'], 'adapter': str(AD), 'n_clips': len(C), 'n_questions': len(Q), 'load_seconds': t_load,
                            'gen_seconds': round(time.time() - t0, 1), 'peak_reserved_gib': round(torch.cuda.max_memory_reserved(0) / 2 ** 30, 2),
                            'at': time.strftime('%F %T')}, ensure_ascii=False, indent=1))
