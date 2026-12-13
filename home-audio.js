/* Single home player; recordings are never generated here. */
(()=>{
'use strict';
const audio=new Audio();audio.preload='none';
let catalog={},current=null,serial=0,catalogPromise=null;
const valid=(slug,x)=>x&&typeof x.src==='string'&&new RegExp('^/audios/'+slug+'(?:-v(?:[2-9]|[1-9][0-9]+))?\\.mp3$').test(x.src);
const fmt=s=>Number.isFinite(s)&&s>0?Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0'):'';
const elements=new Map();
// Queue shares the existing audio element. No second player or generated audio.
let selection={key:"",slugs:[]},queue=null;
const queueButton=document.getElementById('pl-play-all'),queueStatus=document.getElementById('pl-sequence-status');
const radioButton=document.getElementById('pl-radio-play'),radioFeedback=document.getElementById('pl-radio-feedback'),radioFallback=document.getElementById('pl-radio-fallback');
const radioURL='https://cast2.youngtech.radio.br:8320/radio';
let radio=false,radioTimer=null;
function radioUI(state,message=''){
 if(radioButton){radioButton.dataset.state=state;radioButton.setAttribute('aria-pressed',String(state==='playing'));radioButton.setAttribute('aria-label',state==='playing'||state==='loading'?'Parar Som Maior 100,7 FM':'Ouvir Som Maior 100,7 FM');radioButton.querySelector('span').textContent=state==='playing'?'Ⅱ':state==='loading'?'…':'▶'}
 if(radioFeedback){radioFeedback.textContent=message;radioFeedback.hidden=!message}
 if(radioFallback)radioFallback.hidden=state!=='error';
}
function radioError(token){if(token!==serial||!radio)return;stop();radioUI('error','Sinal indisponível. Tente novamente ou acesse a emissora.')}
function radioToggle(){
 if(radio){stop();return}
 stop();radio=true;const token=serial;radioUI('loading','Conectando à Som Maior 100,7 FM…');
 radioTimer=setTimeout(()=>radioError(token),15000);
 audio.src=radioURL;audio.play().catch(()=>radioError(token));
}
radioButton?.addEventListener('click',radioToggle);
audio.addEventListener('playing',()=>{if(radio){clearTimeout(radioTimer);radioTimer=null;radioUI('playing','Você está ouvindo Som Maior 100,7 FM · Criciúma')}});
audio.addEventListener('waiting',()=>{if(radio){radioUI('loading','Reconectando à Som Maior…');clearTimeout(radioTimer);const token=serial;radioTimer=setTimeout(()=>radioError(token),15000)}});
audio.addEventListener('pause',()=>{if(radio)stop()});

function queueUI(message){
 if(queueButton){queueButton.disabled=!selection.slugs.length;queueButton.setAttribute('aria-pressed',String(!!queue&&!audio.paused));queueButton.textContent=queue?(current?(audio.paused?'▶ Continuar notícias':'Ⅱ Pausar notícias'):'Cancelar sequência'):'▶ Play todas as notícias'}
 if(queueStatus){if(message!==undefined)queueStatus.textContent=message;queueStatus.hidden=!queueStatus.textContent}
}
function setSelection(key,slugs){
 const next=[...new Set(slugs)].filter(s=>/^[a-z0-9-]+$/.test(s));
 if(queue&&selection.key!==key){stop();queueUI('Sequência encerrada: edição ou filtro alterado.')}
 selection={key,slugs:next};queueUI();
}
function queuePlay(token){
 return audio.play().catch(e=>{if(token!==serial||!queue)return;if(e?.name==='NotAllowedError'){queueUI('Toque em Continuar notícias para liberar o áudio.');return}skipQueue(token)});
}
function skipQueue(token){
 if(token!==serial||!queue)return;queue.skipped++;advanceQueue();
}
async function advanceQueue(){
 if(!queue)return;
 const run=queue;
 stop(true);const token=serial;
 while(run.index<run.slugs.length){
  const slug=run.slugs[run.index++],item=elements.get(slug);
  if(!item){run.skipped++;continue}
  queueUI('Notícia '+run.index+' de '+run.slugs.length+' · '+item.title);
  const source=valid(slug,catalog[slug])?catalog[slug]:await resolve(slug,item.href);
  if(token!==serial||queue!==run)return;
  if(!source){run.skipped++;continue}
  const fresh=elements.get(slug)||item;
  if(!fresh.card.isConnected){run.skipped++;continue}
  current={slug,item:fresh};run.started++;audio.src=source.src;queueUI();queuePlay(token);return;
 }
 if(queue!==run)return;
 const skipped=run.skipped,played=run.slugs.length-skipped;
 stop();queueUI(played?'Sequência concluída: '+played+' de '+run.slugs.length+' áudios. '+(skipped?skipped+' indisponíveis.':''):'Nenhum MP3 disponível nesta seleção.');
}
function playAll(){
 if(queue){
  if(!current){stop();queueUI('Sequência cancelada.');return}
  if(audio.paused)queuePlay(serial);else audio.pause();queueUI();return;
 }
 if(!selection.slugs.length)return;
 stop();queue={slugs:selection.slugs.slice(),index:0,skipped:0,started:0};advanceQueue();
}
queueButton?.addEventListener('click',playAll);
queueUI();

function update(slug){
 const item=elements.get(slug);if(!item)return;
 const active=current?.slug===slug,playing=active&&!audio.paused&&!audio.ended;
 const duration=active&&Number.isFinite(audio.duration)?audio.duration:catalog[slug]?.seconds;
 item.button.classList.toggle('is-playing',playing);
 item.icon.textContent=playing?'Ⅱ':'▶';item.label.textContent=playing?'PAUSAR NOTÍCIA':'OUVIR NOTÍCIA';
 item.duration.textContent=fmt(duration)||'';if(item.button.dataset.failed){item.label.textContent='OUVIR NO ARTIGO';item.duration.textContent='';}
 item.button.setAttribute('aria-label',(playing?'Pausar':'Ouvir')+' notícia: '+item.title);
 item.button.setAttribute('aria-pressed',String(playing));
 if(active&&Number.isFinite(audio.duration)&&audio.duration>0)item.button.style.setProperty('--played',(100*audio.currentTime/audio.duration)+'%');else item.button.style.setProperty('--played','0%');
}
function stop(keepQueue=false){serial++;if(!keepQueue)queue=null;const old=current;current=null;radio=false;clearTimeout(radioTimer);radioTimer=null;radioUI('idle');audio.pause();audio.removeAttribute('src');audio.load();if(old)update(old.slug);queueUI('')}
async function refresh(){
 if(catalogPromise)return catalogPromise;
 catalogPromise=fetch('/home-audio.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{catalog=Object.fromEntries(Object.entries(d).filter(([slug,x])=>/^[a-z0-9-]+$/.test(slug)&&valid(slug,x)&&Number.isFinite(x.seconds)&&x.seconds>0));for(const slug of elements.keys())update(slug)}).catch(()=>{}).finally(()=>{catalogPromise=null});
 return catalogPromise;
}
async function resolve(slug,href){
 // Future publications not yet in the catalog: read the actual article declaration on demand.
 if(valid(slug,catalog[slug]))return catalog[slug];
 try{const u=new URL(href,location.href);if(u.origin!==location.origin)return null;u.hash='';const res=await fetch(u.pathname,{cache:'no-cache',signal:AbortSignal.timeout(8000)});if(!res.ok)return null;const doc=new DOMParser().parseFromString(await res.text(),'text/html'),m=doc.querySelectorAll('meta[name="portal:audio"]');const x={src:m.length===1?m[0].content.trim():''};return valid(slug,x)?x:null}catch{return null}
}
async function toggle(slug,item){
 if(queue){queue=null;queueUI('')}
 if(current?.slug===slug){if(audio.paused){if(audio.ended)audio.currentTime=0;audio.play().catch(()=>fail())}else audio.pause();return}
 stop();const token=serial;item.label.textContent='CARREGANDO…';
 const source=valid(slug,catalog[slug])?catalog[slug]:await resolve(slug,item.href);
 if(token!==serial||!item.card.isConnected||item.card.closest('.hidden')){update(slug);return}
 if(!source){update(slug);location.href=item.href+'#pl-audio';return}
 current={slug,item};audio.src=source.src;audio.play().catch(()=>{if(token===serial)fail()});
}
function fail(){const item=current?.item;if(!item)return;stop();item.label.textContent='TENTAR NO ARTIGO';item.button.dataset.failed='1';item.duration.textContent='';item.button.setAttribute('aria-label','Abrir leitor da notícia: '+item.title)}
for(const e of ['play','pause','ended','loadedmetadata','durationchange','timeupdate'])audio.addEventListener(e,()=>{if(current){if(Number.isFinite(audio.duration)&&audio.duration>0)catalog[current.slug]={src:new URL(audio.src).pathname,seconds:audio.duration};update(current.slug)}});
audio.addEventListener('ended',()=>{if(radio)radioError(serial);else if(queue&&current)advanceQueue()});audio.addEventListener('error',()=>{if(radio)radioError(serial);else if(current){if(queue)skipQueue(serial);else fail()}});for(const e of ['play','pause','ended'])audio.addEventListener(e,()=>queueUI());window.addEventListener('pagehide',()=>stop());
function decorate(card,rec,body,actions){
 if(card.querySelector('.home-audio-button'))return;
 const link=body.querySelector('h1 a,h3 a');if(!link)return;
 if(!actions)return;
 const old=actions.querySelector('.home-listen');if(!old)return;
 const media=document.createElement('div');media.className='home-card-media';
 const thumb=card.querySelector(':scope > .news-thumb,:scope > .headline-img');
 if(thumb){thumb.before(media);media.append(thumb);const caption=card.querySelector(':scope > .img-caption');if(caption)media.append(caption)}else{card.append(media);card.classList.add('home-no-thumb')}
 old.remove();old.className='home-listen home-audio-button';old.setAttribute('role','button');
 const icon=document.createElement('span'),label=document.createElement('span'),duration=document.createElement('span'),wave=document.createElement('span'),copy=document.createElement('span');
 icon.className='home-audio-icon';icon.setAttribute('aria-hidden','true');copy.className='home-audio-copy';label.className='home-audio-label';duration.className='home-audio-duration';wave.className='home-audio-wave';wave.setAttribute('aria-hidden','true');
 for(let i=0;i<5;i++)wave.append(document.createElement('i'));
 copy.append(label,duration);old.replaceChildren(icon,copy,wave);media.append(old);card.classList.add('home-audio-card');
 const item={button:old,icon,label,duration,card,title:rec.titulo,href:link.href.split('#')[0]};elements.set(rec.slug,item);update(rec.slug);
 old.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||old.dataset.failed)return;e.preventDefault();toggle(rec.slug,item)});
 old.addEventListener('keydown',e=>{if(e.key===' '){e.preventDefault();old.click()}});
 const share=document.createElement('a');share.className='home-share';share.href='https://wa.me/?text='+encodeURIComponent(rec.titulo+' '+new URL(item.href).href);share.target='_blank';share.rel='noopener noreferrer';share.textContent='Compartilhar notícia';share.setAttribute('aria-label','Compartilhar notícia: '+rec.titulo);
 share.addEventListener('click',e=>{if(navigator.share){e.preventDefault();navigator.share({title:rec.titulo,url:item.href}).catch(err=>{if(err.name!=='AbortError')window.open(share.href,'_blank','noopener,noreferrer')})}});
 actions.append(share);
}
function reconcile(){if(current&&queue){const fresh=elements.get(current.slug);if(fresh?.card.isConnected)current.item=fresh}else if(current&&(!current.item.card.isConnected||current.item.card.closest('.hidden')))stop();for(const [slug,item] of elements)if(!item.card.isConnected)elements.delete(slug)}
window.PortalHomeAudio={decorate,reconcile,refresh,setSelection,playAll};refresh();
})();
