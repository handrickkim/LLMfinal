"""Check the submission READMEs and docs (CPU): every relative Markdown link resolves, and every repository
path used in a README command block exists. External URLs are listed, not fetched.
usage (from LLMfinal/): python tests/check_docs.py"""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; ROOT = R.parent
DOCS = [ROOT / 'README.md', R / 'README.md', R / 'README.ko.md', R / 'SUBMISSION_INVENTORY.md', R / 'presentation/ERRATA.md',
        R / 'reproduce/README.md', *sorted((R / 'docs').rglob('*.md')), R / 'dataset/README.md']
bad, ext, n = [], set(), 0
for d in DOCS:
    if not d.exists():
        bad.append(f'missing doc {d.relative_to(ROOT)}'); continue
    t = d.read_text(encoding='utf-8')
    for m in re.finditer(r'\]\(([^)\s]+)\)', t):
        u = m.group(1); n += 1
        if re.match(r'https?://|mailto:', u): ext.add(u); continue
        p = u.split('#')[0]
        if p and not (d.parent / p).exists():
            bad.append(f'{d.relative_to(ROOT)}: broken link {u}')
    if d.name == 'README.md' and d.parent in (ROOT, R / 'reproduce'):
        for block in re.findall(r'```bash\n(.*?)```', t, re.S):
            for p in re.findall(r'(?<![\w/])((?:project|tests|reproduce|dataset|results)/[\w./-]+\.(?:py|sh|jsonl|json))(?![\w])', block):
                base = R if d.parent == ROOT or d.parent == R / 'reproduce' else d.parent
                if not (base / p).exists():
                    bad.append(f'{d.relative_to(ROOT)}: command path not found {p}')
for b in bad:
    print('FAIL', b)
print(f'{n} links checked, {len(ext)} external URLs (not fetched), {len(bad)} problems')
sys.exit(1 if bad else 0)
