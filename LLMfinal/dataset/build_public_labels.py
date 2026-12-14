"""Build the public label files of LLMfinal/dataset from the research-server data (run once on the server, CPU).
Public rows keep only clip_id, match_id and the 5-field target (+ in_r1_train for B, + video_sha256 for val-B/test-B).
TennisVL text fields (commentary_en) and player-name fields are NOT copied. Server files are only read.
Usage: python build_public_labels.py <experiments_dir>"""
import hashlib, json, sys
from pathlib import Path
X = Path(sys.argv[1]); A = X / 'addl-research-20261201'; Q = X / 'tennisvl-qlora-20261128'; O = Path(__file__).resolve().parent
rd = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
r1 = {r['clip_id'] for r in rd(Q / 'data/train.jsonl')}
src = {'train_B_6442': A / 'B/data/train.jsonl', 'val_B_680': A / 'protocol/val_B.jsonl', 'test_B_380': A / 'protocol/sealed/test_B_labels.jsonl'}
vsha = {r['clip_id']: r['video_sha256'] for f in ('val_B_ids.jsonl', 'test_B_ids.jsonl') for r in rd(A / 'protocol' / f)}
man = {'source_files_sha256': {}, 'public_files_sha256': {}, 'rows': {}}
for name, p in src.items():
    rows = []
    for r in rd(p):
        o = {'clip_id': r['clip_id'], 'match_id': r['match_id'], 'target': r['target']}
        if name.startswith('train'): o['in_r1_train'] = r['clip_id'] in r1
        else: o['video_sha256'] = vsha[r['clip_id']]
        rows.append(o)
    out = O / f'{name}.jsonl'; out.write_text(''.join(json.dumps(o, ensure_ascii=False) + '\n' for o in rows), encoding='utf-8')
    man['source_files_sha256'][name] = sha(p); man['public_files_sha256'][name] = sha(out); man['rows'][name] = len(rows)
(O / 'MANIFEST.json').write_text(json.dumps(man, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(json.dumps(man['rows']))
