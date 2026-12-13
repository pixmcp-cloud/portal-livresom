"""Targeted A03.2/A05.2 tests against the actual checkout; offline browser routes."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json, re, shutil, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
records=json.loads((ROOT/'noticias.json').read_text(encoding='utf-8'))
cities=json.loads((ROOT/'cidades.json').read_text(encoding='utf-8'))['cidades']
alpha='telemensagem-alpha-homenagem-ao-vivo-criancas-amesc'
natal='natal-sombrio-gaivota-cdl-horario-comercio-programacao-domingo'
day=max(r['data'] for r in records)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_port)
passed=0
def ck(name,ok):
    global passed
    if not ok: raise AssertionError(name)
    passed+=1
    print('PASS',name,flush=True)
def date(page,d):
    page.locator('#ed-picker').evaluate('(e,d)=>{e.value=d;e.dispatchEvent(new Event("change",{bubbles:true}))}',d)
def cards(page):
    return page.evaluate("""()=>[...document.querySelectorAll('.headline,#news-grid .news-card,#escolas .news-card')].filter(e=>!e.closest('.hidden')&&e.getClientRects().length&&!e.classList.contains('card-fixado')).map(e=>{let a=e.querySelector('h1 a,h3 a');return a?new URL(a.href).pathname.split('/').pop().replace(/\\.html$/,''):null}).filter(Boolean)""")
def route(r):
    if r.request.url.startswith(base+'/'): r.continue_()
    else: r.abort()
try:
    with sync_playwright() as pw:
        chrome=os.environ.get('PL_CHROMIUM') or shutil.which('google-chrome') or shutil.which('chromium')
        browser=pw.chromium.launch(executable_path=chrome,headless=True,args=['--no-sandbox'])
        for width,height in [(390,844),(1440,900),(320,740)]:
            ctx=browser.new_context(viewport={'width':width,'height':height},timezone_id='America/Sao_Paulo',service_workers='block')
            ctx.route('**/*',route)
            page=ctx.new_page()
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.add_init_script("""window.__qaPlayers=[];const Native=window.Audio;window.Audio=function(...a){const x=new Native(...a);window.__qaPlayers.push(x);return x};""")
            page.goto(base+'/?dia='+day,wait_until='domcontentloaded')
            page.wait_for_function("document.documentElement.dataset.edReady==='1'",timeout=20000)
            page.locator('.card-fixado').first.wait_for(state='visible')
            for key in (['sombrio','gaivota'] if width!=390 else [c['slug'] for c in cities]):
                page.locator('#city-select').select_option(key)
                page.wait_for_timeout(100)
                expected=page.evaluate("([rows,key,d])=>rows.filter(r=>r.data===d&&PortalMunicipios.belongs(r,key)&&!r.fixado).map(r=>r.slug)",[records,key,day])
                actual=cards(page)
                ck(f'{width} filtro {key} edição {day}',sorted(actual)==sorted(expected))
                ck(f'{width} Alpha fixada {key}',page.locator('.card-fixado').first.is_visible() and page.locator('#news-grid > .news-card').first.locator('a[href*="'+alpha+'"]').count()>0)
            page.locator('#city-select').select_option('gaivota')
            ck(f'{width} Natal multimunicipal Gaivota',natal in cards(page))
            page.locator('#pl-play-all').click()
            page.wait_for_function("window.__qaPlayers.some(a=>!a.paused&&a.readyState>=2&&a.src.includes('/audios/'))",timeout=15000)
            ck(f'{width} MP3 real filtro Gaivota',page.evaluate("window.__qaPlayers.filter(a=>!a.paused).length===1"))
            page.locator('#city-select').select_option('sombrio')
            ck(f'{width} troca município cancela áudio',page.evaluate("window.__qaPlayers.every(a=>a.paused)"))
            ck(f'{width} Natal multimunicipal Sombrio',natal in cards(page))
            date(page,'2026-12-12')
            page.locator('#city-select').select_option('gaivota')
            expected=page.evaluate("rows=>rows.filter(r=>r.data==='2026-12-12'&&PortalMunicipios.belongs(r,'gaivota')&&!r.fixado).map(r=>r.slug)",records)
            ck(f'{width} arquivo e aliases',sorted(cards(page))==sorted(expected))
            page.locator('#pl-busca-input').fill('salvetti atacadista')
            page.locator('#pl-busca-form').evaluate('f=>f.requestSubmit()')
            page.locator('#pl-busca-grade h3 a[href="/salvetti-gaivota.html"]').wait_for(timeout=15000)
            ck(f'{width} busca canonical Salvetti',page.locator('#pl-busca-grade h3 a[href="/salvetti-gaivota.html"]').count()==1)
            page.locator('#pl-busca-limpar').click()
            ck(f'{width} Alpha após limpar busca',page.locator('.card-fixado').first.is_visible())
            ck(f'{width} sem overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            ck(f'{width} sem exceções JS',not errors)
            ctx.close()
        # Validate actual city pages without JS, all archives and canonical links.
        ctx=browser.new_context(java_script_enabled=False,viewport={'width':390,'height':844},service_workers='block')
        ctx.route('**/*',route)
        page=ctx.new_page()
        for c in cities:
            key=c['slug']; res=page.goto(base+'/cidades/'+key+'.html',wait_until='domcontentloaded')
            ck('SEO HTML sem JS '+key,res.status==200 and page.locator('h1').count()==1 and page.locator('link[rel=canonical]').get_attribute('href')=='https://portal.livresom.com/cidades/'+key+'.html')
            ck('SEO política indexação '+key,('noindex' in page.locator('meta[name=robots]').get_attribute('content'))==(key=='ermo'))
            ck('SEO links sem JS '+key,(page.locator('main li a').count()>0)==(key!='ermo'))
        ctx.close()
        # Existing city page in JS mode: direct links and alias recovery.
        ctx=browser.new_context(viewport={'width':390,'height':844},service_workers='block')
        ctx.route('**/*',route)
        page=ctx.new_page()
        page.goto(base+'/cidades.html?cidade=gaivota',wait_until='domcontentloaded')
        page.locator('#pl-cid-noticias-grade h3 a[href="/salvetti-gaivota.html"]').wait_for(timeout=20000)
        ck('guia municipal recupera Gaivota e URL raiz',page.locator('#pl-cid-noticias-grade h3 a').count()==18)
        ck('guia municipal link estático',page.locator('a[href="/cidades/gaivota.html"]').count()>=1)
        ctx.close()
        browser.close()
finally:
    server.shutdown()
print('PASS targeted browser checks:',passed,flush=True)
