"""블라인드 판정 입력 화면 (로컬 전용, Python 표준 라이브러리만).

- 읽는 파일: <root>/RATING_CLIPS.md(영상 링크·정답·질문), <root>/report/rating_sheet.csv(G2), <root>/report_m1/rating_sheet_m1.csv(M1),
  <root>/RATING_FILES_1204.sha256(판정표 원본 해시 확인용).
- 대응표(rating_key*)는 열지 않는다(경로에 'rating_key'가 들어가면 거부). 모델 이름을 다루지 않는다. 집계 기능 없음.
- 쓰는 파일: 판정표의 숫자 6칸·메모 칸만. 저장 전 검증(행 수·앞 4열[clip·question·answer_label·answer] 불변·다른 행 불변) 후
  임시 파일 → 재검증 → 원자적 교체. 최초 저장 전에 판정표를 <root>/rating_web_data/backups/에 백업.
- 재개 위치: <root>/rating_web_data/state.json.  G2 80행이 모두 채워지기 전에는 M1 저장을 거부.
실행: python3 -I -B rating_server.py [--root <qa 폴더>] [--port 8790]   (127.0.0.1에만 바인딩)
"""
import argparse, csv, hashlib, io, json, os, re, shutil, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs

COLS = ['질문 준수(0-2)', '5항목 사실: 정답 수', '5항목 사실: 오답 수', '판단 불가 진술 수', '테니스 용어 사용 수', '테니스 용어 명백한 오용 수']
SHEETS = {'g2': ('G2', 'report/rating_sheet.csv', 80), 'm1': ('M1', 'report_m1/rating_sheet_m1.csv', 40)}
HEADER = ['clip', 'question', 'answer_label', 'answer'] + COLS + ['메모']
LOCK = threading.Lock()


def safe(p: Path) -> Path:
    if 'rating_key' in str(p): raise PermissionError('대응표 접근 금지')
    return p


def read_csv(p):
    b = safe(p).read_bytes()
    if not b.startswith(b'\xef\xbb\xbf'): raise ValueError(f'{p.name}: UTF-8 BOM 없음')
    rows = list(csv.reader(io.StringIO(b[3:].decode('utf-8'), newline='')))
    if rows[0] != HEADER: raise ValueError(f'{p.name}: 머리글이 예상과 다름')
    return rows, hashlib.sha256(b).hexdigest()


def dump_csv(rows):
    s = io.StringIO(); csv.writer(s, lineterminator='\r\n').writerows(rows); return b'\xef\xbb\xbf' + s.getvalue().encode('utf-8')


def complete(r): return all(r[i].strip() != '' for i in range(4, 10))


def parse_clips(root):
    t = (root / 'RATING_CLIPS.md').read_text(encoding='utf-8'); clips = {}
    for m in re.finditer(r'^## 클립 (\d+)\n(.*?)(?=^## )', t, re.S | re.M):
        body = m.group(2); link = re.search(r'\]\(([^)]+\.mp4)\)', body)
        gold = re.findall(r'^\| ([^|]+?) \| ([^|]+?) \|$', body, re.M)
        clips[m.group(1)] = {'video': (root / link.group(1)).resolve() if link else None, 'gold': [[k, v] for k, v in gold if k not in ('항목', '---')]}
    qs = dict(re.findall(r'^- \*\*(Q\d_\w+)\*\*: (.+)$', t, re.M))
    return clips, qs


