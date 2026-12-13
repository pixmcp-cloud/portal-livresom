"""Full candidate home audit. Run in QA, not against production.
Uses actual checked-out articles, assets and MP3. No external traffic.
python tools/test_layout_integration.py
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import base64, json, os, re, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
ALPHA="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
records=json.loads((ROOT/'noticias.json').read_text(encoding='utf-8'))
catalog=json.loads((ROOT/'home-audio.json').read_text(encoding='utf-8'))
day=max(r['data'] for r in records)
edition=[r for r in records if r['data']==day]
assert len({r['slug'] for r in records})==len(records)
assert records[0]['slug']==ALPHA and records[0]['fixado'] is True
def audio_path(r):
    slug=r['slug']
    src=catalog.get(slug,{}).get('src','')
    if not src:
        html=(ROOT/'noticias'/f'{slug}.html').read_text(encoding='utf-8')
        src=re.search(r'<meta name="portal:audio" content="([^"]+)">',html).group(1)
    assert re.fullmatch(r'/audios/'+re.escape(slug)+r'(?:-v(?:[2-9]|[1-9][0-9]+))?\.mp3',src),slug
    p=ROOT/src.lstrip('/')
    assert p.is_file() and p.stat().st_size>0,src
    with p.open('rb') as f: header=f.read(3)
    assert header.startswith(b'ID3') or (header[0]==255 and header[1]&224==224),src
    return src
paths=[audio_path(r) for r in edition]
print('PASS real edition:',day,len(paths),'MP3 files present and valid headers',flush=True)
audio_path(records[0])
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
failures=[]
def check(name,condition):
    print(('PASS ' if condition else 'FAIL ')+name,flush=True)
    if not condition: failures.append(name)
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('PL_CHROMIUM') or shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        for w,h,name in [(390,844,'mobile'),(1440,900,'desktop'),(320,740,'narrow')]:
            ctx=browser.new_context(viewport={'width':w,'height':h},timezone_id='America/Sao_Paulo',service_workers='block')
            page=ctx.new_page()
            page.route('**/*',lambda route: route.continue_() if route.request.url.startswith(url+'/') else route.abort())
            page.add_init_script("""window.__qaPlayers=[];const Native=window.Audio;window.Audio=function(...a){const x=new Native(...a);window.__qaPlayers.push(x);return x};""")
            errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url+'/?dia='+day,wait_until='domcontentloaded')
            page.wait_for_function("document.documentElement.dataset.edReady==='1'",timeout=20000)
            page.locator('.card-fixado').first.wait_for(state='visible',timeout=20000)
            page.wait_for_timeout(500)
            check(name+' no horizontal overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            check(name+' logo bitmap loaded',page.locator('.masthead .logo img').first.evaluate('(e)=>e.complete&&e.naturalWidth>0&&e.src.includes("logo-quadrado.webp")'))
            check(name+' ticker in news heading',page.locator('.pl-news-bar #breaking-text').count()==1)
            check(name+' only one ticker',page.locator('#breaking-text').count()==1)
            check(name+' pin first',page.locator('#news-grid > .news-card').first.locator('a[href*="'+ALPHA+'"]').count()>0)
            check(name+' pin visible',page.locator('.card-fixado').first.is_visible())
            check(name+' one ad below pin',page.locator('#news-grid > .pl-ad-feed').count()==1 and page.locator('#news-grid > .pl-ad-feed').evaluate('(e)=>e.previousElementSibling?.classList.contains("card-fixado")'))
            check(name+' station identified and Instagram preserved',page.locator('.pl-radio-status').inner_text()=='Som Maior 100,7 FM' and page.locator('.pl-radio-instagram').get_attribute('href')=='https://www.instagram.com/portal.livresom/' and page.locator('#pl-radio-play').is_visible())
            check(name+' archive accessible',page.locator('#pl-date-toggle').is_visible())
            if name in ('mobile','desktop'):
                page.screenshot(path=f'/tmp/pl-{name}.jpg',type='jpeg',quality=65)
                print('SCREENSHOT '+name+' captured in runner',flush=True)
            page.locator('#pl-date-toggle').click()
            check(name+' date picker opens',page.locator('#ed-picker').is_visible())
            page.locator('#pl-date-toggle').click()
            page.locator('#pl-play-all').click()
            page.wait_for_function("window.__qaPlayers.some(a=>!a.paused&&a.readyState>=2)",timeout=15000)
            check(name+' actual first MP3 playing',page.evaluate("window.__qaPlayers.filter(a=>!a.paused).length===1"))
            page.locator('#pl-play-all').click()
            check(name+' pause',page.evaluate("window.__qaPlayers.every(a=>a.paused)"))
            page.locator('#pl-play-all').click()
            page.wait_for_function("window.__qaPlayers.some(a=>!a.paused&&a.readyState>=2)",timeout=15000)
            check(name+' resume',page.evaluate("window.__qaPlayers.filter(a=>!a.paused).length===1"))
            page.locator('#ed-prev').click()
            check(name+' archive cancels audio',page.evaluate("window.__qaPlayers.every(a=>a.paused)"))
            page.locator('.card-fixado').first.wait_for(state='visible')
            check(name+' pin survives archive',page.locator('.card-fixado').first.is_visible())
            # Use a checked-in MP3 as a deterministic fixture for the external stream.
            stream='https://cast2.youngtech.radio.br:8320/radio'
            page.route(stream,lambda route:route.fulfill(status=200,content_type='audio/mpeg',body=(ROOT/paths[0].lstrip('/')).read_bytes()))
            page.locator('#ed-next').click()
            page.locator('#pl-radio-play').click()
            page.wait_for_function("document.querySelector('#pl-radio-play').dataset.state==='playing'",timeout=15000)
            check(name+' radio plays without Instagram navigation',page.url.startswith(url+'/') and page.evaluate("window.__qaPlayers.filter(a=>!a.paused).length===1"))
            page.locator('#pl-radio-play').click()
            check(name+' radio stops',page.locator('#pl-radio-play').get_attribute('data-state')=='idle' and page.evaluate("window.__qaPlayers.every(a=>a.paused)"))
            page.locator('#pl-radio-play').click()
            page.wait_for_function("document.querySelector('#pl-radio-play').dataset.state==='playing'",timeout=15000)
            page.locator('#pl-play-all').click()
            page.wait_for_function("window.__qaPlayers.some(a=>!a.paused&&a.readyState>=2&&a.src.includes('/audios/'))",timeout=15000)
            check(name+' news takes over radio',page.locator('#pl-radio-play').get_attribute('data-state')=='idle' and page.evaluate("window.__qaPlayers.filter(a=>!a.paused).length===1"))
            page.locator('#pl-radio-play').click()
            page.wait_for_function("document.querySelector('#pl-radio-play').dataset.state==='playing'",timeout=15000)
            check(name+' radio takes over news',page.evaluate("window.__qaPlayers.filter(a=>!a.paused).length===1"))
            page.locator('#pl-radio-play').click()
            page.unroute(stream)
            page.route(stream,lambda route:route.abort())
            page.locator('#pl-radio-play').click()
            page.wait_for_function("document.querySelector('#pl-radio-play').dataset.state==='error'",timeout=20000)
            check(name+' failed signal provides official link',page.locator('#pl-radio-fallback').is_visible())
            check(name+' no JS exceptions',not errors)
            if errors: print('ERRORS',errors)
            ctx.close()
        browser.close()
finally:
    server.shutdown()
if failures: raise SystemExit('Failed: '+', '.join(failures))
print('PASS integration checks',flush=True)
