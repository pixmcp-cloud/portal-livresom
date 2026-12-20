'use strict';
(()=>{const root=document.getElementById('tv-amesc');if(!root)return;
const list=root.querySelector('#tv-playlist'),status=root.querySelector('#tv-status'),local=root.querySelector('#tv-local');
const player=root.querySelector('.tv-player'),info=root.querySelector('.tv-info');
const priority=x=>['Sombrio','Balneário Gaivota'].includes(x.city);
const text=(tag,value,cls)=>{const el=document.createElement(tag);el.textContent=value;if(cls)el.className=cls;return el};
const safe=x=>x&&typeof x.title==='string'&&typeof x.source==='string'&&typeof x.city==='string'&&/^\d{4}-\d{2}-\d{2}(T[0-9:.+Z-]+)?$/.test(x.published)&&((x.platform==='youtube'&&/^[A-Za-z0-9_-]{11}$/.test(x.id))||(x.platform==='instagram'&&/^[A-Za-z0-9_-]{5,32}$/.test(x.id))||(x.platform==='facebook'&&/^\d{5,25}$/.test(x.id)));
const url=x=>x.platform==='youtube'?'https://www.youtube.com/watch?v='+x.id:x.platform==='facebook'?'https://www.facebook.com/reel/'+x.id+'/':'https://www.instagram.com/reel/'+x.id+'/';
const day=x=>x.published.slice(0,10).split('-').reverse().join('/');
let items=[],selected=null,onlyLocal=false;
function choose(x){
 selected=x.platform+':'+x.id;player.replaceChildren();
 if(typeof x.video_local==='string'&&/^\/video\/[A-Za-z0-9._-]+\.mp4$/.test(x.video_local)){
 const v=document.createElement('video');v.controls=true;v.playsInline=true;v.preload='metadata';v.src=x.video_local;
 if(typeof x.thumbnail==='string'&&/^\/images\/[A-Za-z0-9._-]+$/.test(x.thumbnail))v.poster=x.thumbnail;
 v.style.cssText='display:block;width:100%;max-width:540px;margin:0 auto;aspect-ratio:9/16;object-fit:cover;background:#000;border-radius:12px';
 player.append(v);
 }else if(x.platform==='youtube'&&x.embed===true&&x.available!==false){
 const iframe=document.createElement('iframe');iframe.src='https://www.youtube-nocookie.com/embed/'+x.id;iframe.title=x.title;iframe.allow='accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';iframe.allowFullscreen=true;iframe.referrerPolicy='strict-origin-when-cross-origin';player.append(iframe);
 }else{const box=text('div','','tv-external');if(typeof x.thumbnail==='string'&&/^\/images\/[A-Za-z0-9._-]+$/.test(x.thumbnail)){box.style.backgroundImage='linear-gradient(rgba(0,0,0,.35),rgba(0,0,0,.35)),url('+x.thumbnail+')'}box.append(text('span','Vídeo: '+x.source));player.append(box)}
 info.replaceChildren(text('h3',x.title,'tv-title'),text('p',[x.source,x.city,day(x)].join(' · '),'tv-meta'));
 if(x.origin==='official-feed')info.append(text('p',x.source_type==='journalism'?'Vídeo do veículo de imprensa.':'Publicação da fonte institucional.','byline'));
 if(x.byline)info.append(text('p',x.byline,'byline'));
 if(x.description)info.append(text('p',x.description,'tv-desc'));
 info.append(text('p','Fonte: '+x.source,'source'));
 draw();
}
function draw(){list.replaceChildren();const shown=items.filter(x=>!onlyLocal||priority(x));if(!shown.length){list.append(text('p','Nenhum vídeo local no catálogo.'));return}
 for(const x of shown){const b=text('button','','tv-clip');b.type='button';b.setAttribute('aria-current',String(selected===x.platform+':'+x.id));const th=text('span','','tv-clip-thumb');const img=document.createElement('img');img.src=(typeof x.thumbnail==='string'&&(/^(\/images\/|https:\/\/i\.ytimg\.com\/)\S+$/.test(x.thumbnail)))?x.thumbnail:(x.platform==='youtube'?'https://i.ytimg.com/vi/'+x.id+'/hqdefault.jpg':'/portal-compartilhar.jpg');img.alt='';img.loading='lazy';img.onerror=()=>{img.onerror=null;img.src=x.platform==='youtube'?'https://i.ytimg.com/vi/'+x.id+'/hqdefault.jpg':'/portal-compartilhar.jpg'};img.width=320;img.height=180;th.append(img,text('span',x.platform==='youtube'&&x.embed===true&&x.available!==false?'▶':'▶','tv-clip-icon'));b.append(th);const copy=text('span','','tv-clip-copy');copy.append(text('strong',x.title),text('small',[day(x),x.city,x.source,x.available===false?'Indisponível na última checagem':''].filter(Boolean).join(' · ')));b.append(copy);b.addEventListener('click',()=>choose(x));list.append(b)}}
 local.addEventListener('click',()=>{onlyLocal=!onlyLocal;local.setAttribute('aria-pressed',String(onlyLocal));draw()});
 fetch('/tv-amesc.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('catalog');return r.json()}).then(d=>{
 if(!Array.isArray(d.items))throw Error('catalog');const seen=new Set();items=d.items.filter(x=>{if(!safe(x))return false;const k=x.platform+':'+x.id;if(seen.has(k))return false;seen.add(k);return true}).sort((a,b)=>Number(b.destaque===true)-Number(a.destaque===true)||Date.parse(b.published)-Date.parse(a.published)||Number(priority(b))-Number(priority(a))||a.id.localeCompare(b.id));
 if(!items.length)throw Error('empty');status.textContent=items.length+' vídeos no acervo · '+(d.checked_at?'Última conferência: '+new Date(d.checked_at).toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo'}):'Acervo editorial inicial')+(d.source_errors?.length?' · Algumas fontes indisponíveis; acervo preservado.':'');
 choose(items[0])
 }).catch(()=>{status.textContent='Catálogo indisponível no momento. Vídeo anterior preservado.'});
})();
