"""순수 파이썬 TF-IDF(문자 2~3그램) 검색. 결과를 results/retrieval_v0.json 으로 고정(있으면 거부). GPU 미사용."""
import json, math, re, sys
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[1]; M = R / 'materials'; OUT = R / 'results/retrieval_v0.json'
def grams(s):
    s = re.sub(r'\s+', ' ', s.lower()); return Counter(s[i:i + n] for n in (2, 3) for i in range(len(s) - n + 1) if ' ' not in s[i:i + n].strip())
def build(items):
    docs = [grams(it['title'] + ' ' + it['text']) for it in items]; df = Counter(g for d in docs for g in d); N = len(docs)
    idf = {g: math.log((N + 1) / (c + 1)) + 1 for g, c in df.items()}
    vec = lambda c: (lambda v: (v, math.sqrt(sum(x * x for x in v.values())) or 1.0))({g: (1 + math.log(n)) * idf[g] for g, n in c.items() if g in idf})
    dv = [vec(d) for d in docs]
    def search(q, k):
        qv, qn = vec(grams(q)); sc = [(sum(w * d.get(g, 0) for g, w in qv.items()) / (qn * dn), it['id']) for (d, dn), it in zip(dv, items)]
        return [{'id': i, 'score': round(s, 4)} for s, i in sorted(sc, key=lambda x: (-x[0], x[1]))[:k]]
    return search
def video_query(vq, p): return vq + ' ' + str(p['b_pred'].get('last_shot', '')) + ' ' + str(p['b_pred'].get('end_phase', ''))
if __name__ == '__main__':
    if OUT.exists(): sys.exit('retrieval_v0.json 이미 있음 — 덮어쓰지 않음')
    kb = json.loads((M / 'kb_v0.json').read_text())['items']; P = json.loads((M / 'prompts_v0.json').read_text())
    TQ = json.loads((M / 'eval_text_q30.json').read_text())['questions']; V = json.loads((M / 'eval_video_za10.json').read_text())['points']
    S = build(kb); k = P['retrieval']['top_k']
    out = {'text': {q['id']: S(q['q'], k) for q in TQ}, 'video': {f"{p['id']}|{vq['id']}": S(video_query(vq['q'], p), k) for p in V for vq in P['video_questions']}}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    hit = sum(bool(set(q['kb']) & {r['id'] for r in out['text'][q['id']]}) for q in TQ); print(f'text retrieval hit@{k}: {hit}/{len(TQ)}')
