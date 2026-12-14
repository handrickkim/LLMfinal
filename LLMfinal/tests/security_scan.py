"""Deep privacy/credential scan (CPU). Walks the given directories (default: the repository root) and opens
ZIP-format files (zip, xlsx, docx, pptx, nested) and tar files. Reports server account/paths, IP addresses other
than localhost, e-mail addresses, credential-like strings and personal Windows/home paths.
usage: python tests/security_scan.py [DIR_OR_TAR ...]
Known and approved: the presentation title slide shows the author's name and student ID (author decision)."""
import io, re, sys, tarfile, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ACC = '2022' + '1279'   # split so this file does not match itself
PAT = {
    'server account/path': re.compile(rb'/(?:data|home)/' + ACC.encode() + rb'|' + ACC.encode()),
    'ip address': re.compile(rb'(?<![\d.])(?!127\.0\.0\.1)(?:\d{1,3}\.){3}\d{1,3}(?!\d|\.\d)'),
    'e-mail': re.compile(rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}'),
    'credential': re.compile(rb'(?:ghp_|gho_|github_pat_|hf_[A-Za-z0-9]{20}|sk-[A-Za-z0-9]{20}|AIza[0-9A-Za-z_-]{30}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY)'),
    'personal path': re.compile(rb'[A-Za-z]:(?:\\\\|\\|/)+Users(?:\\\\|\\|/)+(?!<user>)[A-Za-z0-9._-]+|/Users/[A-Za-z0-9._-]+'),
}
IGNORE_IP = re.compile(rb'^(?:\d+\.\d+\.\d+\.\d+)$')   # version-like strings are checked below
hits = []


def version_like(b, m):
    s = m.group(0).decode()
    parts = [int(x) for x in s.split('.')]
    ctx = b[max(0, m.start() - 12):m.start()].lower()
    return any(p > 255 for p in parts) or b'==' in ctx or b'version' in ctx or b'-' in b[m.start() - 1:m.start()] or parts[0] in (0, 1, 2, 3, 4, 5) and parts[1] < 60


def scan(name, b, approved_pptx=False):
    if b[:4] == b'PK\x03\x04':
        try:
            z = zipfile.ZipFile(io.BytesIO(b))
            for i in z.infolist():
                scan(f'{name}!{i.filename}', z.read(i), approved_pptx or name.endswith('.pptx'))
            return
        except zipfile.BadZipFile:
            pass
    media = re.search(r'\.(png|jpe?g|gif|mp4|mov|webm|avi|wav|mp3|emf|wmf|ttf|otf|ico|pdf|npy|npz|pt|safetensors)$', name.lower())
    for k, rx in PAT.items():
        if media and k in ('ip address', 'e-mail'):
            continue   # random bytes in compressed media produce false matches; paths/credentials are still checked
        for m in rx.finditer(b):
            if k == 'ip address' and version_like(b, m):
                continue
            if k == 'e-mail' and re.search(rb'@(?:\d|example\.|users\.noreply|[a-z0-9-]+\.(?:png|jpg|js|css)$)', m.group(0)):
                continue
            if k == 'server account/path' and approved_pptx and b'/data/' not in m.group(0) and b'/home/' not in m.group(0):
                hits.append(('approved', 'student ID on presentation slide', name)); continue
            hits.append(('FAIL', k, f'{name}: {m.group(0)[:60]!r}'))


def walk(target):
    t = Path(target)
    if t.is_file() and '.tar' in t.name:
        with tarfile.open(t) as tf:
            for m in tf:
                if m.isfile():
                    scan(f'{t.name}!{m.name}', tf.extractfile(m).read())
        return
    if t.is_file():
        scan(t.name, t.read_bytes()); return
    for p in sorted(t.rglob('*')):
        if '.git' in p.parts or not p.is_file() or p.name == 'security_scan.py':
            continue
        scan(str(p.relative_to(t)), p.read_bytes())


for tg in (sys.argv[1:] or [ROOT]):
    walk(tg)
fails = [h for h in hits if h[0] == 'FAIL']
for h in sorted(set(hits))[:60]:
    print(*h)
print(f'{len(fails)} findings, {len([h for h in hits if h[0] == "approved"])} approved (student ID on slides)')
sys.exit(1 if fails else 0)