class App:
    def __init__(self, root):
        self.root = Path(root).resolve(); self.data = self.root / 'rating_web_data'; self.data.mkdir(exist_ok=True); (self.data / 'backups').mkdir(exist_ok=True)
        self.clips, self.questions = parse_clips(self.root)
        self.base = {}   # 시작 시점의 앞 4열(답변 원문 포함) — 저장할 때마다 불변 확인
        for k, (_, rel, n) in SHEETS.items():
            rows, _ = read_csv(self.root / rel)
            if len(rows) - 1 != n: raise ValueError(f'{rel}: 행 수 {len(rows) - 1} ≠ {n}')
            self.base[k] = [r[:4] for r in rows]
        rec = {}
        sf = self.root / 'RATING_FILES_1204.sha256'
        if sf.exists():
            for line in sf.read_text().splitlines():
                h, name = line.split(None, 1)
                if 'rating_key' not in name: rec[name.strip()] = h
        self.recorded = rec; self.state_f = self.data / 'state.json'

    # --- 상태 ---
    def rows(self, k): return read_csv(self.root / SHEETS[k][1])[0]

    def progress(self):
        out = {}
        for k, (lab, _, n) in SHEETS.items():
            R = self.rows(k)[1:]; out[k] = {'label': lab, 'total': n, 'done': sum(complete(r) for r in R)}
        out['m1']['locked'] = out['g2']['done'] < out['g2']['total']; out['g2']['locked'] = False
        return out

    def get_pos(self, first_empty=False):
        p = self.progress()
        if self.state_f.exists() and not first_empty:
            s = json.loads(self.state_f.read_text())
            if s.get('sheet') in SHEETS and not p[s['sheet']]['locked']: return s
        for k in SHEETS:
            if p[k]['locked']: break
            R = self.rows(k)[1:]
            for i, r in enumerate(R):
                if not complete(r): return {'sheet': k, 'idx': i}
        return {'sheet': 'm1' if not p['m1']['locked'] else 'g2', 'idx': 0}

    def set_pos(self, k, i):
        tmp = self.state_f.with_suffix('.tmp'); tmp.write_text(json.dumps({'sheet': k, 'idx': i, 'at': time.strftime('%F %T')})); os.replace(tmp, self.state_f)

    def row(self, k, i):
        R = self.rows(k); n = len(R) - 1
        if not 0 <= i < n: raise ValueError('행 번호 범위 밖')
        r = R[i + 1]; c = self.clips.get(r[0], {})
        return {'sheet': k, 'idx': i, 'total': n, 'clip': r[0], 'question': r[1], 'question_text': self.questions.get(r[1], ''), 'label': r[2], 'answer': r[3],
                'values': r[4:10], 'memo': r[10], 'complete': complete(r), 'gold': c.get('gold', []), 'video': f'/video/{r[0]}' if c.get('video') else None,
                'progress': self.progress()}

    # --- 저장 ---
    def validate(self, vals, memo):
        if len(vals) != 6: raise ValueError('숫자 항목은 6개')
        v = []
        for name, x in zip(COLS, vals):
            x = str(x).strip()
            if not re.fullmatch(r'\d{1,2}', x): raise ValueError(f'{name}: 0 이상의 정수를 입력')
            v.append(int(x))
        if v[0] > 2: raise ValueError('질문 준수는 0·1·2만 허용')
        if v[1] > 5 or v[2] > 5 or v[1] + v[2] > 5: raise ValueError('5항목 사실: 정답 수 + 오답 수는 0–5')
        if any(x > 50 for x in v[3:]): raise ValueError('판단 불가·용어 수는 0–50')
        memo = re.sub(r'\s+', ' ', str(memo or '')).strip()
        if len(memo) > 300: raise ValueError('메모는 300자 이내')
        if memo[:1] in ('=', '+', '-', '@'): raise ValueError('메모는 = + - @ 로 시작할 수 없음(스프레드시트 수식 방지)')
        return [str(x) for x in v], memo

    def backup_once(self, k):
        rel = SHEETS[k][1]; p = self.root / rel; bf = self.data / 'backups' / (Path(rel).name + '.before_first_save.csv')
        if bf.exists(): return
        b = p.read_bytes(); h = hashlib.sha256(b).hexdigest(); rec = self.recorded.get(rel)
        if rec and rec != h: raise ValueError(f'{rel}: 최초 저장 전인데 기록된 원본 해시와 다름 — 저장 중단(수동 확인 필요)')
        shutil.copy2(p, bf); (self.data / 'backups' / (bf.name + '.sha256')).write_text(f'{h}  {bf.name}\n')

    def save(self, k, i, vals, memo, expect):
        with LOCK:
            if self.progress()[k]['locked']: raise ValueError('G2 80행을 모두 마친 뒤 M1을 저장할 수 있음')
            vals, memo = self.validate(vals, memo)
            p = self.root / SHEETS[k][1]; R, _ = read_csv(p)
            if [r[:4] for r in R] != self.base[k]: raise ValueError('판정표의 질문·답변 열이 바뀜 — 저장 중단')
            if not 0 <= i < len(R) - 1: raise ValueError('행 번호 범위 밖')
            r = R[i + 1]
            if [r[0], r[1], r[2]] != [expect.get('clip'), expect.get('question'), expect.get('label')]: raise ValueError('화면의 행과 파일의 행이 다름 — 새로고침')
            self.backup_once(k)
            new = [list(x) for x in R]; new[i + 1] = r[:4] + vals + [memo]
            b = dump_csv(new); tmp = p.with_name('.' + p.name + '.tmp')
            with open(tmp, 'wb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
            chk, _ = read_csv(tmp)
            ok = len(chk) == len(R) and [x[:4] for x in chk] == self.base[k] and all(chk[j] == R[j] for j in range(len(R)) if j != i + 1) and chk[i + 1] == new[i + 1]
            if not ok: tmp.unlink(); raise ValueError('저장 검증 실패 — 원본 유지')
            os.replace(tmp, p)
            with open(self.data / 'save_log.jsonl', 'a') as f: f.write(json.dumps({'at': time.strftime('%F %T'), 'sheet': k, 'idx': i, 'clip': r[0], 'question': r[1], 'label': r[2], 'values': vals, 'memo': memo}, ensure_ascii=False) + '\n')
            self.set_pos(k, i)
            return self.progress()


def make_handler(app):
    page = (Path(__file__).with_name('index.html')).read_bytes()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def send(self, code, body, ctype='application/json; charset=utf-8', extra=None):
            if isinstance(body, (dict, list)): body = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store')
            for kk, vv in (extra or {}).items(): self.send_header(kk, vv)
            self.end_headers(); self.wfile.write(body)

        def do_GET(self):
            u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
            try:
                if u.path == '/': return self.send(200, page, 'text/html; charset=utf-8')
                if u.path == '/api/start': return self.send(200, {'pos': app.get_pos(q.get('first_empty') == '1'), 'progress': app.progress()})
                if u.path == '/api/row':
                    k = q.get('sheet'); i = int(q.get('idx', '0'))
                    if k not in SHEETS: raise ValueError('표 이름 오류')
                    if app.progress()[k]['locked']: raise ValueError('G2를 모두 마친 뒤 M1을 열 수 있음')
                    app.set_pos(k, i); return self.send(200, app.row(k, i))
                m = re.fullmatch(r'/video/(\d+)', u.path)
                if m and m.group(1) in app.clips and app.clips[m.group(1)]['video']: return self.video(app.clips[m.group(1)]['video'])
                return self.send(404, {'error': '없음'})
            except Exception as e:
                return self.send(400, {'error': str(e)})

        def do_POST(self):
            try:
                n = int(self.headers.get('Content-Length', '0'))
                if n > 20000: raise ValueError('요청이 너무 큼')
                d = json.loads(self.rfile.read(n) or b'{}')
                if urlparse(self.path).path != '/api/save' or d.get('sheet') not in SHEETS: raise ValueError('잘못된 요청')
                return self.send(200, {'ok': True, 'progress': app.save(d['sheet'], int(d['idx']), d.get('values', []), d.get('memo', ''), d.get('expect', {}))})
            except Exception as e:
                return self.send(400, {'ok': False, 'error': str(e)})

        def video(self, p):
            size = p.stat().st_size; rng = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers.get('Range', '') or '')
            s, e = 0, size - 1
            if rng:
                if rng.group(1): s = int(rng.group(1)); e = int(rng.group(2)) if rng.group(2) else size - 1
                elif rng.group(2): s = max(0, size - int(rng.group(2)))
                e = min(e, size - 1)
                if s > e: return self.send(416, b'', 'text/plain', {'Content-Range': f'bytes */{size}'})
            with open(p, 'rb') as f: f.seek(s); body = f.read(e - s + 1)
            hdr = {'Accept-Ranges': 'bytes'}
            if rng: hdr['Content-Range'] = f'bytes {s}-{e}/{size}'
            return self.send(206 if rng else 200, body, 'video/mp4', hdr)
    return H


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--root', default=str(Path(__file__).resolve().parents[1])); ap.add_argument('--port', type=int, default=8790)
    a = ap.parse_args(); app = App(a.root)
    print(f'판정 화면: http://127.0.0.1:{a.port}/  (root={app.root})', flush=True)
    ThreadingHTTPServer(('127.0.0.1', a.port), make_handler(app)).serve_forever()
