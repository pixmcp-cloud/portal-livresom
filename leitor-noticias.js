'use strict';
(()=>{
const column=document.querySelector('main[data-pl-column-audio]');
const title=(column||document).querySelector(column?'h1':'main article h1'),article=column||title?.closest('article');
if(!article)return;
// Ações de matéria: montagem única; nenhuma página de lista/feed entra neste caminho.
const canonical=document.querySelector('link[rel="canonical"]');
const canonicalPath=canonical?new URL(canonical.href,location.href).pathname:'';
const alias=location.pathname==='/noticias/salvetti-gaivota.html'&&canonicalPath==='/salvetti-gaivota.html';
const articleUrl=canonical&&new URL(canonical.href,location.href).origin===location.origin&&(canonicalPath===location.pathname||alias);
const eligible=articleUrl&&document.querySelector('meta[property="og:type"][content="article"]')&&(
 (article.matches('article.artigo')&&/^\/(?:noticias|brasil-e-mundo)\/[a-z0-9-]+\.html$/.test(canonicalPath))||
 (column&&/^\/[a-z0-9-]+\/coluna-[a-z0-9-]+\.html$/.test(canonicalPath))||
 (canonicalPath==='/salvetti-gaivota.html'&&article.closest('main.report')));
if(eligible&&!document.querySelector('.qa-social')&&!document.querySelector('script[data-pl-conversa]')){
 const social=document.createElement('script');social.src='/portal-comentarios-qa/mount.js?v=20261222-feedback2';social.dataset.plConversa='1';document.head.append(social);
}
const existing=document.getElementById('pl-audio');
if(existing){
 if(existing.classList.contains('pl-player-editorial')||!eligible)return;
 // Visitante com cache anterior: retire somente o player interno antigo, nunca cards/feed.
 const oldAudio=existing.querySelector('audio');if(oldAudio&&!oldAudio.paused)oldAudio.pause();
 existing.remove();
}
if(!document.querySelector('link[href*="/portal-leitor-compacto.css"]')){
 const css=document.createElement('link');css.rel='stylesheet';css.href='/portal-leitor-compacto.css?v=4';document.head.append(css);
}
const synth=window.speechSynthesis, supported=!!synth&&typeof SpeechSynthesisUtterance==='function';
const content=article.querySelector('.artigo-corpo')||article;
const parts=[title.textContent.trim(),...Array.from(content.querySelectorAll('p,h2,h3,li,blockquote')).filter(e=>!e.closest('figure,nav,.share-row,.source,.byline,.artigo-data,.report-share,.report-back,.pl-audio')&&!e.querySelector('p,li,blockquote')&&!/^Fonte:/i.test(e.textContent.trim())).map(e=>e.textContent.replace(/\s+/g,' ').trim()).filter(Boolean)];
const source=article.querySelector('.fonte-box,.byline');if(source&&/^Fonte:/i.test(source.textContent.trim()))parts.push(source.textContent.trim());
const chunks=[];for(const part of parts){let buf='';for(const w of part.split(/\s+/)){if(buf&&buf.length+w.length>230){chunks.push(buf);buf=''}buf+=(buf?' ':'')+w}if(buf)chunks.push(buf)}
if(chunks.length<2)return;
const box=document.createElement('section');box.id='pl-audio';box.className='pl-audio pl-player-editorial';box.setAttribute('aria-label','Leitura em voz alta da notícia');
const rates='<option value="0.85">0,85×</option><option value="1" selected>1×</option><option value="1.25">1,25×</option><option value="1.5">1,5×</option><option value="2">2×</option>';
const heading=(name,credit,extras='')=>'<div class="pl-recorded-heading"><strong class="pl-premium-badge">'+name+'</strong><div class="pl-premium-speed"><details class="pl-premium-menu"><summary aria-label="Velocidade 1× e opções de áudio"><span>1×</span></summary><div class="pl-premium-menu-content"><select aria-label="Velocidade da narração">'+rates+'</select>'+extras+'</div></details></div><p>'+credit+'</p></div>';
const badge=column?'Ouça esta coluna':'Ouça esta notícia';
box.innerHTML=heading(badge,'Leitura do aparelho')+'<div class="pl-player-row"><button type="button" class="pl-audio-play pl-round-play" aria-label="Ouvir notícia"><span aria-hidden="true">▶</span></button><div class="pl-timeline pl-device-timeline"><div class="pl-progress" role="progressbar" aria-label="Progresso da narração" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i></i></div></div></div><div class="pl-premium-tools"><button type="button" class="pl-audio-stop pl-recorded-restart" disabled>↻ Recomeçar</button><button type="button" class="pl-recorded-fallback pl-return-recording" hidden>Voltar ao áudio gravado</button></div><p class="pl-audio-status" role="status" aria-live="polite">Toque para ouvir.</p>';

if(column){
 box.setAttribute('aria-label','Narração da coluna');

}
const play=box.querySelector('.pl-audio-play'),stop=box.querySelector('.pl-audio-stop'),rate=box.querySelector('select'),status=box.querySelector('.pl-audio-status');
let index=0,generation=0,mode='idle',active=null,timer=0;
function sayStatus(s){status.textContent=s}
function ui(){play.innerHTML=mode==='playing'?'<span aria-hidden="true">❚❚</span> Pausar':'<span aria-hidden="true">▶</span> '+(mode==='paused'?'Continuar':'Ouvir notícia');play.setAttribute('aria-label',mode==='playing'?'Pausar leitura':mode==='paused'?'Continuar leitura':'Ouvir notícia');stop.disabled=mode==='idle';play.classList.toggle('is-playing',mode==='playing');const bar=box.querySelector('.pl-progress');if(bar){const pct=chunks.length?Math.round(index/chunks.length*100):0;bar.setAttribute('aria-valuenow',pct);bar.firstElementChild.style.width=pct+'%'}}
function clear(){clearTimeout(timer);generation++;active=null;if(supported)synth.cancel()}
function reset(msg='Toque para ouvir.'){clear();index=0;mode='idle';ui();sayStatus(msg)}
function voice(){const voices=synth.getVoices().filter(v=>/^pt(?:[-_]|$)/i.test(v.lang));return voices.find(v=>/^pt[-_]br$/i.test(v.lang)&&v.localService)||voices.find(v=>/^pt[-_]br$/i.test(v.lang))||voices.find(v=>v.localService)||voices[0]}
function fail(){reset('Não foi possível reproduzir. Verifique se seu aparelho possui uma voz em português e tente novamente.')}
function speak(){if(mode!=='playing')return;if(index>=chunks.length){reset('Leitura concluída. Toque para ouvir novamente.');return}const token=++generation;const utterance=new SpeechSynthesisUtterance(chunks[index]);active=utterance;const v=voice();if(v)utterance.voice=v;utterance.lang=v?.lang||'pt-BR';utterance.rate=Number(rate.value);utterance.onstart=()=>{if(token!==generation)return;clearTimeout(timer);ui();sayStatus('Reproduzindo a narração.')};utterance.onend=()=>{if(token!==generation)return;clearTimeout(timer);index++;speak()};utterance.onerror=()=>{if(token===generation)fail()};timer=setTimeout(()=>{if(token===generation)fail()},12000);try{synth.speak(utterance)}catch(e){fail()}}
// Optional editorial recording; never request audio for articles without metadata.
const declarations=document.querySelectorAll('meta[name="portal:audio"]');
const path=declarations.length===1?declarations[0].content.trim():'';
const slug=location.pathname.split('/').pop()?.replace(/\.html$/,'');
const validPath=slug&&/^[a-z0-9-]+$/.test(slug)&&new RegExp('^/audios/'+slug+'(?:-v[2-9][0-9]*|-v1[0-9]+)?\\.mp3$').test(path);
// Columns opt in in their generated template and can retain legacy local MP3 names.
const validColumnPath=!!column&&/^\/audios\/[a-z0-9][a-z0-9-]*\.mp3$/.test(path);
if(validPath||validColumnPath){
 const native=document.createElement('div');native.className='pl-audio-native';
 while(box.firstChild)native.append(box.firstChild);
 const recorded=document.createElement('div');recorded.className='pl-recorded';
 const muteHTML='<button type="button" class="pl-menu-mute" aria-label="Silenciar áudio" aria-pressed="false">Silenciar áudio</button>';
 const rewindHTML='<button type="button" class="pl-premium-rewind" disabled>↶ Voltar 15 s</button>';
 recorded.innerHTML=heading(badge,'Narração: <b>repórter do Portal LivreSom.</b>',rewindHTML+muteHTML)+'<audio hidden preload="none" aria-label="Narração da reportagem"></audio><div class="pl-player-row"><button type="button" class="pl-recorded-play pl-round-play" aria-label="Reproduzir notícia"><span aria-hidden="true">▶</span></button><div class="pl-timeline"><span class="pl-premium-elapsed" aria-hidden="true">0:00</span><input class="pl-seek" type="range" min="0" max="1" step="0.1" value="0" disabled aria-label="Posição da narração"><span class="pl-premium-duration" aria-hidden="true">—:—</span></div></div><p class="pl-recorded-status pl-visually-quiet" role="status" aria-live="polite">Toque em reproduzir para ouvir.</p><div class="pl-premium-tools"><button type="button" class="pl-recorded-restart">↻ Recomeçar</button><button type="button" class="pl-recorded-fallback">Usar leitura do aparelho</button></div>';
 const audio=recorded.querySelector('audio'),rs=recorded.querySelector('.pl-recorded-status'),fallback=recorded.querySelector('.pl-recorded-fallback'),restart=recorded.querySelector('.pl-recorded-restart');
 native.hidden=true;box.append(recorded,native);
 const rp=recorded.querySelector('.pl-recorded-play'),seek=recorded.querySelector('.pl-seek'),elapsed=recorded.querySelector('.pl-premium-elapsed'),total=recorded.querySelector('.pl-premium-duration'),mute=recorded.querySelector('.pl-menu-mute'),rewind=recorded.querySelector('.pl-premium-rewind');
 const fmt=n=>Number.isFinite(n)?Math.floor(n/60)+':'+String(Math.floor(n%60)).padStart(2,'0'):'—:—';
 function updateMedia(){const known=Number.isFinite(audio.duration)&&audio.duration>0;seek.disabled=!known;seek.max=known?audio.duration:1;seek.value=known?Math.min(audio.currentTime,audio.duration):0;seek.style.setProperty('--played',known?(audio.currentTime/audio.duration*100)+'%':'0%');seek.setAttribute('aria-valuetext',fmt(audio.currentTime)+' de '+fmt(audio.duration));elapsed.textContent=fmt(audio.currentTime);total.textContent=fmt(audio.duration);rewind.disabled=!known;const playing=!audio.paused&&!audio.ended;rp.querySelector('span').textContent=playing?'Ⅱ':'▶';rp.setAttribute('aria-label',playing?'Pausar notícia':'Reproduzir notícia');rp.classList.toggle('is-playing',playing);mute.setAttribute('aria-pressed',String(audio.muted));const muteLabel=audio.muted?'Ativar som':'Silenciar áudio';mute.setAttribute('aria-label',muteLabel);mute.textContent=muteLabel;}
 function begin(){if(audio.ended)audio.currentTime=0;audio.play().catch(()=>{if(!recorded.hidden)rs.textContent='Não foi possível iniciar. Tente novamente ou use a leitura do aparelho.'});}
 rp.addEventListener('click',()=>{if(audio.paused||audio.ended)begin();else audio.pause()});
 seek.addEventListener('input',()=>{if(Number.isFinite(audio.duration)){audio.currentTime=Number(seek.value);updateMedia()}});
 rewind.addEventListener('click',()=>{if(Number.isFinite(audio.duration))audio.currentTime=Math.max(0,audio.currentTime-15)});
 mute.addEventListener('click',()=>{audio.muted=!audio.muted;updateMedia()});
 for(const event of ['loadedmetadata','durationchange','timeupdate','play','pause','ended','volumechange','seeked'])audio.addEventListener(event,updateMedia);
 updateMedia();

 const comeBack=native.querySelector('.pl-return-recording');
 comeBack.addEventListener('click',()=>{reset();native.hidden=true;recorded.hidden=false;rp.focus({preventScroll:true});});
 function useNative(failed){audio.pause();comeBack.hidden=failed;recorded.hidden=true;native.hidden=false;reset(failed?'Áudio da reportagem indisponível. Toque para ouvir pela leitura do aparelho.':'Toque para ouvir pela leitura do aparelho.');if(!supported)sayStatus('Áudio indisponível. Este navegador não oferece síntese de voz.');if(!failed)play.focus();}
 fallback.addEventListener('click',()=>useNative(false));
 audio.addEventListener('error',()=>useNative(true));
 audio.addEventListener('play',()=>{clear();mode='idle';ui();rs.textContent='Reproduzindo a narração.'});
 audio.addEventListener('pause',()=>{if(!audio.ended)rs.textContent='Narração pausada.'});
 audio.addEventListener('ended',()=>{rs.textContent='Narração concluída.'});
 audio.addEventListener('waiting',()=>{rs.textContent='Carregando áudio…'});
 audio.addEventListener('playing',()=>{rs.textContent='Reproduzindo a narração.'});
 recorded.querySelector('select').addEventListener('change',e=>{audio.playbackRate=Number(e.target.value)});
 restart.addEventListener('click',()=>{if(Number.isFinite(audio.duration))audio.currentTime=0;begin()});
 window.addEventListener('pagehide',()=>audio.pause());
 const quiet=()=>rs.classList.toggle('pl-visually-quiet',!/(não foi possível|indisponível|carregando)/i.test(rs.textContent));
 new MutationObserver(quiet).observe(rs,{childList:true,characterData:true,subtree:true});
 audio.src=path;
}
for(const menu of box.querySelectorAll('.pl-premium-menu')){
 const choice=menu.querySelector('select'),summary=menu.querySelector('summary');
 choice.addEventListener('change',()=>{summary.querySelector('span').textContent=choice.selectedOptions[0].textContent;summary.setAttribute('aria-label','Velocidade '+choice.selectedOptions[0].textContent+' e opções de áudio');});
 menu.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu.open){e.preventDefault();menu.open=false;summary.focus();}});
 document.addEventListener('pointerdown',e=>{if(menu.open&&!menu.contains(e.target))menu.open=false;});
}
(column?.querySelector('.cl-capa')||title).insertAdjacentElement('afterend',box);
if(location.hash==='#pl-audio')requestAnimationFrame(()=>box.scrollIntoView({block:'start'}));
if(!supported){play.disabled=true;rate.disabled=true;sayStatus('Este navegador não oferece leitura por voz. Use o leitor de tela do aparelho.');return}
play.addEventListener('click',()=>{if(mode==='playing'){clear();mode='paused';ui();sayStatus('Pausado. Ao continuar, o trecho atual será repetido.');return}mode='playing';ui();sayStatus('Iniciando narração…');speak()});
stop.addEventListener('click',()=>{reset();mode='playing';ui();speak()});
rate.addEventListener('change',()=>{if(mode==='playing'){clear();speak()}});
window.addEventListener('pagehide',()=>reset());
})();
