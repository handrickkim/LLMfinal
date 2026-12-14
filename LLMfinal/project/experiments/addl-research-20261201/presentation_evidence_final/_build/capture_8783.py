"""[실행 기록 그대로 보존: 6단계 fetch shim 의 this 오류로 343 MB 열람 실패 → capture_match_8783.py 로 재실행]
8783 실제 서비스 화면 캡처(Firefox headless + Marionette, 표준 라이브러리). 실제 추론 1회 + 343 MB 저장 결과 열람."""
_WS = __import__('os').environ.get('TENNIS_WORKSPACE', '/path/to/workspace')  # public copy: was a server absolute path
import base64, json, sys, time
from pathlib import Path
sys.path.insert(0, _WS + '/tennis-commentary/service-demo-tvl-20261128/browser_check')
from check_demo_browser import M, wait
O = Path(sys.argv[1]); IN, EX = O / 'screens', O / 'screens_external'
CLIP = sys.argv[2]; MATCH_JOB = '5a6266c0e1e3'; URL = 'http://127.0.0.1:8783/'
log = {'events': []}; ev = lambda k, **v: (log['events'].append({'t': round(time.time(), 2), 'k': k, **v}), print(k, v, flush=True))
m = M(); m.cmd('WebDriver:NewSession', {'capabilities': {'alwaysMatch': {'acceptInsecureCerts': True}}})
m.cmd('WebDriver:SetWindowRect', {'width': 1440, 'height': 1000})
MASK = """(()=>{const on=arguments[0];let s=document.getElementById('__mask');
 if(on){if(!s){s=document.createElement('style');s.id='__mask';document.head.append(s);}
  s.textContent='video{filter:brightness(0)!important;} details{display:none!important;} #libTable td:first-child{color:transparent!important;text-shadow:0 0 8px #888;}';
  const b=document.getElementById('backendBadge'); if(!b.dataset.orig){b.dataset.orig=b.textContent;} b.textContent='백엔드: 실제 모델 (B_s42_e2 epoch2 · 서버 경로 가림)';
  document.querySelectorAll('video').forEach(v=>{v.dataset.ph=1;});
 } else { if(s) s.remove(); const b=document.getElementById('backendBadge'); if(b.dataset.orig){b.textContent=b.dataset.orig; delete b.dataset.orig;} }})();"""
def snap(name, full=True, el=None):
    for on, d in ((False, IN), (True, EX)):
        m.js(MASK, [on]); time.sleep(0.2)
        p = {'full': full}
        if el: p = {'id': m.cmd('WebDriver:FindElement', {'using': 'css selector', 'value': el})['value']['element-6066-11e4-a6ae-4b9d-c09d-4a9d6e3e1f2a'] if False else None}
        if el:
            e = m.cmd('WebDriver:FindElement', {'using': 'css selector', 'value': el})['value']; eid = list(e.values())[0]
            b = m.cmd('WebDriver:TakeScreenshot', {'id': eid})['value']
        else:
            b = m.cmd('WebDriver:TakeScreenshot', {'full': full})['value']
        (d / name).write_bytes(base64.b64decode(b))
    m.js(MASK, [False]); ev('shot', name=name)

