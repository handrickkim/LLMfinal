"""MT-min 비용 재산정(CPU, 토크나이저·전처리만. 모델 가중치·GPU 미사용). test 분할·test-B 미열람.
usage: mt_budget.py → multitask_1203/results/mt_budget.json (있으면 거부)
1) A 학습 3,113: J(PROMPT5→JSON) / C(해설 프롬프트→Tier1 해설) 입력·정답 토큰 실측(encode 와 같은 채팅 템플릿)
2) 영상 블록 토큰: A 학습 표본 24클립을 c3.encode(CPU)로 실측 → 프레임 수에 대한 회귀 → 3,113 전체 추정
3) 학습 시간: r1 steps.jsonl(실측 1,558 step) 단계별 초 ~ a·예제수 + b·입력토큰 + c·정답토큰 회귀 → J-only e1/e2, MT 예측
4) 평가 시간: 기존 자유 생성 기록(finetune-20261121 predictions: 생성 토큰·초)으로 디코드 토큰당 초 추정 + val-B JSON 실측(약 3.8 s/클립) 기준"""
import json, sys, random, statistics as S, collections as C
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parents[2]; X = A.parent; OUT = A / 'multitask_1203/results/mt_budget.json'
if OUT.exists(): raise SystemExit(f'{OUT} 이미 있음 — 덮어쓰지 않음')
sys.path.insert(0, str(X / 'multimodal-core3-20261122')); import core3_fold as c3
proc = c3.ft.load_processor(); tok = proc.tokenizer
cfg = json.loads((A / 'B/runs/B_s42/config.json').read_text()); PJ = cfg['prompt']
PC = ("테니스 포인트 영상에서 시간 순서대로 뽑은 프레임입니다. 영상에서 보이는 사실만으로 이 포인트를 한국어 2–4문장으로 해설하세요. "
      "선수는 화면 기준 '위쪽' 또는 '아래쪽'으로 부르고, 이름·점수·기록·감정은 말하지 마세요.")
src = (A / 'multitask_1203/scripts/mt_prep.py').read_text(); ns = {'random': random}; exec(src[src.index('def compose'):src.index('lens = [')], ns); compose = ns['compose']
KEYS = ['server', 'shot_count', 'last_shot', 'end_phase', 'point_winner']
jt = lambda t: json.dumps({k: t[k] for k in KEYS}, ensure_ascii=False, separators=(',', ':'))
def text_parts(prompt, answer):
    msgs = [{'role': 'user', 'content': [{'type': 'video'}, {'type': 'text', 'text': prompt}]}]
    p = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    f = proc.apply_chat_template(msgs + [{'role': 'assistant', 'content': [{'type': 'text', 'text': answer}]}], tokenize=False, add_generation_prompt=False)
    nv = len(tok(p, add_special_tokens=False)['input_ids'])  # 영상 자리표시 포함 텍스트 토큰(영상 확장 전)
    return nv, len(tok(f[len(p):], add_special_tokens=False)['input_ids'])
rows = [json.loads(l) for l in open(X / 'tennisvl-qlora-20261128/data/train.jsonl')]
man = json.loads((X / 'tennisvl-qlora-20261128/data/frame_manifest.json').read_text())['clips']
pj0, _ = text_parts(PJ, '{}'); pc0, _ = text_parts(PC, '.')
J_sup, C_sup = [], []
for i, r in enumerate(rows):
    J_sup.append(text_parts(PJ, jt(r['target']))[1]); C_sup.append(text_parts(PC, compose(r['target'], seed=i)[0])[1])
# 영상 블록: encode 실측(표본) → 프레임 수 회귀
c3.PROMPT = PJ; rng = random.Random(0); samp = rng.sample(rows, 24); fx, vy = [], []
for r in samp:
    b, info = c3.encode(proc, man[r['clip_id']], None); fx.append(len(man[r['clip_id']]['frames'])); vy.append(info['prompt_tokens'] - pj0 + 1)  # +1: 자리표시 1개 대체
k1, k0 = np.polyfit(fx, vy, 1); resid = max(abs(k1 * x + k0 - y) for x, y in zip(fx, vy))
VID = {r['clip_id']: k1 * len(man[r['clip_id']]['frames']) + k0 for r in rows}
inJ = {r['clip_id']: VID[r['clip_id']] + pj0 - 1 for r in rows}; inC = {r['clip_id']: VID[r['clip_id']] + pc0 - 1 for r in rows}
supJ = {r['clip_id']: s for r, s in zip(rows, J_sup)}; supC = {r['clip_id']: s for r, s in zip(rows, C_sup)}
# 학습 시간 회귀(r1 실측)
st = [json.loads(l) for l in open(X / 'tennisvl-qlora-20261128/runs/r1/steps.jsonl')]
Xm = np.array([[len(s['examples']), sum(inJ[c] + supJ[c] for c in s['examples'])] for s in st]); y = np.array([s['seconds'] for s in st])
coef, *_ = np.linalg.lstsq(Xm, y, rcond=None); a_ex, b_tok = coef
pred_r1 = float((Xm @ coef).sum()); meas_r1 = float(y.sum())
def train_sec(examples):  # examples: [(in_tok, sup_tok)], 4개씩 묶음
    return float(sum(a_ex + b_tok * (i + s) for i, s in examples))
