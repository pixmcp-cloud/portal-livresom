"""A04 candidate tests: source projection, atomic editorial generation, browser request sharing and fallback."""
from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json, shutil, sys, hashlib, subprocess
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from editorial_municipal import feed_projection, write_feed
full=json.loads((ROOT/'noticias.json').read_text(encoding='utf-8'))
light=json.loads((ROOT/'noticias-feed.json').read_text(encoding='utf-8'))
assert light==feed_projection(full) and len(light)==len(full)==183
assert all('corpo' not in r for r in light)
print('PASS projection preserves all other fields, 183 records',flush=True)
with TemporaryDirectory() as d:
    p=Path(d)
    write_feed(p,full)
    before=(p/'noticias-feed.json').read_bytes()
    write_feed(p,full)
    assert before==(p/'noticias-feed.json').read_bytes()
    changed=[dict(r) for r in full];changed[1]['titulo']+=' QA fixture'
    write_feed(p,changed)
    assert json.loads((p/'noticias-feed.json').read_text())==feed_projection(changed)
    write_feed(p,full)
    assert before==(p/'noticias-feed.json').read_bytes()
    print('PASS atomic projection refresh/idempotence',flush=True)
subprocess.run([sys.executable,'tools/editorial_municipal.py','--check'],cwd=ROOT,check=True)
print('PASS combined official guard',flush=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_port)
day=max(r['data'] for r in full)
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        for fail_light in [False,True]:
            ctx=b.new_context(viewport={'width':390,'height':844},timezone_id='America/Sao_Paulo',service_workers='block')
            ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
            if fail_light:ctx.route('**/noticias-feed.json',lambda r:r.fulfill(status=503,body='unavailable'))
            p=ctx.new_page();req=[];errors=[]
            p.on('request',lambda r:req.append(r.url))
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto(base+'/?dia='+day,wait_until='domcontentloaded')
            p.wait_for_function("document.documentElement.dataset.edReady==='1'",timeout=20000)
            p.locator('.card-fixado').first.wait_for(state='visible')
            p.wait_for_timeout(3500)
            p.locator('#pl-busca-input').fill('salvetti atacadista')
            p.locator('#pl-busca-form').evaluate('f=>f.requestSubmit()')
            p.locator('#pl-busca-grade h3 a[href="/salvetti-gaivota.html"]').wait_for(timeout=15000)
            p.locator('#pl-busca-limpar').click()
            assert p.locator('.card-fixado').first.is_visible() and not errors
            assert sum(u.endswith('/noticias-feed.json') for u in req)==1
            assert sum(u.endswith('/noticias.json') for u in req)==int(fail_light)
            print('PASS shared home catalog and search; fallback='+str(fail_light),flush=True)
            ctx.close()
        b.close()
finally:
    server.shutdown()
print('PASS A04 targeted checks',flush=True)
