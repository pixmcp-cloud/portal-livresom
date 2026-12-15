(()=>{
'use strict';
const cards=[...document.querySelectorAll('#horoscopo .horo-card')],heading=document.querySelector('#horoscopo .section-title');
if(cards.length!==12||!heading)return;
const date=heading.textContent.match(/(\d{2})\/(\d{2})\/(\d{4})/);
const edition=date?date[3]+'-'+date[2]+'-'+date[1]:'';
const signs=['aries','touro','gemeos','cancer','leao','virgem','libra','escorpiao','sagitario','capricornio','aquario','peixes'];
const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z]/g,'');
const audio=new Audio();audio.preload='none';
const synth=window.speechSynthesis,canSpeak=!!synth&&typeof SpeechSynthesisUtterance==='function';
let catalog={},active=null,serial=0,utterance=null,chunk=0,playing=false,timer=0;
const items=new Map();
const fmt=n=>Number.isFinite(n)&&n>=0?Math.floor(n/60)+':'+String(Math.floor(n%60)).padStart(2,'0'):'';
function ui(item){const on=active===item&&playing;item.button.classList.toggle('is-playing',on);item.button.setAttribute('aria-pressed',String(on));item.button.setAttribute('aria-label',(on?'Pausar':'Ouvir')+' horóscopo de '+item.name);item.icon.textContent=on?'Ⅱ':'▶';item.label.textContent=on?'PAUSAR':'OUVIR HORÓSCOPO';}
function stop(){serial++;clearTimeout(timer);const old=active;active=null;playing=false;chunk=0;utterance=null;audio.pause();audio.removeAttribute('src');audio.load();if(canSpeak)synth.cancel();if(old)ui(old)}
function finish(message){const old=active;stop();if(old)old.status.textContent=message}
function speak(item){const token=serial;if(chunk>=item.chunks.length){finish('Leitura concluída.');return}const u=new SpeechSynthesisUtterance(item.chunks[chunk]);utterance=u;u.lang='pt-BR';const voices=synth.getVoices().filter(v=>/^pt(?:-|$)/i.test(v.lang));const v=voices.find(v=>/^pt-br$/i.test(v.lang)&&v.localService)||voices.find(v=>/^pt-br$/i.test(v.lang))||voices[0];if(v)u.voice=v;u.onstart=()=>{if(token===serial){clearTimeout(timer);item.status.textContent='Leitura pela voz do aparelho.'}};u.onend=()=>{if(token===serial&&playing){chunk++;speak(item)}};u.onerror=()=>{if(token===serial)finish('Voz do aparelho indisponível.')};timer=setTimeout(()=>{if(token===serial)finish('Voz do aparelho indisponível.')},12000);try{synth.speak(u)}catch{finish('Voz do aparelho indisponível.')}}
function fallback(item){if(!canSpeak){finish('Narração indisponível neste aparelho.');return}item.kind='native';audio.pause();audio.removeAttribute('src');audio.load();chunk=0;item.status.textContent='Iniciando leitura pela voz do aparelho…';speak(item)}
function toggle(item){if(active===item){if(playing){playing=false;if(item.kind==='mp3')audio.pause();else{serial++;clearTimeout(timer);synth.cancel()}ui(item);item.status.textContent='Pausado.'}else{playing=true;ui(item);if(item.kind==='mp3')audio.play().catch(()=>fallback(item));else speak(item)}return}
 stop();active=item;playing=true;ui(item);const rec=catalog[item.id];if(rec){item.kind='mp3';audio.src=rec.src;item.status.textContent='Carregando narração…';audio.play().catch(()=>{if(active===item)fallback(item)})}else fallback(item);
}
audio.addEventListener('playing',()=>{if(active&&active.kind==='mp3')active.status.textContent='Narração do horóscopo.'});
audio.addEventListener('ended',()=>{if(active&&active.kind==='mp3')finish('Narração concluída.')});
audio.addEventListener('error',()=>{if(active&&active.kind==='mp3')fallback(active)});
audio.addEventListener('timeupdate',()=>{if(active&&active.kind==='mp3'&&Number.isFinite(audio.duration))active.status.textContent=fmt(audio.currentTime)+' / '+fmt(audio.duration)});
window.addEventListener('pagehide',stop);
for(const card of cards){const h=card.querySelector('h3');if(!h)continue;const name=h.textContent.replace(/[\u2648-\u2653]/g,'').trim(),id=normalize(name);if(!signs.includes(id)||items.has(id))continue;const box=document.createElement('div');box.className='horo-audio';const button=document.createElement('button');button.type='button';button.className='horo-audio-play';const icon=document.createElement('span'),label=document.createElement('span');icon.className='horo-audio-icon';icon.setAttribute('aria-hidden','true');button.append(icon,label);const status=document.createElement('p');status.className='horo-audio-status';status.setAttribute('role','status');status.textContent=canSpeak?'Voz do aparelho disponível.':'Aguardando narração.';box.append(button,status);h.after(box);const parts=[name,...[...card.querySelectorAll('.horo-topic')].map(p=>p.textContent.trim())];const chunks=[];for(const part of parts){let buf='';for(const word of part.split(/\s+/)){if(buf&&buf.length+word.length>220){chunks.push(buf);buf=''}buf+=(buf?' ':'')+word}if(buf)chunks.push(buf)}const item={id,name,button,icon,label,status,chunks};items.set(id,item);ui(item);button.addEventListener('click',()=>toggle(item));if(!canSpeak)button.disabled=true}
if(edition)fetch('/horoscopo-audio.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(d=>{if(!d||d.edition!==edition)return;for(const [id,rec] of Object.entries(d.signs||{})){if(!items.has(id)||!rec||!new RegExp('^/audios/horoscopo/'+edition+'/'+id+'(-v\\d+)?\\.mp3$').test(rec.src||'')||!Number.isFinite(rec.seconds)||rec.seconds<=0)continue;catalog[id]=rec;const item=items.get(id);item.button.disabled=false;if(active!==item)item.status.textContent='Narração da taróloga · '+fmt(rec.seconds)}}).catch(()=>{});
})();