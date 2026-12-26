"""QA isolado do primeiro banner; sem acesso à rede ou à API Muse."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from playwright.sync_api import sync_playwright, expect
import shutil, json
ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
try:
  with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    for label,w,h in [('narrow',320,740),('mobile',390,844),('tablet',768,1024),('desktop',1440,900)]:
      context=browser.new_context(viewport={'width':w,'height':h},timezone_id='America/Sao_Paulo',service_workers='block',permissions=['microphone'])
      page=context.new_page()
      page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(url+'/') else route.abort())
      errors=[]
      page.on('pageerror',lambda e:errors.append(str(e)))
      page.goto(url+'/',wait_until='domcontentloaded')
      banner=page.locator('#pl-portalzinho')
      banner.wait_for(state='visible')
      for theme in ['light','dark','diversity']:
        page.evaluate('(theme)=>document.documentElement.dataset.portalTheme=theme',theme)
        data=page.evaluate("""()=>{let b=document.querySelector('#pl-portalzinho'),r=b.getBoundingClientRect(),c=b.querySelector('.plz-copy').getBoundingClientRect(),p=b.querySelector('.plz-ask').getBoundingClientRect(),radio=document.querySelector('.pl-web-radio').getBoundingClientRect();return {w:innerWidth,inside:p.right<=r.right&&c.right<=r.right&&r.left>=0&&r.right<=innerWidth,first:r.bottom<=radio.top+1,carousel:!!document.getElementById('pl-capa-galeria'),services:!!document.getElementById('pl-capa-servicos'),grid:!!document.getElementById('news-grid')}}""")
        assert all(data[k] for k in ['inside','first','carousel','services','grid']),(label,theme,data)
      page.evaluate("document.documentElement.dataset.portalTheme='light'")
      page.locator('#pl-portalzinho').screenshot(path=f'/tmp/portalzinho-banner-{label}.png')
      # Real MediaRecorder using Chromium synthetic microphone and no backend.
      page.locator('#pl-portalzinho .plz-ask').click()
      expect(page.locator('#plz-status')).to_have_text('Gravando sua voz',timeout=15000)
      assert page.locator('#plz-wave').is_visible()
      assert page.locator('#plz-stage').evaluate("(e)=>e.classList.contains('plz-recording')")
      assert page.locator('#plz-dialog audio').count()==0
      page.wait_for_timeout(400)
      page.locator('#plz-action').click()
      page.get_by_text('API ainda desconectada',exact=True).wait_for(timeout=10000)
      assert page.locator('#plz-dialog audio').count()==0
      assert page.get_by_text('Pergunta não enviada',exact=False).count()==1
      assert not page.locator('#plz-wave').is_visible()
      assert page.locator('#plz-dialog').is_visible()
      if label=='mobile':page.locator('#plz-dialog').screenshot(path='/tmp/portalzinho-dialog-mobile.png')
      page.locator('#plz-close').click();assert not page.locator('#plz-dialog').is_visible()
      print('PASS',label,'3 temas, posição, sem cortes, MediaRecorder e handoff sem player; erros de página:',errors,flush=True)
      assert not any('portalzinho' in str(e).lower() or 'voice-capture' in str(e).lower() for e in errors),errors
      context.close()
    browser.close()
finally:server.shutdown()
