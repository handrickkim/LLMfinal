"""외부 공유용 가림본. 추론 없음: 새 작업(65d672915e40)과 343 MB 작업(5a6266c0e1e3)의 저장 결과를 브라우저 fetch 응답 대체로 다시 열고,
방송 영상·서버 경로·서버 영상 파일명을 불투명 상자로 덮어 캡처. 03 진행 화면은 내부 캡처에 PIL 로 배지 영역만 가린다."""
_WS = __import__('os').environ.get('TENNIS_WORKSPACE', '/path/to/workspace')  # public copy: was a server absolute path
import base64, json, sys, time, subprocess
from pathlib import Path
sys.path.insert(0, _WS + '/tennis-commentary/service-demo-tvl-20261128/browser_check')
from check_demo_browser import M, wait
O = Path(sys.argv[1]); IN, EX = O / 'screens', O / 'screens_external'; CLIP = sys.argv[2]
PJOB, MJOB, URL = '65d672915e40', '5a6266c0e1e3', 'http://127.0.0.1:8783/'
m = M(); m.cmd('WebDriver:NewSession', {'capabilities': {'alwaysMatch': {'acceptInsecureCerts': True}}})
m.cmd('WebDriver:SetWindowRect', {'width': 1440, 'height': 1000})
COVER = """document.querySelectorAll('.__cov').forEach(e=>e.remove());
const box=(el,label)=>{const r=el.getBoundingClientRect(); if(!r.width||!r.height) return; const d=document.createElement('div'); d.className='__cov';
 Object.assign(d.style,{position:'absolute',left:(r.left+scrollX)+'px',top:(r.top+scrollY)+'px',width:r.width+'px',height:r.height+'px',background:'#2b2b2b',color:'#ddd',
 zIndex:99999,display:'flex',alignItems:'center',justifyContent:'center',font:'600 15px sans-serif',borderRadius:'6px'}); d.textContent=label; document.body.append(d);};
document.querySelectorAll('video').forEach(v=>box(v,'방송 영상 영역 가림(권리 미확인)'));
const b=document.getElementById('backendBadge'); b.textContent='백엔드: 실제 모델 (B_s42_e2 epoch2 · 서버 경로 가림)';
document.querySelectorAll('#timeline details').forEach(d=>{d.open=false; d.style.display='none';});
document.querySelectorAll('#resultCard details').forEach(d=>{d.open=false; box(d,'처리 정보(서버 경로 포함) 가림');});
document.querySelectorAll('#libTable tr').forEach(tr=>{const c=tr.children[0]; if(c) box(c,'파일명 가림');});
return document.querySelectorAll('.__cov').length;"""
def shot(name, full=True, el=None):
    n = m.js(COVER); time.sleep(0.3)
    if el:
        eid = list(m.cmd('WebDriver:FindElement', {'using': 'css selector', 'value': el})['value'].values())[0]
        b = m.cmd('WebDriver:TakeScreenshot', {'id': eid})['value']
    else: b = m.cmd('WebDriver:TakeScreenshot', {'full': full})['value']
    (EX / name).write_bytes(base64.b64decode(b)); print('ext', name, 'covers', n, flush=True)
m.cmd('WebDriver:Navigate', {'url': URL}); wait(m, "return document.getElementById('backendBadge').textContent.includes('실제 모델');", 20)
badge = m.js("const r=document.getElementById('backendBadge').getBoundingClientRect(); return [r.left,r.top,r.right,r.bottom];")
shot('01_main.png', full=False)
eid = list(m.cmd('WebDriver:FindElement', {'using': 'css selector', 'value': '#fileInput'})['value'].values())[0]
m.cmd('WebDriver:ElementSendKeys', {'id': eid, 'text': CLIP}); time.sleep(1); shot('02_upload_selected.png', full=False)
# 저장 결과 재열람: POST /api/jobs 를 서버로 보내지 않고 기존 작업 ID 를 돌려준다(업로드·추론 없음)
m.js("""const of=window.fetch; window.__int=[]; window.fetch=function(u,o){ if(u==='/api/jobs' && o && o.method==='POST'){ window.__int.push(u);
 return Promise.resolve(new Response(JSON.stringify({id:'%s'}),{status:200,headers:{'Content-Type':'application/json'}})); } return of.apply(window, arguments); };""" % PJOB)
m.js("document.getElementById('uploadButton').click();")
wait(m, "return !document.getElementById('resultCard').hidden;", 20); time.sleep(1.5)
print('intercepted', m.js("return window.__int;"))
shot('04_result_full.png'); shot('05_result_card.png', el='#resultCard'); shot('07a_point_speech_download_ui.png', el='#resultCard .actions')
m.js("document.getElementById('tabMatch').click();"); wait(m, "return document.querySelectorAll('#libTable button').length;", 20)
m.js("""const of=window.fetch; window.fetch=function(u,o){ if(typeof u==='string' && /\\/api\\/library\\/[^/]+\\/analyze$/.test(u) && o && o.method==='POST'){
 return Promise.resolve(new Response(JSON.stringify({job:'%s'}),{status:200,headers:{'Content-Type':'application/json'}})); } return of.apply(window, arguments); };""" % MJOB)
m.js("[...document.querySelectorAll('#libTable button')].find(x=>/분석/.test(x.textContent)).click();")
wait(m, "return document.querySelectorAll('#timeline li').length;", 30); time.sleep(2)
shot('06_match_timeline_full.png'); shot('06b_match_timeline_panel.png', el='#timeline'); shot('07b_match_speech_download_ui.png', el='#paneMatch .actions')
m.cmd('WebDriver:DeleteSession')
# 03 진행 화면: 내부 캡처(뷰포트) 위 배지 영역만 덮는다
code = f"""
from PIL import Image, ImageDraw
import glob, os
for p in sorted(glob.glob('{IN}/03_progress_*.png')):
    im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); l,t,r,b = {badge}
    d.rounded_rectangle([l-2,t-2,r+2,b+2], 8, fill=(43,43,43)); im.save('{EX}/' + os.path.basename(p)); print('pil', os.path.basename(p))
"""
print(subprocess.run([_WS + '/tennis-vlm-env/bin/python', '-I', '-c', code], capture_output=True, text=True).stdout)
