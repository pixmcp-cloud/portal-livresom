from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json, shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
day=max(r['data'] for r in json.loads((root/'noticias.json').read_text()))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_port)
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        for w,h in [(390,844),(1440,900)]:
            c=b.new_context(viewport={'width':w,'height':h},timezone_id='America/Sao_Paulo',service_workers='block')
            c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
            p=c.new_page()
            p.add_init_script("""window.shifts=[];new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.shifts.push({t:Math.round(e.startTime),v:e.value,ready:document.documentElement.dataset.edReady,sources:e.sources.map(s=>({node:s.node?.tagName,id:s.node?.id,cls:typeof s.node?.className==='string'?s.node.className:'',before:[s.previousRect.x,s.previousRect.y,s.previousRect.width,s.previousRect.height],after:[s.currentRect.x,s.currentRect.y,s.currentRect.width,s.currentRect.height]}))})}).observe({type:'layout-shift',buffered:true})""")
            cd=c.new_cdp_session(p)
            cd.send('Network.enable');cd.send('Network.setCacheDisabled',{'cacheDisabled':True})
            cd.send('Network.emulateNetworkConditions',{'offline':False,'latency':100,'downloadThroughput':800000,'uploadThroughput':800000})
            cd.send('Emulation.setCPUThrottlingRate',{'rate':2})
            p.goto(base+'/?dia='+day,wait_until='domcontentloaded')
            p.wait_for_function("document.documentElement.dataset.edReady==='1'",timeout=45000)
            p.wait_for_timeout(4500)
            print('SHIFTS',w,json.dumps(p.evaluate('window.shifts')),flush=True)
            print('LAYOUT',w,json.dumps(p.evaluate("""()=>Object.fromEntries(['.masthead','.logo img','.breaking','#home-content','.content','#news-grid','.card-fixado','.footer'].map(s=>{const e=document.querySelector(s),r=e?.getBoundingClientRect();return [s,r?[r.x,r.y,r.width,r.height]:null]}))""")),flush=True)
            c.close()
        b.close()
finally:
    server.shutdown()