# 1. 메인
m.cmd('WebDriver:Navigate', {'url': URL})
badge = wait(m, "const t=document.getElementById('backendBadge').textContent; return t.includes('실제 모델')? t : null;", 20)
ev('main', badge_has_real=bool(badge), mock='MOCK' in (badge or ''))
log['speech'] = m.js("return {api: 'speechSynthesis' in window, voices: (window.speechSynthesis? speechSynthesis.getVoices().length : -1)};")
snap('01_main.png', full=False)
# 2. 업로드(파일 선택)
fi = m.cmd('WebDriver:FindElement', {'using': 'css selector', 'value': '#fileInput'})['value']; fid = list(fi.values())[0]
m.cmd('WebDriver:ElementSendKeys', {'id': fid, 'text': CLIP}); time.sleep(1)
ev('file_selected', name=m.js("const f=document.getElementById('fileInput').files[0]; return f? f.name+' '+f.size : null;"))
snap('02_upload_selected.png', full=False)
# 3. 분석 진행
t0 = time.time(); m.js("document.getElementById('uploadButton').click();"); ev('upload_clicked')
seen, shots = [], 0
while time.time() - t0 < 400:
    st = m.js("return document.getElementById('status').textContent;")
    if st and st not in seen:
        seen.append(st); ev('status', text=st, s=round(time.time() - t0, 2))
        if 'done' not in st and '완료' not in st and shots < 3: shots += 1; snap(f'03_progress_{shots}.png', full=False)
    if not m.js("return document.getElementById('resultCard').hidden;"): break
    time.sleep(0.25)
t1 = time.time(); log['ui_wall_seconds'] = round(t1 - t0, 2); ev('result_visible', s=log['ui_wall_seconds'])
time.sleep(1.5)
log['job_id'] = m.js("return document.getElementById('dlJson').getAttribute('href').split('/')[3];")
log['steps_list'] = m.js("return [...document.querySelectorAll('#steps li')].map(x=>x.textContent);")
log['info_table'] = m.js("return [...document.querySelectorAll('#infoTable tr')].map(r=>[r.children[0].textContent,r.children[1].textContent]);")
log['commentary_ui'] = m.js("return document.getElementById('commentary').textContent;")
log['mock_banner_hidden'] = m.js("return document.getElementById('mockBanner').hidden;")
snap('04_result_full.png', full=True)
snap('05_result_card.png', el='#resultCard')
snap('07a_point_speech_download_ui.png', el='#resultCard .actions')
# 음성: 버튼 클릭 후 speaking 상태만 기록(실제 소리 확인 불가)
m.js("document.getElementById('speakPoint').click();"); time.sleep(1)
log['speech_after_click'] = m.js("return window.speechSynthesis? {speaking: speechSynthesis.speaking, pending: speechSynthesis.pending, voices: speechSynthesis.getVoices().length} : null;")
ev('speech', **(log['speech_after_click'] or {}))
# 6. 343 MB 저장 결과 열람: 서버 재분석 없이 기존 job 을 화면에 연다
m.js("document.getElementById('tabMatch').click();")
wait(m, "return document.querySelectorAll('#libTable button').length;", 20)
m.js("""const of=window.fetch; window.__opened=[]; window.fetch=function(u,o){ if(typeof u==='string' && /\\/api\\/library\\/[^/]+\\/analyze$/.test(u) && o && o.method==='POST'){ window.__opened.push(u);
  return Promise.resolve(new Response(JSON.stringify({job: arguments[2] || '%s'}), {status:200, headers:{'Content-Type':'application/json'}})); } return of.apply(this, arguments); };""" % MATCH_JOB)
btn = m.js("const b=[...document.querySelectorAll('#libTable button')].find(x=>/분석/.test(x.textContent)); if(b){b.click(); return b.textContent;} return null;")
ev('saved_match_open', via=btn)
ok = wait(m, "return document.querySelectorAll('#timeline li').length;", 30)
time.sleep(2)
log['match'] = m.js("return {status: document.getElementById('matchStatus').textContent, items: document.querySelectorAll('#timeline li').length, rule: document.getElementById('ruleInfo').textContent, intercepted: window.__opened, dl: document.getElementById('dlTimeline').getAttribute('href'), mock_hidden: document.getElementById('matchMock').hidden};")
ev('match', **{k: v for k, v in log['match'].items() if k != 'rule'})
snap('06_match_timeline_full.png', full=True)
snap('06b_match_timeline_panel.png', el='#timeline')
snap('07b_match_speech_download_ui.png', el='#paneMatch .actions')
m.cmd('WebDriver:DeleteSession')
(O / '_build/capture_log.json').write_text(json.dumps(log, ensure_ascii=False, indent=1))
