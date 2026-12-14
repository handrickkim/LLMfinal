"""CPU mock check of the web service (no GPU, no model, no research video).
It starts infer_server in-process on 127.0.0.1 with the mock backend, uploads a synthetic 4-second video,
and checks the job pipeline (validate -> extract -> infer(MOCK) -> commentary -> done).
MOCK output is a fixed value: this is NOT a check of real VLM inference.
usage (from LLMfinal/): python tests/mock_web_check.py <scratch_dir>"""
import json, sys, tempfile, threading, time, urllib.error, urllib.request
from pathlib import Path
import cv2
import numpy as np
R = Path(__file__).resolve().parents[1]; WEB = R / 'project/inference-web-20261201'
sys.dont_write_bytecode = True; sys.path.insert(0, str(WEB))
work = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()).resolve(); work.mkdir(parents=True, exist_ok=True)
ok = True


def check(n, c, info=''):
    global ok; ok &= bool(c); print(('PASS ' if c else 'FAIL ') + n + ('' if c else f' - {info}'), flush=True)


vid = work / 'synthetic.mp4'
w = cv2.VideoWriter(str(vid), cv2.VideoWriter_fourcc(*'mp4v'), 30, (640, 360))
for i in range(120):
    f = np.full((360, 640, 3), (40, 120, 40), np.uint8); cv2.circle(f, (40 + 4 * i, 180), 10, (0, 255, 255), -1); w.write(f)
w.release()
import infer_server as I  # noqa: E402
I.CFG.update({'backend': 'mock', 'port': 0, 'jobs_dir': str(work / 'jobs'), 'max_upload_mb': 20, 'min_seconds': 1.0, 'max_seconds': 90.0}); (work / 'jobs').mkdir(exist_ok=True)
I.BACKEND = I.MockBackend(); I.init_stores(); srv = I.Server(('127.0.0.1', 0), I.H); I.H.log_message = lambda *a: None
threading.Thread(target=srv.serve_forever, daemon=True).start(); base = f'http://127.0.0.1:{srv.server_port}'


def req(path, data=None, headers=None):
    r = urllib.request.Request(base + path, data=data, headers=headers or {}, method='POST' if data is not None else 'GET')
    try:
        with urllib.request.urlopen(r, timeout=60) as x: return x.status, x.read()
    except urllib.error.HTTPError as e: return e.code, e.read()


st, b = req('/'); check('page 200', st == 200)
cfg = json.loads(req('/api/config')[1]); check('config API reports mock', cfg.get('mock') is True)
st, b = req('/api/jobs', vid.read_bytes(), {'Content-Type': 'application/octet-stream', 'X-Filename': 'synthetic.mp4'})
jid = json.loads(b).get('id'); check('upload accepted (202)', st == 202 and jid, b[:200])
j = {}
for _ in range(240):
    j = json.loads(req(f'/api/jobs/{jid}')[1])
    if j.get('step') in ('done', 'error'): break
    time.sleep(0.5)
check('job steps', [h['step'] for h in j.get('history', [])] == ['uploaded', 'validating', 'extracting', 'inferring', 'commentary', 'done'], str(j.get('history')) + str(j.get('error')))
st, b = req(f'/api/jobs/{jid}/result.json'); r = json.loads(b) if st == 200 else {}
check('result marked MOCK', r.get('mock') is True and 'MOCK' in (r.get('notice') or ''), str(r)[:300])
st, b = req(f'/api/jobs/{jid}/commentary.txt'); check('Korean commentary text produced (v2 P0)', st == 200 and len(b.decode('utf-8').strip()) > 0, b[:200])
srv.shutdown()
print('MOCK WEB OK (not real inference)' if ok else 'MOCK WEB FAILED'); sys.exit(0 if ok else 1)
