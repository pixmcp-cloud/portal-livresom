"""Repeatable local mobile/desktop performance laboratory; no external traffic."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from statistics import median
import json, shutil, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
rows=json.loads((ROOT/'noticias.json').read_text(encoding='utf-8'))
day=max(r['data'] for r in rows)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_port)
metrics=[]
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        for name,w,h,cpu,down,latency in [('mobile',390,844,2,800000,100),('desktop',1440,900,1,1250000,40)]:
            for n in range(3):
                ctx=browser.new_context(viewport={'width':w,'height':h},timezone_id='America/Sao_Paulo',service_workers='block',reduced_motion='reduce')
                ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
                page=ctx.new_page()
                cdp=ctx.new_cdp_session(page)
                cdp.send('Network.enable')
                cdp.send('Network.setCacheDisabled',{'cacheDisabled':True})
                cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':latency,'downloadThroughput':down,'uploadThroughput':down})
                cdp.send('Emulation.setCPUThrottlingRate',{'rate':cpu})
                requests=[]
                page.on('request',lambda r:requests.append(r.url))
                page.add_init_script("""window.__perf={lcp:null,cls:0};try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__perf.lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__perf.cls+=e.value}).observe({type:'layout-shift',buffered:true})}catch(e){}""")
                page.goto(base+'/?dia='+day,wait_until='domcontentloaded',timeout=45000)
                page.wait_for_function("document.documentElement.dataset.edReady==='1'",timeout=45000)
                page.locator('.card-fixado').first.wait_for(state='visible',timeout=15000)
                ready=page.evaluate('performance.now()')
                page.wait_for_timeout(4500)
                data=page.evaluate("""()=>{const e=performance.getEntriesByType('resource').filter(x=>x.name.startsWith(location.origin+'/'));return {lcp:window.__perf.lcp,cls:window.__perf.cls,resources:e.length,bytes:e.reduce((s,x)=>s+x.transferSize,0),catalogBytes:e.filter(x=>['/noticias.json','/noticias-feed.json'].includes(new URL(x.name).pathname)).reduce((s,x)=>s+x.transferSize,0),nodes:document.getElementsByTagName('*').length}}""")
                data.update(profile=name,run=n+1,ready=round(ready),catalogRequests=sum('/noticias.json' in u or '/noticias-feed.json' in u for u in requests))
                start=page.evaluate('performance.now()')
                page.locator('#city-select').select_option('gaivota')
                page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                data['filterLatencyProxy']=round(page.evaluate('performance.now()')-start)
                assert page.locator('.card-fixado').first.is_visible()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                metrics.append(data)
                print('METRIC',json.dumps(data),flush=True)
                ctx.close()
        browser.close()
finally:
    server.shutdown()
for name in ['mobile','desktop']:
    items=[x for x in metrics if x['profile']==name]
    keys=['ready','lcp','cls','resources','bytes','catalogBytes','catalogRequests','nodes','filterLatencyProxy']
    print('MEDIAN',name,json.dumps({k:median([x[k] for x in items if x[k] is not None]) if any(x[k] is not None for x in items) else None for k in keys}),flush=True)
print('PASS 6 controlled runs; LCP/CLS lab only, filter latency proxy is not field INP',flush=True)
