"""Only the remaining historical cases and Politics; no repeat of main browser suite."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json, re, shutil, unicodedata
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'noticias.json').read_text(encoding='utf-8'))
by={r['slug']:r for r in rows}
source=(root/'tools/test_municipios_qa.cjs').read_text()
cases=json.loads(re.search(r'for\(const \[slug,key\] of (\[\[.*?\]\])\)assert',source).group(1))
assert len(cases)==12
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_port)
def ck(msg,ok):
    assert ok,msg
    print('PASS',msg,flush=True)
def visible(page):
    return page.evaluate("""()=>[...document.querySelectorAll('.headline,#news-grid .news-card,#escolas .news-card')].filter(e=>!e.closest('.hidden')&&e.getClientRects().length&&!e.classList.contains('card-fixado')).map(e=>{let a=e.querySelector('h1 a,h3 a');return a?new URL(a.href).pathname.split('/').pop().replace(/\\.html$/,''):null}).filter(Boolean)""")
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        ctx=b.new_context(viewport={'width':390,'height':844},timezone_id='America/Sao_Paulo',service_workers='block')
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
        p=ctx.new_page(); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(base+'/?dia='+max(r['data'] for r in rows),wait_until='domcontentloaded')
        p.wait_for_function("document.documentElement.dataset.edReady==='1'",timeout=20000)
        p.locator('.card-fixado').first.wait_for(state='visible')
        for slug,key in cases:
            d=by[slug]['data']
            p.locator('#ed-picker').evaluate('(e,d)=>{e.value=d;e.dispatchEvent(new Event("change",{bubbles:true}))}',d)
            p.locator('#city-select').select_option(key)
            ck(f'histórico {d} {key} {slug}',visible(p).count(slug)==1)
        def politics(r):
            name=''.join(c for c in unicodedata.normalize('NFD',str(r.get('categoria',''))) if not unicodedata.combining(c)).strip().lower()
            return r.get('categoria_key')=='politica' or r.get('data_cat')=='politica' or name=='politica'
        d=max(r['data'] for r in rows if politics(r))
        p.goto(base+'/?dia='+d+'&categoria=politica',wait_until='domcontentloaded')
        p.wait_for_function("document.documentElement.dataset.edReady==='1'",timeout=20000)
        p.locator('.card-fixado').first.wait_for(state='visible')
        exp=[r['slug'] for r in rows if r['data']==d and politics(r) and not r.get('fixado')]
        ck('Política preservada em edição com notícias',bool(exp) and sorted(visible(p))==sorted(exp))
        ck('sem exceções JS nos casos históricos',not errors)
        ctx.close()
        ctx=b.new_context(java_script_enabled=False,service_workers='block')
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
        p=ctx.new_page();p.goto(base+'/',wait_until='domcontentloaded')
        links=p.locator('a[href*="noticias/"]').evaluate_all('(a)=>[...new Set(a.map(x=>new URL(x.href).pathname))]')
        ck('home HTML rastreável sem JS',len(links)>=40)
        print('INFO home links diretos estáticos:',len(links),flush=True)
        ctx.close();b.close()
finally:
    server.shutdown()
print('PASS historical browser checks: 15',flush=True)