J1 = [(inJ[c], supJ[c]) for c in inJ]; Cx = [(inC[c], supC[c]) for c in inC]
n_steps = lambda n: -(-n // 4)
# 손실 가중: 묶음 안에서 정답 토큰 비례 → MT 에서 J 가 받는 기울기 비중(기대값, J:C 무작위 섞임)
mJ, mC = S.mean(J_sup), S.mean(C_sup); j_share = mJ / (mJ + mC)
# 평가 시간
gen = []
for f in sorted((X / 'finetune-20261121-d9de859ba5/predictions').glob('*.jsonl')):
    for l in open(f):
        r = json.loads(l); g = r.get('generation_stats') or {}
        if 'generated_tokens' in g and 'seconds' in r and 'input_tokens' in r: gen.append((r['input_tokens'], g['generated_tokens'], r['seconds']))
G = np.array(gen); gcoef, *_ = np.linalg.lstsq(np.c_[np.ones(len(G)), G[:, 0], G[:, 1]], G[:, 2], rcond=None)
vb = [json.loads(l) for l in open(A / 'valB/results/eval/tvl_val__r1-epoch1.jsonl')]
vb_out = [len(tok(r['output'], add_special_tokens=False)['input_ids']) + 1 for r in vb]  # +1 EOS
gold = {json.loads(l)['clip_id']: json.loads(l)['target'] for l in open(A / 'protocol/val_B.jsonl')}
vb_c = [text_parts(PC, compose(gold[r['id']], seed=i)[0])[1] for i, r in enumerate(vb)]
JSON_S_PER_CLIP = 288 / 25 / 3   # chain_B_s43_eval 로그: 3시스템 25클립 288초(프레임 로드·prefill 포함)
dec = float(gcoef[2]); extra_c = (S.mean(vb_c) - S.mean(vb_out)) * dec
evalJ = 680 * JSON_S_PER_CLIP; evalC = 680 * (JSON_S_PER_CLIP + extra_c + (pc0 - pj0) * float(gcoef[1]))
q = lambda v: {'mean': round(S.mean(v), 1), 'p50': sorted(v)[len(v) // 2], 'p90': sorted(v)[int(.9 * len(v))], 'max': max(v)}
res = {
 'tokens_train_A3113': {'prompt_text_tokens(영상 제외)': {'J': pj0 - 1, 'C': pc0 - 1},
   'video_block_tokens': {'fit': f'{k1:.1f}×frames+{k0:.1f}', 'sample_n': 24, 'max_abs_resid': round(resid, 1), 'mean_est': round(S.mean(VID.values()), 1)},
   'input_tokens_J': q([round(v) for v in inJ.values()]), 'input_tokens_C': q([round(v) for v in inC.values()]),
   'supervised_tokens_J': q(J_sup), 'supervised_tokens_C': q(C_sup)},
 'train_time_model': {'fit': f'step_s = {a_ex:.3f}×예제 + {b_tok*1000:.4f}e-3×(입력+정답 토큰)', 'r1_measured_s': round(meas_r1), 'r1_fit_s': round(pred_r1)},
 'designs': {
   'J_only_e1 (A_s42_e1)': {'examples': 3113, 'optimizer_steps': n_steps(3113), 'J_examples': 3113, 'supervised_tokens_total': sum(J_sup), 'J_supervised_tokens': sum(J_sup), 'train_h_est': round(train_sec(J1) / 3600, 2)},
   'J_only_e2 (A_s42_e2)': {'examples': 6226, 'optimizer_steps': 2 * n_steps(3113), 'J_examples': 6226, 'supervised_tokens_total': 2 * sum(J_sup), 'J_supervised_tokens': 2 * sum(J_sup), 'train_h_est': round(2 * train_sec(J1) / 3600, 2), 'measured_h': round(meas_r1 / 3600, 2)},
   'MT_min (J+C, 1 epoch)': {'examples': 6226, 'optimizer_steps': n_steps(6226), 'J_examples': 3113, 'C_examples': 3113, 'supervised_tokens_total': sum(J_sup) + sum(C_sup), 'J_supervised_tokens': sum(J_sup), 'C_supervised_tokens': sum(C_sup), 'train_h_est': round((train_sec(J1) + train_sec(Cx)) / 3600, 2), 'J_gradient_share_expected': round(j_share, 3)}},
 'eval': {'gen_fit(finetune-20261121, n=%d)' % len(G): f's = {gcoef[0]:.2f} + {gcoef[1]*1000:.3f}e-3×입력 + {dec:.4f}×생성토큰', 'decode_s_per_token': round(dec, 4),
   'valB_J_output_tokens(r1-e1 실측)': q(vb_out), 'valB_C_output_tokens(생성기 정답 기준 추정)': q(vb_c),
   'valB_J_eval_min': round(evalJ / 60), 'valB_C_eval_min(최대 128토큰 상한 내, 정답 길이만큼 생성 가정)': round(evalC / 60),
   'valB_C_eval_min_worst(128토큰 모두 생성)': round(680 * (JSON_S_PER_CLIP + (128 - S.mean(vb_out)) * dec) / 60)},
}
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1)); print(json.dumps(res, ensure_ascii=False, indent=1))
