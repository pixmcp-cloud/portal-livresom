/* Capa suplementar: o feed, as rotas e o áudio oficiais continuam sendo a fonte. */
(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const root = get('pl-capa-galeria'), service = get('pl-capa-servicos');
  if (!root || !service || !['/', '/index.html'].includes(location.pathname)) return;
  const terms = get('pl-capa-emergencias'), utility = get('pl-capa-telefones');
  const play = get('pl-play-all'), state = get('pl-sequence-status');
  service.querySelector('.pl-capa-paineis').append(...[play,state].filter(Boolean));
  if(play)play.textContent='▶ Ouvir Todas as Notícias';
  const radio = document.querySelector('.pl-web-radio.pl-radio-banner');
  if(radio)service.after(radio, ...[get('pl-radio-feedback'),get('pl-radio-fallback')].filter(Boolean));
  if (utility && terms) utility.addEventListener('click', () => {
    terms.hidden = !terms.hidden;
    utility.setAttribute('aria-expanded', String(!terms.hidden));
  });
  const nav = document.querySelector('.main-nav.pl-nav-ready');
  if(nav){
    const labels=['inicio','politica','policia','esporte','colunistas','cidades','horoscopo','tempo','tv-amesc','brasil-e-mundo'];
    nav.querySelectorAll('.pl-nav-item').forEach((a,i)=>{if(labels[i])a.dataset.capaIcon=labels[i]});
    const more=nav.querySelector('.pl-nav-more');if(more)more.dataset.capaIcon='mais';
    for(const [text,icon,href] of [
      ['Shows','shows','/agenda.html#:~:text=Agenda%20%E2%80%94%20pr%C3%B3ximos%20eventos'],
      ['Agenda','agenda','/agenda.html'],['Praias','praias','/praias-mares-transito.html'],
      ['Trânsito','transito','/praias-mares-transito.html']
    ]){
      const a=document.createElement('a');a.textContent=text;a.href=href;a.className='nav-link pl-nav-item pl-nav-extra pl-capa-extra';a.dataset.capaIcon=icon;nav.append(a);
    }
  }
  const renameAlpha = () => {
    const title=document.querySelector('#news-grid .card-fixado h3 a[href*="telemensagem-alpha"]');
    const card=title?.closest('.card-fixado');
    if(!card) return;
    if(!card.classList.contains('pl-alpha-editorial'))card.classList.add('pl-alpha-editorial');
    if(title.textContent!=='Telemensagem Alpha: homenagens ao vivo')title.textContent='Telemensagem Alpha: homenagens ao vivo';
    const summary=card.querySelector('.home-summary');
    const intro='Em Sombrio e Balneário Gaivota, a equipe faz homenagens com música personalizada e carro decorado.';
    if(summary && summary.textContent!==intro)summary.textContent=intro;
    const actions=card.querySelector('.home-actions'), listen=card.querySelector('.home-audio-button');
    const read=actions?.querySelector('a:not(.home-share):not(.home-audio-button)');
    if(read?.textContent==='Ler notícia')read.textContent='Ler matéria';
    const share=actions?.querySelector('.home-share');
    if (share?.textContent === 'Compartilhar notícia') share.textContent = 'Compartilhar';
    if (actions && listen && listen.parentElement !== actions) actions.insertBefore(listen, share);
  };
  // A fixação e o áudio são montados independentemente do carrossel.
  // Se chegarem depois (cache/rede lenta, mudança de edição), reaplicar
  // somente o card Alpha, sem depender da próxima atualização da galeria.
  const alphaGrid=get('news-grid');
  let alphaFrame=0;
  function reconcileAlpha(){
    if(alphaFrame)return;
    alphaFrame=requestAnimationFrame(()=>{alphaFrame=0;renameAlpha()});
  }
  renameAlpha();
  if(alphaGrid && window.MutationObserver){
    const observer=new MutationObserver(records=>{
      if(records.some(record=>record.target===alphaGrid ||
        (record.target instanceof Element && record.target.closest('.card-fixado,.pl-alpha-editorial'))))reconcileAlpha();
    });
    observer.observe(alphaGrid,{childList:true,subtree:true,attributes:true,attributeFilter:['class']});
  }
  const zone = 'America/Sao_Paulo';
  const dateAt = date => {
    const p = new Intl.DateTimeFormat('en-CA',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(date);
    return ['year','month','day'].map(k=>p.find(i=>i.type===k).value).join('-');
  };
  const frame = root.querySelector('.pl-capa-item'), pos = root.querySelector('.pl-capa-pos');
  const prev = root.querySelector('[data-capa-nav=prev]'), next = root.querySelector('[data-capa-nav=next]');
  const pause = root.querySelector('[data-capa-nav=pause]');
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  let latest = [], regional = [], world = [], worldLoad, cards = [], index = 0, automatic = !media.matches, timer, start, frameTask, loading;
  const node = (tag, title, cls) => {
    const e = document.createElement(tag);
    if (title) e.textContent = title;
    if (cls) e.className = cls;
    return e;
  };
  const same = (value, rule) => {
    try {
      const u = new URL(value, location.origin);
      return u.origin===location.origin && !u.search && !u.hash && rule.test(u.pathname) ? u.pathname : '';
    } catch { return ''; }
  };
  const article = /^\/(?:noticias|brasil-e-mundo)\/[a-z0-9-]+\.html$/;
  const sections = /^\/(?:images\/)?[a-z0-9.-]+\.(?:webp|jpe?g|png)$/i;
  const imgPath = name => {
    const path = same(name?.startsWith?.('/') ? name : '/images/'+name, sections);
    // Evita a resposta 404 ainda armazenada pelo CDN para esta capa recuperada.
    return path === '/images/torres-10-totens-reconhecimento-facial-rs-atento-seguranca-verao.webp' ? path + '?v=20261219-servicos1' : path;
  };
  const edition = () => get('ed-picker')?.value;
  const active = () => {
    const u = new URL(location.href);
    const city = get('city-select')?.value;
    return document.documentElement.dataset.edReady === '1' &&
      edition() === dateAt(new Date()) && (!city || city === 'todas') &&
      !u.searchParams.has('categoria') && !get('pl-busca-input')?.value.trim() &&
      get('pl-busca-resultados')?.hidden !== false;
  };
  const banner = { url:'/brasil-e-mundo.html', title:'Brasil e Mundo', image:'/capa-brasil-e-mundo-20261214.webp', meta:'Fim da edição regional', divider:true };
  function update() {
    frameTask = 0;
    renameAlpha();
    const before = cards[index]?.url;
    if (!active()) { root.hidden=true; clearTimeout(timer); return; }
    const day=edition();
    const fresh=latest.filter(x=>x?.data===day && !x.fixado);
    const seen=new Set();
    regional=fresh.filter(x=>typeof x.slug==='string'&&/^[a-z0-9-]+$/.test(x.slug)&&!seen.has(x.slug)&&seen.add(x.slug))
      .map(x=>({url:'/noticias/'+x.slug+'.html',title:x.titulo,image:imgPath(x.imagem),meta:[x.cidade,x.hora].filter(Boolean).join(' · ')}))
      .filter(x=>typeof x.title==='string'&&x.title.trim());
    cards=regional.length?[...regional,banner,...world.filter(x=>x.day===day)]:[];
    const found=cards.findIndex(x=>x.url===before);
    index=found<0?0:found;
    root.hidden=!cards.length;
    if (!root.hidden && (found<0 || !frame.firstChild || frame.dataset.url!==cards[index]?.url)) paint();
    else if(!root.hidden) controls();
  }
  function schedule(){
    clearTimeout(timer);
    if(automatic&&!media.matches&&!document.hidden&&!root.hidden&&regional.length>1&&!root.contains(document.activeElement)){
      timer=setTimeout(()=>{index=(index+1)%cards.length;paint();},7000);
    }
  }
  function controls(){
    const item=cards[index];
    prev.disabled=index===0;
    next.disabled=index+1>=cards.length;
    pause.hidden=regional.length<2||media.matches;
    pause.textContent=automatic?'Pausar':'Retomar';
    pos.textContent=item?.divider?'Brasil e Mundo':index<regional.length?
      (index+1)+' de '+regional.length+' · Deslize para os lados':
      (index-regional.length)+' de '+(cards.length-regional.length-1)+' · Brasil e Mundo';
    schedule();
  }
  function paint() {
    const item=cards[index];if(!item)return;
    frame.dataset.url=item.url;
    const h=node('h2'), headline=node('a',item.title);headline.href=item.url;h.append(headline);
    const body=node('div',null,'pl-capa-item-texto'),actions=node('div',null,'pl-capa-acoes');
    const read=node('a',item.divider?'Abrir Brasil e Mundo':'Ler matéria');read.href=item.url;actions.append(read);
    if(!item.divider){
      const listen=node('button','▶ Ouvir matéria');listen.type='button';
      listen.addEventListener('click',()=>{
        const official=[...document.querySelectorAll('#news-grid .home-audio-button,#escolas .home-audio-button,.headline .home-audio-button')]
          .find(el=>same(el.getAttribute('href')?.split('#')[0],article)===item.url && !el.closest('.hidden'));
        if(official) official.click();
        else location.assign(item.url+'#pl-audio');
      });
      actions.append(listen);
    }
    body.append(node('p',item.meta,'pl-capa-editoria'),h,actions);
    frame.replaceChildren();
    if(item.image){
      const pic=node('img');pic.src=item.image;pic.alt=item.divider?'Brasil e Mundo':'';pic.width=1200;pic.height=600;pic.decoding='async';pic.addEventListener('error',()=>pic.remove(),{once:true});frame.append(pic);
    }
    frame.append(body);frame.setAttribute('aria-live',automatic?'off':'polite');
    controls();
    if(item.divider&&!worldLoad){
      worldLoad=fetch('/brasil-mundo.json',{cache:'no-cache',signal:AbortSignal.timeout(8000)})
        .then(r=>r.ok?r.json():[]).then(arr=>{
          const seen=new Set();
          const list=Array.isArray(arr)?arr.filter(x=>typeof x?.data==='string'):[];
          world=list.map(x=>({
            day:x.data.slice(0,10),
            url:same(x.url,article), title:x.titulo, image:imgPath(x.imagem), meta:'Brasil e Mundo'
          })).filter(x=>x.url&&x.title&&!seen.has(x.url)&&seen.add(x.url));
          update();
        }).catch(()=>{worldLoad=null;});
    }
  }
  function step(delta){automatic=false;const i=index+delta;if(i>=0&&i<cards.length){index=i;paint()}else controls();}
  prev.addEventListener('click',()=>step(-1));next.addEventListener('click',()=>step(1));
  pause.addEventListener('click',()=>{automatic=!automatic;if(automatic&&index===cards.length-1){index=0;paint()}else controls()});
  frame.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();step(e.key==='ArrowRight'?1:-1)});
  frame.addEventListener('touchstart', e => { if(e.touches.length===1)start=[e.touches[0].clientX,e.touches[0].clientY]; },{passive:true});
  frame.addEventListener('touchend', e => {
    const p=e.changedTouches[0];if(!p||!start)return;
    const dx=p.clientX-start[0],dy=p.clientY-start[1];start=null;
    if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.25)step(dx<0?1:-1);
  },{passive:true});
  frame.addEventListener('touchcancel',()=>{start=null},{passive:true});
  root.addEventListener('focusin',schedule);
  root.addEventListener('focusout',()=>requestAnimationFrame(schedule));
  document.addEventListener('visibilitychange',schedule);
  media.addEventListener('change',()=>{if(media.matches)automatic=false;controls()});
  function redraw(){if(!frameTask)frameTask=requestAnimationFrame(update);}
  const changes=new MutationObserver(redraw);
  for(const el of [get('ed-count'),get('pl-busca-resultados')])if(el)changes.observe(el,{childList:true,attributes:true,subtree:el.id==='ed-count'});
  get('pl-busca-input')?.addEventListener('input',redraw);get('city-select')?.addEventListener('change',redraw);
  window.addEventListener('popstate',redraw);
  async function refresh(){
    if(loading||document.hidden)return;
    loading=true;
    try {
      const res=await fetch('/noticias.json',{cache:'no-cache',signal:AbortSignal.timeout(8000)});
      if(res.ok){const data=await res.json();if(Array.isArray(data))latest=data;}
      update();
    } catch { /* Falha de rede não interfere com o feed oficial. */ }
    finally{loading=false}
  }
  refresh();
  setInterval(refresh,300000);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!latest.length)refresh()});

  /* O inventário, o tempo e o botão de fechar do rodapé continuam oficiais. */
  document.documentElement.classList.add('pl-capa-publicidade-aguarda');
  document.addEventListener('click',function liberacao(event){
    if(!event.isTrusted||!(event.target instanceof Element))return;
    const control=event.target.closest('a[href],button:not(:disabled),select,input,summary');
    if(!control||control.closest('dialog,.pl-banner-rodape'))return;
    document.documentElement.classList.remove('pl-capa-publicidade-aguarda');
    document.removeEventListener('click',liberacao,true);
  },true);
})();
