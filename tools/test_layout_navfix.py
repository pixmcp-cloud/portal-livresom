"""Regression: explicit politics filter, clean home, archive and compact buttons."""
from pathlib import Path
from datetime import datetime
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json, shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
records=json.loads((ROOT/'noticias.json').read_text(encoding='utf-8'))
day=max(r['data'] for r in records)
edition=[r for r in records if r['data']==day]
pol=[r for r in edition if r['categoria'].lower()=='política' or r.get('categoria_key')=='politica' or r.get('data_cat')=='politica']
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(server.server_port)
def check(name,ok):
    assert ok,name
    print('PASS',name,flush=True)
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
        for w in (320,390,1440):
            ctx=browser.new_context(viewport={'width':w,'height':900},timezone_id='America/Sao_Paulo',service_workers='block')
            p=ctx.new_page()
            p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url+'/') else r.abort())
            p.clock.set_fixed_time(datetime.fromisoformat(day+'T12:00:00-03:00'))
            p.goto(url+'/?categoria=politica',wait_until='domcontentloaded')
            p.wait_for_function("document.documentElement.dataset.edReady==='1'")
            def count(n):
                msg=p.locator('#ed-count').text_content()
                return msg.startswith(str(n)+' notícias') if n else msg.startswith('Nenhuma notícia nesta edição')
            check(str(w)+' explicit politics filter',count(len(pol)))
            p.locator('[data-filter=todas]').click()
            check(str(w)+' home resets category and shows all '+str(len(edition)),count(len(edition)) and 'categoria=' not in p.url)
            check(str(w)+' next visible disabled on today',p.locator('#ed-next').is_visible() and p.locator('#ed-next').is_disabled())
            p.locator('#ed-prev').click()
            check(str(w)+' previous enables next',p.locator('#ed-next').is_enabled() and 'dia=' in p.url)
            p.locator('#ed-next').click()
            check(str(w)+' next returns to current edition',count(len(edition)) and p.locator('#ed-next').is_disabled())
            p.locator('[data-filter=politica]').click()
            for target in ('.masthead .logo','.pl-radio-instagram'):
                a=p.locator(target)
                check(str(w)+' Instagram link '+target,a.get_attribute('href')=='https://www.instagram.com/portal.livresom/' and a.is_visible())
            p.locator('[data-filter=todas]').click()
            check(str(w)+' Início still resets politics',count(len(edition)) and 'categoria=' not in p.url)
            p.locator('[data-filter=politica]').click()
            p.locator('#city-select').select_option('todas')
            # Force change even if the selection is already Todas.
            p.locator('#city-select').dispatch_event('change')
            check(str(w)+' city filter clears retained politics',count(len(edition)) and 'categoria=' not in p.url)
            check(str(w)+' compact controls fit',p.evaluate('document.documentElement.scrollWidth<=innerWidth') and p.locator('#ed-prev').bounding_box()['width']<p.locator('#pl-play-all').bounding_box()['width'])
            p.locator('.card-fixado').first.wait_for(state='visible')
            p.wait_for_function("document.querySelector('.pl-ad-feed')?.previousElementSibling?.classList.contains('card-fixado')")
            check(str(w)+' pin and one ad preserved',p.locator('#news-grid > .pl-ad-feed').count()==1)
            # Test actual click navigation without accessing Instagram externally.
            p.route('https://www.instagram.com/portal.livresom/',lambda r:r.fulfill(status=200,content_type='text/html',body='<title>Instagram test fixture</title>'))
            for target in ('.masthead .logo','.pl-radio-instagram'):
                p.locator(target).click()
                p.wait_for_url('https://www.instagram.com/portal.livresom/')
                check(str(w)+' click reaches official profile '+target,p.title()=='Instagram test fixture')
                p.goto(url+'/',wait_until='domcontentloaded')
                p.wait_for_function("document.documentElement.dataset.edReady==='1'")
            ctx.close()
        browser.close()
finally:
    server.shutdown()
