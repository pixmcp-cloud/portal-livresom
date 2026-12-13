"""QA offline: real Chromium audio element, synthetic silent MP3, mocked catalog.
No network, no production writes. Requires existing playwright, ffmpeg, Chromium.
Run: python tools/test_layout_player.py
Set PL_CHROMIUM to the existing browser executable if needed.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64, os, shutil, subprocess, tempfile

root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    mp3=Path(tmp)/'fixture.mp3'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t','1.6','-b:a','48k',str(mp3)],check=True)
    data='data:audio/mpeg;base64,'+base64.b64encode(mp3.read_bytes()).decode()
code=(root/'home-audio.js').read_text(encoding='utf-8')
slugs=['a','missing','b','c']
html='<html lang="pt-BR"><head><base href="https://qa.invalid/"></head><body><button id="pl-play-all">Play</button><p id="pl-sequence-status"></p>'+''.join(f'<article id="{s}" class="news-card"><div class="news-body"><h3><a href="/noticias/{s}.html">{s}</a></h3><div class="home-actions"><a class="home-listen" href="/noticias/{s}.html#pl-audio">Ouvir</a></div></div></article>' for s in slugs)+'</body></html>'
with sync_playwright() as pw:
    executable=os.environ.get('PL_CHROMIUM') or shutil.which('chromium') or shutil.which('google-chrome')
    browser=pw.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    page=browser.new_page(viewport={'width':390,'height':844})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html)
    page.evaluate("""(data)=>{const NativeAudio=window.Audio;const nativeSrc=Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype,'src');window.__players=[];window.__played=[];window.Audio=function(...args){const a=new NativeAudio(...args);let src='';Object.defineProperty(a,'src',{get(){return src},set(v){src=new URL(v,document.baseURI).href;nativeSrc.set.call(a,data)}});const rm=a.removeAttribute.bind(a);a.removeAttribute=function(k){if(k==='src')src='';return rm(k)};window.__players.push(a);a.addEventListener('playing',()=>window.__played.push(new URL(a.src).pathname));return a};window.fetch=async u=>u==='/home-audio.json'?{ok:true,json:async()=>Object.fromEntries(['a','b','c'].map(s=>[s,{src:'/audios/'+s+'.mp3',seconds:1.6}]))}:{ok:false}}""",data)
    page.add_script_tag(content=code)
    page.evaluate('''(slugs)=>{for(const slug of slugs){const card=document.getElementById(slug);const body=card.querySelector('.news-body');PortalHomeAudio.decorate(card,{slug,titulo:slug},body,body.querySelector('.home-actions'))}}''',slugs)
    page.evaluate("PortalHomeAudio.refresh()")
    def check(name,condition):
        assert condition,name
        print('PASS',name,flush=True)
    check('button disabled before selection',page.locator('#pl-play-all').is_disabled())
    page.evaluate("PortalHomeAudio.setSelection('today|all',['a','missing','b','b','c'])")
    check('selection enables button',page.locator('#pl-play-all').is_enabled())
    page.locator('#pl-play-all').click();page.wait_for_function("__played.includes('/audios/a.mp3')")
    check('one audio instance',page.evaluate('__players.length')==1)
    page.locator('#pl-play-all').click();page.wait_for_function('__players[0].paused')
    check('pause',page.locator('#pl-play-all').inner_text().startswith('▶ Continuar'))
    page.locator('#pl-play-all').click();page.wait_for_function('!__players[0].paused')
    check('resume',page.locator('#pl-play-all').inner_text().startswith('Ⅱ Pausar'))
    page.wait_for_function("__played.includes('/audios/b.mp3')",timeout=8000)
    check('missing audio skipped; advance to b',page.evaluate("!__played.includes('/audios/missing.mp3')"))
    page.wait_for_function("__played.includes('/audios/c.mp3')",timeout=8000)
    page.wait_for_function("document.getElementById('pl-sequence-status').textContent.includes('Sequência concluída')",timeout=8000)
    check('ordered a,b,c; deduplication',page.evaluate('[...new Set(__played)]')==['/audios/a.mp3','/audios/b.mp3','/audios/c.mp3'])
    check('reports missing MP3', '3 de 4' in page.locator('#pl-sequence-status').inner_text())
    page.evaluate("PortalHomeAudio.setSelection('today|all',['a','b'])")
    page.locator('#pl-play-all').click();page.wait_for_function('!__players[0].paused')
    page.evaluate("PortalHomeAudio.setSelection('yesterday|all',['c'])")
    check('filter cancels queue',page.evaluate('__players[0].paused') and 'encerrada' in page.locator('#pl-sequence-status').inner_text())
    page.locator('#pl-play-all').click();page.wait_for_function("__players[0].src.endsWith('/audios/c.mp3')&&!__players[0].paused")
    page.locator('#b .home-audio-button').click();page.wait_for_function("__players[0].src.endsWith('/audios/b.mp3')&&!__players[0].paused")
    check('individual playback takes over same player',page.evaluate('__players.length')==1 and 'Play todas' in page.locator('#pl-play-all').inner_text())
    check('no JS exceptions',not errors)
    browser.close()
