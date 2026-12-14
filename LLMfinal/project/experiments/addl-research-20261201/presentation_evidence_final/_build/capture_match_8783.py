"""[343 MB 저장 결과 열람만 재실행] [실행 기록 그대로 보존: 6단계 fetch shim 의 this 오류로 343 MB 열람 실패 → capture_match_8783.py 로 재실행]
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

m.cmd('WebDriver:Navigate', {'url': URL}); wait(m, "return document.getElementById('backendBadge').textContent.includes('실제 모델');", 20)
# 6. 343 MB 저장 결과 열람: 서버 재분석 없이 기존 job 을 화면에 연다
m.js("document.getElementById('tabMatch').click();")
wait(m, "return document.querySelectorAll('#libTable button').length;", 20)
m.js("""const of=window.fetch; window.__opened=[]; window.fetch=function(u,o){ if(typeof u==='string' && /\\/api\\/library\\/[^/]+\\/analyze$/.test(u) && o && o.method==='POST'){ window.__opened.push(u);
  return Promise.resolve(new Response(JSON.stringify({job: arguments[2] || '%s'}), {status:200, headers:{'Content-Type':'application/json'}})); } return of.apply(window, arguments); };""" % MATCH_JOB)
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
(O / '_build/capture_log_match.json').write_text(json.dumps(log, ensure_ascii=False, indent=1))
