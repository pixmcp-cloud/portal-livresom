"""Capture the actual QA home for visual review. No external network or artifact storage."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import base64, json, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
day=max(r['data'] for r in json.loads((ROOT/'noticias.json').read_text(encoding='utf-8')))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        for w,h,name in [(390,844,'mobile'),(1440,900,'desktop')]:
            ctx=browser.new_context(viewport={'width':w,'height':h},timezone_id='America/Sao_Paulo',service_workers='block',device_scale_factor=1)
            page=ctx.new_page()
            page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(url+'/') else route.abort())
            page.goto(url+'/?dia='+day,wait_until='domcontentloaded')
            page.wait_for_function("document.documentElement.dataset.edReady==='1'",timeout=20000)
            page.locator('.card-fixado').first.wait_for(state='visible')
            page.locator('#news-grid > .pl-ad-feed').wait_for(state='visible')
            page.locator('.card-fixado img').evaluate_all("(els)=>Promise.all(els.map(e=>{e.loading='eager';return e.decode().catch(()=>{})}))")
            page.wait_for_timeout(500)
            print('BOUNDS '+name+' '+json.dumps(page.evaluate("""()=>Object.fromEntries(['.masthead-top','.logo-row','.main-nav','.pl-filters-compact','.pl-compact-controls','.pl-web-radio','.pl-news-bar','.card-fixado','.pl-ad-feed'].map(sel=>{const r=document.querySelector(sel).getBoundingClientRect();return [sel,{x:r.x,y:r.y,width:r.width,height:r.height}]}))""")),flush=True)
            bottom=page.locator('#news-grid > .pl-ad-feed').bounding_box()
            height=min(1800,max(h,int(bottom['y']+bottom['height']+10)))
            page.set_viewport_size({'width':w,'height':height})
            shot=page.screenshot(type='jpeg',quality=64)
            encoded=base64.b64encode(shot).decode()
            for i in range(0,len(encoded),3000):
                print(f'PLSHOT:{name}:{i//3000}:{encoded[i:i+3000]}',flush=True)
            print('PLSHOT_END:'+name+':'+str(len(encoded)),flush=True)
            ctx.close()
        browser.close()
finally:
    server.shutdown()
