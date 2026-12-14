"""RAG 탐색 실험 생성(GPU, 12-05 사용자 승인 1회 실행, 실패 시 재실행 금지).
usage: PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True python -I -B run_rag.py → results/outputs.jsonl, results/run_meta.json (있으면 거부)
- PREREG.sha256 불일치·FINAL_SELECTION 어댑터 해시 불일치 시 종료. 원본 = 같은 객체 disable_adapter(). greedy.
- 텍스트: A·B·D(C는 입력이 A와 동일 → 실행 안 함). 영상: A·B·C·D. 정답(gold)은 입력에 쓰지 않는다(B 실제 예측 b_pred_raw만).
- 시간 가드: 생성 누적 50분 초과 시 중단(부분 결과 보존)."""
import hashlib, json, subprocess, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; A = R.parent; X = A.parent; M = R / 'materials'
OUTJ, OUTM = R / 'results/outputs.jsonl', R / 'results/run_meta.json'
if OUTJ.exists() or OUTM.exists(): raise SystemExit('출력 이미 있음 — 덮어쓰지 않음')
r = subprocess.run(['sha256sum', '-c', 'PREREG.sha256'], cwd=R, capture_output=True, text=True)
if r.returncode: raise SystemExit('사전 고정 해시 불일치:\n' + r.stdout + r.stderr)
fs = json.loads((A / 'results/pre_test/FINAL_SELECTION.json').read_text()); tag, ck = fs['system'].split('/')
if fs['system'] != 'B_s42/epoch2': raise SystemExit(f'공식 모델이 B_s42/epoch2 아님: {fs["system"]}')
AD = A / 'B/runs/B_s42/adapters/epoch2'; key = str((AD / 'adapter_model.safetensors').relative_to(X))
if hashlib.sha256((AD / 'adapter_model.safetensors').read_bytes()).hexdigest() != fs['sha256'][key]: raise SystemExit('어댑터 해시 불일치')
P = json.loads((M / 'prompts_v0.json').read_text()); KB = {k['id']: k for k in json.loads((M / 'kb_v0.json').read_text())['items']}
TQ = json.loads((M / 'eval_text_q30.json').read_text())['questions']; V = json.loads((M / 'eval_video_za10.json').read_text())['points']
RET = json.loads((R / 'results/retrieval_v0.json').read_text())
def ctx(ids): return P['rag_head'] + '\n' + '\n'.join(f"[{i}] {KB[i]['title']}: {KB[i]['text']}" for i in ids)
def text_prompt(s, q, ids):
    if s == 'D': return f"{ctx(ids)}\n\n질문: {q}\n{P['rag_instr']} {P['common']}"
    return f"{q}\n{P['common']}"
def video_prompt(s, q, p, ids):
    if s in ('A', 'B'): return f"{q}\n{P['common']}"
    pred = f"{P['pred_head']}{p['b_pred_raw']}\n{P['glossary']}"
    if s == 'C': return f"{pred}\n\n질문: {q}\n{P['common']}"
    return f"{pred}\n\n{ctx(ids)}\n\n질문: {q}\n{P['rag_instr']} {P['common']}"
sys.path.insert(0, str(X / 'tennisvl-qlora-20261128/scripts')); sys.path.insert(0, str(X / 'multimodal-core3-20261122'))
import train as T  # noqa: E402
c3 = T.c3; ft = c3.ft
T.gpu_free_or_exit()
import torch  # noqa: E402
from peft import PeftModel  # noqa: E402
t_load = time.time(); processor = ft.load_processor(); model = PeftModel.from_pretrained(ft.load_base(training=False), AD, adapter_name='ft'); model.eval()
t_load = round(time.time() - t_load, 1); torch.cuda.reset_peak_memory_stats(0); t0 = time.time(); n = 0; stopped = None
def gen(s, b, mnt):
    if s == 'B': return ft.generate(model, processor, b, max_new_tokens=mnt)
    with model.disable_adapter(): return ft.generate(model, processor, b, max_new_tokens=mnt)
def rec(fo, **kw):
    global n; fo.write(json.dumps(kw, ensure_ascii=False) + '\n'); fo.flush(); n += 1
with open(OUTJ, 'w') as fo:
    for q in TQ:
        if time.time() - t0 > 3000: stopped = 'time_guard'; break
        ids = [x['id'] for x in RET['text'][q['id']]]
        for s in ('A', 'B', 'D'):
            pt = text_prompt(s, q['q'], ids)
            ptxt = processor.apply_chat_template([{'role': 'user', 'content': [{'type': 'text', 'text': pt}]}], tokenize=False, add_generation_prompt=True)
            b = {k: v.to(0) for k, v in dict(processor(text=[ptxt], return_tensors='pt')).items()}
            t1 = time.time(); text, st = gen(s, b, P['text_max_new_tokens'])
            rec(fo, task='text', item=q['id'], system=s, retrieved=ids if s == 'D' else None, prompt=pt, output=text, seconds=round(time.time() - t1, 2),
                generated_tokens=st['generated_tokens'], ended_with_eos=st['ended_with_eos'], reached_token_limit=st['reached_token_limit'])
    print('text done', f'{time.time() - t0:.0f}s', flush=True)
    for p in V:
        if stopped or time.time() - t0 > 3000: stopped = stopped or 'time_guard'; break
        for vq in P['video_questions']:
            ids = [x['id'] for x in RET['video'][f"{p['id']}|{vq['id']}"]]
            for s in ('A', 'B', 'C', 'D'):
                c3.PROMPT = video_prompt(s, vq['q'], p, ids)
                b, info = c3.encode(processor, p['manifest']); b = {k: v.to(0) for k, v in b.items()}
                t1 = time.time(); text, st = gen(s, b, vq['max_new_tokens'])
                rec(fo, task='video', item=f"{p['id']}|{vq['id']}", system=s, retrieved=ids if s == 'D' else None, prompt=c3.PROMPT, output=text,
                    seconds=round(time.time() - t1, 2), generated_tokens=st['generated_tokens'], ended_with_eos=st['ended_with_eos'],
                    reached_token_limit=st['reached_token_limit'], video_tokens=info['video_tokens'], frames=len(p['manifest']['frames']))
        print(p['id'], f'{time.time() - t0:.0f}s', flush=True)
OUTM.write_text(json.dumps({'final_system': fs['system'], 'adapter': str(AD), 'n_records': n, 'expected_records': len(TQ) * 3 + len(V) * 2 * 4, 'stopped': stopped,
                            'load_seconds': t_load, 'gen_seconds': round(time.time() - t0, 1), 'peak_reserved_gib': round(torch.cuda.max_memory_reserved(0) / 2 ** 30, 2),
                            'at': time.strftime('%F %T')}, ensure_ascii=False, indent=1))
print('DONE', n, flush=True)
