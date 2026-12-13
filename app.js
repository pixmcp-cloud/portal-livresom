/* Portal LivreSom: edições diárias e filtros editoriais. */
(function(){
'use strict';
const $=id=>document.getElementById(id),zone='America/Sao_Paulo';
if(!$('ed-picker'))return;
const today=()=>{const p=new Intl.DateTimeFormat('en-CA',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());return ['year','month','day'].map(k=>p.find(x=>x.type===k).value).join('-')};
const shift=(date,delta)=>{const d=new Date(date+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+delta);return d.toISOString().slice(0,10)};
const label=date=>new Intl.DateTimeFormat('pt-BR',{timeZone:zone,weekday:'long',day:'2-digit',month:'long',year:'numeric'}).format(new Date(date+'T12:00:00Z'));
const validDate=d=>typeof d==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&!isNaN(Date.parse(d+'T12:00:00Z'))&&new Date(d+'T12:00:00Z').toISOString().slice(0,10)===d;
let current=today(),day=current,cat='todas',city='todas',records=[],bySlug=new Map(),loaded=false,ticker=[],idx=0,loading=false;
if(location.hash==='#videos'||location.hash==='#tv-amesc')location.replace('/videos.html'+location.hash);if(location.hash==='#horoscopo')location.replace('/horoscopo.html');if(location.hash==='#tempo')location.replace('/tempo.html');
const q=new URLSearchParams(location.search).get('dia');if(validDate(q)&&q<=current)day=q;
const requestedCategory=new URLSearchParams(location.search).get('categoria');if(['politica','amesc','policia','esporte','escolas'].includes(requestedCategory))cat=requestedCategory;
const nav=[...document.querySelectorAll('.main-nav .nav-link[data-filter]')],select=$('city-select'),headline=document.querySelector('.headline'),grid=$('news-grid'),schools=$('escolas'),latest=document.querySelector('.sidebar .latest'),note=$('filter-note'),breaking=$('breaking-text');
function slug(el){for(const a of el.querySelectorAll('a[href]')){const u=new URL(a.getAttribute('href'),location.href);if(u.origin!==location.origin)continue;const p=u.pathname.match(/^\/(?:noticias\/)?([a-z0-9-]+)\.html$/);if(p&&bySlug.has(p[1]))return p[1]}return null}
const category=(rec,el)=>el?.dataset.cat||rec.data_cat|| (rec.secao==='escolas'?'escolas':rec.categoria_key==='policia'?'policia':rec.categoria_key==='esporte'?'esporte':rec.cidade_key==='torres'?'torres':'amesc');
const isPolitics=rec=>rec.categoria_key==='politica'||rec.data_cat==='politica'||String(rec.categoria||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase()==='politica';
function matches(rec,el){return !!rec&&rec.data===day&&(city==='todas'||(el?.dataset.city||rec.data_city||rec.cidade_key)===city)&&(cat==='todas'||(cat==='politica'?isPolitics(rec):category(rec,el)===cat))}
function hide(el,yes){if(el)el.classList.toggle('hidden',yes)}
function create(tag,txt,cls){const e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e}
function addMissing(){if(!grid)return;const existing=new Set([...document.querySelectorAll('.headline,#news-grid .news-card,#escolas .news-card')].map(slug));for(const rec of records){if(existing.has(rec.slug))continue;const a=create('article',undefined,'news-card ed-extra'),body=create('div',undefined,'news-body'),meta=create('p',rec.categoria+' · '+rec.cidade+' · '+rec.data.split('-').reverse().join('/'),'news-meta'),h=create('h3'),link=create('a',rec.titulo);a.dataset.slug=rec.slug;a.dataset.cat=category(rec);a.dataset.city=rec.cidade_key||'regiao';link.href='/noticias/'+rec.slug+'.html';h.append(link);body.append(meta,h,create('p',rec.resumo||''));const img=rec.imagem;if(typeof img==='string'&&/^[a-zA-Z0-9_.-]+\.(?:jpg|jpeg|png|webp)$/i.test(img)&&!img.includes('..')){const f=create('figure',undefined,'news-thumb'),im=create('img');im.src='/images/'+img;im.alt=rec.img_alt||rec.titulo;im.loading='lazy';im.addEventListener('error',()=>f.remove());f.append(im);a.append(f);if(rec.imagem_credito)a.append(create('p',rec.imagem_credito,'img-caption'))}a.append(body);grid.append(a)}}
// Selo editorial: somente apresentação; categoria vem do registro original.
function normalizeTheme(v){return String(v||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase()}
function decorateTheme(card,rec){
 if(!rec||!rec.categoria)return;
 const meta=card.querySelector('.news-meta,.section-label');
 if(!meta||meta.querySelector('.pl-category-badge'))return;
 const label=String(rec.categoria).trim(),key=normalizeTheme(label);
 if(!label)return;
 const original=meta.textContent.trim(),parts=original.split(' · ');
 if(normalizeTheme(parts[0])===key)parts.shift();
 const rest=parts.join(' · ');
 const badge=create('span',label,'pl-category-badge');
 badge.dataset.theme=key.replace(/[^a-z0-9]+/g,'-');
 meta.classList.add('pl-category-meta');
 meta.replaceChildren(badge);
 if(rest)meta.append(document.createTextNode(' · '+rest));
}
function refreshTheme(card){if(card)decorateTheme(card,bySlug.get(slug(card)))}
const themeObserver=new MutationObserver(changes=>{
 const cards=new Set();
 for(const m of changes){
  const el=m.target.nodeType===1?m.target:m.target.parentElement;
  const card=el?.closest('.headline,.news-card');if(card)cards.add(card);
  for(const n of m.addedNodes){if(n.nodeType!==1)continue;if(n.matches('.headline,.news-card'))cards.add(n);for(const k of n.querySelectorAll('.headline,.news-card'))cards.add(k)}
 }
 for(const card of cards)refreshTheme(card);
});
for(const target of [$('home-content'),$('pl-busca-grade')])if(target)themeObserver.observe(target,{childList:true,subtree:true,characterData:true});
function decorate(main){
 for(const el of main){
  const rec=bySlug.get(slug(el));if(!rec)continue;
  const body=el.querySelector('.headline-body,.news-card-body,.news-body')||el;
  const lead=el.classList.contains('headline')?body.querySelector('.headline-lead'):[...body.children].find(e=>e.tagName==='P'&&!e.matches('.source,.byline,.img-caption,.news-meta'));
  if(lead)lead.classList.add('home-summary');
  // Hide only duplicate lengthy paragraphs in the feed, preserve source HTML and article pages.
  if(el.classList.contains('headline')){for(const p of body.querySelectorAll('.headline-lead'))p.hidden=p!==lead;
   let flag=body.querySelector('.home-archive-notice');if(!flag){flag=create('p','', 'home-archive-notice');body.prepend(flag)}flag.hidden=day===current;flag.textContent='Notícia de '+label(day)+' · consulte avisos atuais na aba Tempo.';
  }
  if(!body.querySelector('.home-actions')){const link=body.querySelector('h1 a,h3 a');if(link){const a=create('a','Ler notícia'),b=create('a','▶ Ouvir notícia','home-listen'),wrap=create('div',undefined,'home-actions');a.href=link.href;b.href=link.href+'#pl-audio';wrap.append(a,b);body.append(wrap)}}
  window.PortalHomeAudio?.decorate(el,rec,body,body.querySelector('.home-actions'));
  decorateTheme(el,rec);
 }
}
function render(){const dateEl=$('data-hoje');if(dateEl){dateEl.textContent=day.split('-').reverse().join('/');dateEl.title=label(day);}$('ed-date').textContent=(day===current?'Hoje · ':'Arquivo · ')+label(day);$('ed-picker').max=current;$('ed-picker').value=day;$('ed-next').disabled=day>=current;$('ed-today').disabled=day===current;
syncLed();if(!loaded)return;const main=[...document.querySelectorAll('.headline,#news-grid .news-card,#escolas .news-card')];for(const el of main)hide(el,!matches(bySlug.get(slug(el)),el));if(schools)hide(schools,!schools.querySelector('.news-card:not(.hidden)'));if(latest){for(const item of latest.querySelectorAll('.latest-list li'))hide(item,!matches(bySlug.get(slug(item)),item));hide(latest,!latest.querySelector('.latest-list li:not(.hidden)'))}
decorate(main);const count=records.filter(r=>matches(r,main.find(el=>slug(el)===r.slug)));window.PortalHomeAudio?.setSelection?.([day,cat,city].join('|'),count.map(r=>r.slug));window.PortalHomeAudio?.reconcile();const stamp=$('pl-last-update');if(stamp){const latestHour=records.filter(r=>r.data===day&&typeof r.hora==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(r.hora)).map(r=>r.hora).sort().pop();stamp.textContent=latestHour?'atualizado às '+latestHour:''}$('ed-count').textContent=count.length?count.length+' notícias nesta edição.':'Nenhuma notícia nesta edição com os filtros selecionados. Veja o dia anterior ou altere a data.';if(latest){const t=latest.querySelector('.section-title span');if(t)t.textContent=day===current?'Últimas notícias':'Notícias do arquivo'}if(note){note.textContent=(cat==='politica'?'POLÍTICA · Santa Catarina, Governo Federal e decisões relevantes para a região. ':'')+(count.length?'':'Nenhuma notícia para esta seleção.');note.hidden=!note.textContent.trim()}
const empty=$('home-empty');if(empty){empty.hidden=!!count.length;$('home-empty-title').textContent=day===current?'Ainda não há notícias nesta seleção':'Nenhuma notícia nesta seleção';$('home-empty-text').textContent='Escolha outra cidade ou consulte as edições anteriores.';}
 const bar=breaking?.closest('.breaking');if(bar){bar.hidden=!count.length;const lab=bar.querySelector('.breaking-label');if(lab)lab.textContent=day===current?'ÚLTIMAS':'ARQUIVO';}
 if(grid)hide(grid,!grid.querySelector('.news-card:not(.hidden)'));ticker=count.map(r=>r.titulo);idx=0;if(breaking)breaking.textContent=ticker[0]||'Nenhuma notícia nesta edição';document.documentElement.dataset.edReady='1';nav.forEach(b=>{const a=b.dataset.filter===cat;b.classList.toggle('active',a);b.setAttribute('aria-pressed',String(a))});document.querySelector('.main-nav a[href="#escolas"]')?.classList.toggle('active',cat==='escolas');if(select)select.value=city;
}
function setDay(d){if(!validDate(d)||d>current)return;day=d;const u=new URL(location.href);if(d===current)u.searchParams.delete('dia');else u.searchParams.set('dia',d);history.replaceState(null,'',u);render()}
async function fetchNews(){if(loading)return;loading=true;try{const r=await fetch('/noticias.json',{cache:'no-cache',signal:AbortSignal.timeout(12000)});if(!r.ok)throw Error();const d=await r.json();if(!Array.isArray(d)||!d.length||d.some(x=>!validDate(x.data)||!/^[a-z0-9-]+$/.test(x.slug)||typeof x.titulo!=='string')||new Set(d.map(x=>x.slug)).size!==d.length)throw Error();window.PortalHomeAudio?.refresh();records=d;bySlug=new Map(d.map(x=>[x.slug,x]));document.querySelectorAll('.ed-extra').forEach(e=>e.remove());addMissing();loaded=true;render();document.querySelectorAll('#pl-busca-grade .news-card').forEach(refreshTheme)}catch(e){if(!loaded){$('ed-count').textContent='Não foi possível carregar o arquivo. Atualize a página para tentar novamente.';if(breaking)breaking.textContent='Arquivo temporariamente indisponível'}}finally{loading=false}}
function clock(){const t=today();if(t!==current){const follow=day===current;current=t;if(follow)setDay(t);else render();fetchNews()}}
$('ed-prev').addEventListener('click',()=>setDay(shift(day,-1)));$('ed-next').addEventListener('click',()=>setDay(shift(day,1)));$('ed-today').addEventListener('click',()=>setDay(current));$('ed-picker').addEventListener('change',e=>setDay(e.target.value));
document.querySelector('.main-nav a[href="#escolas"]')?.addEventListener('click',e=>{e.preventDefault();cat='escolas';city='todas';syncCategoryURL();render();$('noticias')?.scrollIntoView({behavior:'smooth'})});
function syncCategoryURL(){const u=new URL(location.href);if(cat!=='todas')u.searchParams.set('categoria',cat);else u.searchParams.delete('categoria');history.replaceState(null,'',u)}
function resetHome(e){
 e?.preventDefault();cat='todas';city='todas';day=current;
 const u=new URL(location.href);for(const key of ['categoria','dia','busca'])u.searchParams.delete(key);u.hash='';history.replaceState(null,'',u);
 const search=$('pl-busca-input'),clear=$('pl-busca-limpar');if(search&&search.value){search.value='';if(clear)clear.click();search.blur()}
 render();window.scrollTo({top:0,behavior:'auto'});
}
nav.forEach(b=>b.addEventListener('click',e=>{if(b.dataset.filter==='todas'){resetHome(e);return}cat=b.dataset.filter;city='todas';syncCategoryURL();render();$('noticias')?.scrollIntoView({behavior:'smooth'})}));
document.querySelector('.masthead .logo[href="#inicio"]')?.addEventListener('click',resetHome);
// Links HTTPS universais: fallback normal em qualquer dispositivo.
// Android Chrome: encaminhamento explícito ao Instagram instalado, com fallback HTTPS.
for(const a of document.querySelectorAll('[data-pl-instagram]'))a.addEventListener('click',e=>{
 if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
 const ua=navigator.userAgent;
 if(/Android/i.test(ua)&&/Chrome\//i.test(ua)&&!/(; wv\)|Instagram|FBAN|FBAV|EdgA|OPR|SamsungBrowser)/i.test(ua)){
  e.preventDefault();
  location.href='intent://www.instagram.com/portal.livresom/#Intent;scheme=https;package=com.instagram.android;S.browser_fallback_url='+encodeURIComponent(a.href)+';end';
 }
});
select?.addEventListener('change',()=>{city=select.value;cat='todas';syncCategoryURL();render();$('noticias')?.scrollIntoView({behavior:'smooth'})});
$('home-previous')?.addEventListener('click',()=>setDay(shift(day,-1)));
const archiveToggle=$('pl-date-toggle'),archiveControls=$('pl-archive-controls');
archiveToggle?.addEventListener('click',()=>{if(!archiveControls)return;archiveControls.hidden=!archiveControls.hidden;archiveToggle.setAttribute('aria-expanded',String(!archiveControls.hidden));if(!archiveControls.hidden)$('ed-picker')?.focus()});
 let tickerPaused=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const br=breaking?.closest('.breaking');if(br){const b=create('button',tickerPaused?'▶':'Ⅱ','breaking-toggle');b.type='button';b.setAttribute('aria-label',tickerPaused?'Retomar manchetes':'Pausar manchetes');b.addEventListener('click',()=>{tickerPaused=!tickerPaused;b.textContent=tickerPaused?'▶':'Ⅱ';b.setAttribute('aria-label',tickerPaused?'Retomar manchetes':'Pausar manchetes')});br.append(b)}
 const led=$('led-track');if(led)led.innerHTML+=led.innerHTML;
const ledWrap=led?.closest('.led-ticker')||led?.parentElement?.parentElement;const ledStamp=(led?.textContent||'').match(/ATUALIZADO EM (\d{2})\/(\d{2})/i);function syncLed(){if(ledWrap){const same=ledStamp&&current.slice(5)===ledStamp[2]+'-'+ledStamp[1]&&day===current;ledWrap.hidden=!same;ledWrap.style.display=same?'':'none'}}
if(ledWrap){const b=create('button','Ⅱ','led-toggle');b.type='button';b.setAttribute('aria-label','Pausar letreiro');b.addEventListener('click',()=>{const paused=ledWrap.classList.toggle('led-paused');b.textContent=paused?'▶':'Ⅱ';b.setAttribute('aria-label',paused?'Retomar letreiro':'Pausar letreiro')});ledWrap.append(b)}
setInterval(()=>{if(!tickerPaused&&breaking&&ticker.length){idx=(idx+1)%ticker.length;breaking.textContent=ticker[idx]}},6000);setInterval(clock,1000);setInterval(fetchNews,300000);document.addEventListener('visibilitychange',()=>{if(!document.hidden){clock();fetchNews()}});
render();fetchNews();
async function mini(){try{const r=await fetch('/tempo-api.php?city=sombrio',{signal:AbortSignal.timeout(15000)}),d=await r.json();if(!r.ok||d.portal_stale)throw Error();const floor=Math.floor(Date.now()/3600000)*3600000,x=d.properties.timeseries.find(x=>Date.parse(x.time)>=floor);if(!x||Date.parse(x.time)>floor+3600000)throw Error();const t=x.data.instant.details.air_temperature;if(!Number.isFinite(t))throw Error();if($('mini-temp'))$('mini-temp').textContent=Math.round(t)+'°C';if($('mini-cond'))$('mini-cond').textContent='Previsão · Sombrio'}catch(e){if($('mini-temp'))$('mini-temp').textContent='—';if($('mini-cond'))$('mini-cond').textContent='Tempo indisponível · Sombrio'}}
if($('mini-temp')){mini();setInterval(mini,1800000);}
})();
