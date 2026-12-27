(() => {
  'use strict';
  const main = document.querySelector('main[data-pl-event-tickets]');
  if (!main && !document.getElementById('plz-dialog')) return;
  const clean = node => (node?.textContent || '').trim().replace(/\s+/g, ' ');
  const slug = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const canonical = main ? (document.querySelector('link[rel="canonical"]')?.href || location.href) : new URL('/shows.html',location.origin).href;
  const season = clean(main?.querySelector('.pl-kicker')).match(/(20\d\d)\s*\/\s*(20\d\d)/);
  let edition = season ? season[1].slice(-2) + ' / ' + season[2].slice(-2) : '';
  const W = 1280, H = 720;

  function info(card) {
    const heading = clean(card.querySelector('h3'));
    const tag = clean(card.querySelector('.pl-tag'));
    const dateBlock = card.querySelector('.pl-date');
    const date = dateBlock ? [clean(dateBlock.querySelector('b')), clean(dateBlock.querySelector('span'))].filter(Boolean).join(' ') : tag;
    const city = dateBlock ? tag : '';
    const detail = clean(card.querySelector('p:not(.pl-fonte)'));
    const extra = clean(card.querySelector('.pl-free, .pl-paid'));
    const actual = card.querySelector('img');
    const source = clean(card.querySelector('.pl-fonte'));
    const marker = (card.dataset.plEventStatus || '').trim().toUpperCase();
    const sold = /^(?:ingressos?\s+)?esgotados?[.!]?$/i.test(extra);
    const explicit = ['CANCELADO','ADIADO','ESGOTADO'].includes(marker) ? marker : '';
    const state = card.classList.contains('adiado-card') ? 'ADIADO' :
      card.classList.contains('pl-cancel') ? 'CANCELADO' : explicit || (sold ? 'ESGOTADO' : '');
    if (!heading || !date || !detail) return null;
    let anchor = card.id;
    if (!anchor) {
      // The event's identity does not depend on its position in the schedule.
      const id = 'evento-' + slug([heading, date, city].join(' '));
      anchor = id;
      let n = 2;
      while (card.ownerDocument.getElementById(anchor)) anchor = id + '-' + n++;
      card.id = anchor;
    }
    card.classList.add('pl-event-share-card');
    const url = new URL(canonical);
    url.hash = anchor;
    const stops = !dateBlock && !state ? detail.split(/\.\s+/).map(s => s.match(/^([^,]+),\s*(.+?),\s*(\d{1,2}\/\d{1,2})\s*(?:às\s*)?(.+?)[.]?$/)).filter(Boolean) : [];
    return {heading, date, city, detail, extra, state, actual: /ilustrativ[ao]|apresentação natalina no município/i.test(source) ? null : actual, source, url: url.href, stops: stops.length > 1 ? stops.slice(0, 2) : []};
  }

  function photoFor(element) {
    if (!element) return Promise.resolve(null);
    try {
      const url = new URL(element.currentSrc || element.getAttribute('src'), location.href);
      if (url.origin !== location.origin || !/^https?:$/.test(url.protocol)) return Promise.resolve(null);
      if (element.complete && element.naturalWidth > 0) return Promise.resolve(element);
      return new Promise(resolve => {
        const img = new Image();
        const done = value => { clearTimeout(timer); img.onload = img.onerror = null; resolve(value); };
        const timer = setTimeout(() => done(null), 2200);
        img.onload = () => done(img);
        img.onerror = () => done(null);
        img.src = url.href;
      });
    } catch { return Promise.resolve(null); }
  }

  let brandLayer;
  function ticketBrand() {
    if (brandLayer) return brandLayer;
    const img = new Image();
    img.src = '/images/logo-portal.png';
    // Composite only the white and red ink of the official asset into the
    // ticket, with transparency for its charcoal background and letter gaps.
    brandLayer = photoFor(img).then(source => {
      if (!source) return null;
      try {
        const layer = document.createElement('canvas');
        layer.width = source.naturalWidth; layer.height = source.naturalHeight;
        const ink = layer.getContext('2d', {willReadFrequently:true});
        if (!ink) return null;
        ink.drawImage(source,0,0);
        const pix = ink.getImageData(0,0,layer.width,layer.height);
        const data = pix.data;
        for (let i=0; i<data.length; i+=4) {
          const r=data[i], g=data[i+1], b=data[i+2];
          const red = r-Math.max(g,b) > 20;
          const amount = red ? (r-44)/153 : (Math.min(r,g,b)-46)/176;
          data[i+3] = Math.round(data[i+3]*Math.max(0,Math.min(1,amount)));
          data[i] = 255; data[i+1] = red ? 24 : 255; data[i+2] = red ? 34 : 255;
        }
        ink.putImageData(pix,0,0);
        return layer;
      } catch { return null; }
    });
    return brandLayer;
  }

  function rounded(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x+r,y);
    c.arcTo(x+w,y,x+w,y+h,r);
    c.arcTo(x+w,y+h,x,y+h,r);
    c.arcTo(x,y+h,x,y,r);
    c.arcTo(x,y,x+w,y,r);
    c.closePath();
  }
  function write(c, str, x, y, max, size, family, color, weight = 400) {
    let n = size;
    do { c.font = weight + ' ' + n + 'px ' + family; if (c.measureText(str).width <= max || n <= 11) break; n--; } while (true);
    c.fillStyle = color;
    c.fillText(str, x, y, max);
  }
  function wrap(c, str, width, limit) {
    const all = [];
    let buff = '';
    for (const w of str.split(/\s+/)) {
      if (buff && c.measureText(buff + ' ' + w).width > width) { all.push(buff); buff = w; }
      else buff = buff ? buff + ' ' + w : w;
    }
    if (buff) all.push(buff);
    if (all.length <= limit) return all;
    const a = all.slice(0, limit);
    while (a[limit-1] && c.measureText(a[limit-1]+'…').width > width) a[limit-1] = a[limit-1].slice(0,-1);
    a[limit-1] += '…';
    return a;
  }
  function cover(c, img, x, y, w, h) {
    const s = Math.max(w / img.naturalWidth, h / img.naturalHeight);
    const sw = w/s, sh = h/s;
    c.drawImage(img, (img.naturalWidth-sw)/2, (img.naturalHeight-sh)*.44, sw, sh, x, y, w, h);
  }
  function paintStamp(c, state) {
    const plate = document.createElement('canvas');
    plate.width = 920;
    plate.height = 244;
    const ink = plate.getContext('2d');
    if (!ink) return;
    const color = state === 'ADIADO' ? '#8d470d' : state === 'CANCELADO' ? '#b31230' : '#d01834';
    ink.fillStyle = '#fff6e8';
    ink.fillRect(0,0,920,244);
    ink.strokeStyle = color;
    ink.lineWidth = 14;
    rounded(ink,10,10,900,224,21);
    ink.stroke();
    ink.lineWidth = 4;
    rounded(ink,29,29,862,186,13);
    ink.stroke();
    ink.textAlign = 'center';
    write(ink,state,460,168,812,131,'Impact, Arial Black, sans-serif',color,900);
    // A little uneven ink, without sacrificing legibility at thumbnail size.
    ink.fillStyle = '#fff6e8';
    for (let i=0;i<103;i++) {
      const x=(i*89+11)%882+19, y=(i*47+5)%206+19;
      ink.fillRect(x,y,2+i%6,1+i%3);
    }
    c.save();
    c.translate(W/2,H/2);
    c.rotate(-.205);
    c.shadowColor='#060408aa'; c.shadowBlur=30; c.shadowOffsetY=8;
    c.drawImage(plate,-460,-122);
    c.restore();
  }

  function inviteRequest(mode) {
    return fetch('/conta.php?action=invite&mode='+mode,{
      mode:'same-origin',credentials:'same-origin',cache:'no-store',
      headers:{'X-LivreSom-Invite':'1'},signal:typeof AbortSignal?.timeout==='function'?AbortSignal.timeout(3200):undefined
    });
  }
  async function inviteProfile() {
    const response = await inviteRequest('identity');
    if (!response.ok) throw new Error('Perfil indisponível');
    const data = await response.json();
    const name = typeof data.name==='string' ? clean({textContent:data.name}).slice(0,100) : '';
    if (!name || name.includes('@')) throw new Error('Nome indisponível');
    let photo=null;
    if (data.photo === true) {
      let tmp;
      try {
        const r = await inviteRequest('photo');
        if (r.ok) {
          const blob=await r.blob();
          if (['image/png','image/jpeg','image/webp'].includes(blob.type) && blob.size<=600000) {
            tmp=URL.createObjectURL(blob);
            const img=new Image();img.src=tmp;await img.decode();
            if (img.naturalWidth>0) photo=img;
          }
        }
      } catch { /* A profile without a usable photo keeps its initials. */ }
      finally {if(tmp) URL.revokeObjectURL(tmp);}
    }
    return {name,photo};
  }
  function paintInvite(c, profile) {
    const {name,photo}=profile;
    c.save();
    c.fillStyle='#241e32ee';c.strokeStyle='#be98665f';c.lineWidth=1;
    rounded(c,103,569,600,60,11);c.fill();c.stroke();
    c.save();
    c.beginPath();c.arc(135,599,21,0,Math.PI*2);c.clip();
    if(photo) cover(c,photo,114,578,42,42);
    else {
      c.fillStyle='#7a5239';c.fillRect(114,578,42,42);c.textAlign='center';
      const initials=name.split(/\s+/).slice(0,2).map(s=>Array.from(s)[0]).join('').toUpperCase();
      write(c,initials,135,605,37,15,'Arial,sans-serif','#fff5df',800);
    }
    c.restore();
    write(c,'Convite de:',172,590,280,15,'Arial,sans-serif','#f1cb91',700);
    write(c,name,172,615,506,25,'Arial,sans-serif','#fff9ee',700);
    c.restore();
  }

  function render(event, img, brand, profile) {
    const canvas = document.createElement('canvas');
    canvas.width = W; canvas.height = H;
    const c = canvas.getContext('2d', {alpha:false});
    if (!c) throw new Error('Canvas indisponível');
    const sans = 'Arial,sans-serif', serif = 'Georgia,serif', ivory='#fff9ee', gold='#f1cb91', soft='#f2e6d3';
    const outer = c.createRadialGradient(935,95,42,690,325,760);
    outer.addColorStop(0,'#292740'); outer.addColorStop(1,'#0c0c12');
    c.fillStyle = outer; c.fillRect(0,0,W,H);
    c.save(); rounded(c,40,40,1200,640,33); c.clip();
    c.fillStyle='#171624'; c.fillRect(40,40,1200,640);
    if (img) { c.save(); c.globalAlpha=.82; cover(c,img,205,40,1035,640); c.restore(); }
    else {
      const glow=c.createRadialGradient(884,230,25,850,265,535);
      glow.addColorStop(0,'#3c3973'); glow.addColorStop(.75,'#25223d'); glow.addColorStop(1,'#171624');
      c.fillStyle=glow; c.fillRect(40,40,1200,640);
      c.strokeStyle='#e6bb8129';
      for(let i=0;i<8;i++) {c.lineWidth=i%2?1:2;c.beginPath();c.arc(840,405,114+i*32,Math.PI*1.04,Math.PI*1.96);c.stroke();}
      c.strokeStyle='#e6bb8155'; c.lineWidth=3;
      c.beginPath(); c.arc(843,285,31,0,2*Math.PI); c.stroke();
      c.beginPath(); c.moveTo(830,305); c.lineTo(790,365); c.quadraticCurveTo(784,377,800,383); c.lineTo(843,328); c.stroke();
    }
    const shade=c.createLinearGradient(45,0,1215,0);
    shade.addColorStop(0,'#151421');shade.addColorStop(.28,'#151421ea');shade.addColorStop(.50,'#15142165');shade.addColorStop(.85,'#15142140');shade.addColorStop(1,'#15142190');
    c.fillStyle=shade;c.fillRect(40,40,1200,640);
    const fade=c.createLinearGradient(0,370,0,680);
    fade.addColorStop(0,'#17152100');fade.addColorStop(1,'#171521');
    c.fillStyle=fade;c.fillRect(40,370,1200,310);
    const stub=c.createLinearGradient(0,40,0,680);
    stub.addColorStop(0,'#15151aee');stub.addColorStop(.50,'#15141c94');stub.addColorStop(1,'#15141c');
    c.fillStyle=stub;c.fillRect(985,40,255,640);
    c.strokeStyle='#e7bc8163';c.lineWidth=1;rounded(c,54,54,1172,612,22);c.stroke();
    if (brand) c.drawImage(brand,101,61,170,170*brand.height/brand.width);
    else {
      write(c,'P O R T A L',104,111,110,22,sans,ivory,800);
      write(c,'L I V R E S O M',224,111,160,22,sans,'#ff6b64',800);
    }
    write(c,'E V E N T O S  E  S H O W S',104,164,355,21,sans,gold,800);
    c.font='700 78px '+serif;
    const short=c.measureText(event.heading).width<855;
    const ht=short?[event.heading]:wrap(c,event.heading,850,2);
    if (ht.length===1) write(c,ht[0],97,263,864,100,serif,ivory,700);
    else ht.forEach((line,i)=>write(c,line,101,227+i*61,855,64,serif,ivory,700));

    if(event.stops.length>1) {
      event.stops.forEach((row,i)=>{
        const yy=320+i*77;
        c.fillStyle='#2b2231';c.strokeStyle='#eac28285';rounded(c,104,yy,96,54,9);c.fill();c.stroke();
        write(c,row[3],118,yy+34,71,25,sans,'#ffe0a8',800);
        write(c,row[1],216,yy+22,610,28,sans,ivory,750);
        const dt=row[2]+' · '+row[4].replace(/,\s*/g,' · ').replace(/^a partir/,'A partir').replace(/ · grátis$/,' · Grátis');
        write(c,dt,216,yy+51,645,22,sans,soft);
      });
    } else {
      const yy=ht.length>1?321:305;
      c.font='700 24px '+sans;
      const ww=Math.min(786, Math.max(112,c.measureText(event.date.toUpperCase()).width+38));
      c.fillStyle='#2b2231';c.strokeStyle='#eac28285';rounded(c,104,yy,ww,48,9);c.fill();c.stroke();
      write(c,event.date.toUpperCase(),121,yy+31,ww-32,24,sans,'#ffe0a8',800);
      if(event.city) write(c,event.city,104,yy+88,818,30,sans,ivory,750);
      c.font='400 23px '+sans;
      const body=event.detail+(event.extra ? ' · '+event.extra : '');
      const lines=wrap(c,body,812,event.city?4:5);
      lines.forEach((line,i)=>write(c,line,104,yy+(event.city?121:83)+i*30,817,23,sans,soft));
    }
    c.textAlign='center';
    write(c,event.state ? 'AVISO DA PROGRAMAÇÃO' : (edition?'EDIÇÃO DE VERÃO':'AGENDA DA REGIÃO'),1112,127,220,17,sans,'#ffe4b8',800);
    write(c,edition || 'LIVRESOM',1112,210,207,53,serif,'#ffe6b7',700);
    c.strokeStyle='#e3be88';c.beginPath();c.moveTo(1081,248);c.lineTo(1143,248);c.stroke();
    write(c,'SUL DE',1112,290,198,20,sans,soft);write(c,'SANTA CATARINA',1112,317,220,20,sans,soft);
    if (!event.state) write(c,'Bora?',1112,513,195,35,serif,'#ffda98',700);
    c.fillStyle='#d1ac7599';
    const bars=[2,4,1,3,2,1,3,4,1,2,4,2,3,1,2,4,3,1,2,2,3,4];
    const barWidth=bars.reduce((total,w)=>total+w,0)+(bars.length-1)*3;
    bars.reduce((x,w)=>{c.fillRect(x,545,w,33);return x+w+3;},1112-barWidth/2);
    write(c,'NÃO VALE COMO INGRESSO',1112,600,220,13,sans,'#e6ccab',600);
    write(c,'portal.livresom.com',1112,626,207,18,sans,'#f8d7a6',700);
    write(c,'By: Maikon Cristian',1112,650,210,19,sans,ivory,600);
    c.textAlign='left';
    c.strokeStyle='#d8ac6c94';c.setLineDash([5,5]);c.beginPath();c.moveTo(985,40);c.lineTo(985,680);c.stroke();c.setLineDash([]);
    for (const y of [39,681]) {c.beginPath();c.arc(985,y,22,0,Math.PI*2);c.fillStyle=outer;c.fill();c.strokeStyle='#b58d58';c.stroke();}
    c.restore();
    c.strokeStyle='#c79a64';rounded(c,40,40,1200,640,33);c.stroke();
    if (event.state) paintStamp(c,event.state);
    if (profile) paintInvite(c,profile);
    return canvas;
  }
  function png(event, img, brand, profile) {
    return new Promise(resolve=>render(event,img,brand,profile).toBlob(resolve,'image/png'));
  }

  const panel=document.createElement('dialog');
  panel.className='pl-ticket-dialog';
  panel.setAttribute('aria-labelledby','pl-ticket-heading');
  panel.innerHTML='<div class="pl-ticket-dialog-top"><h2 id="pl-ticket-heading">Compartilhar evento</h2><button class="pl-ticket-close" type="button" aria-label="Fechar prévia">×</button></div><p class="pl-ticket-status" role="status"></p><label class="pl-ticket-invite" hidden><input type="checkbox"><span>Convite de: incluir meu nome e foto do perfil na imagem</span></label><img class="pl-ticket-preview" hidden><p class="pl-ticket-note">Se o aplicativo não levar o link junto com a imagem, use “COPIAR LINK” e cole na mensagem.</p><div class="pl-ticket-options"><button class="pl-ticket-share-file" type="button" hidden>COMPARTILHAR</button><a class="pl-ticket-download" hidden>BAIXAR</a><button class="pl-ticket-copy" type="button">COPIAR LINK</button></div><label class="pl-ticket-manual" hidden>Link do evento<input type="text" readonly></label>';
  document.body.append(panel);
  const pick=s=>panel.querySelector(s);
  const status=pick('.pl-ticket-status'), preview=pick('.pl-ticket-preview'), download=pick('.pl-ticket-download'), share=pick('.pl-ticket-share-file'), manual=pick('.pl-ticket-manual');
  const inviteChoice=pick('.pl-ticket-invite'), inviteCheck=inviteChoice.querySelector('input');
  let ticket=null, file=null, blobURL='', version=0, opener=null, dialogId=0, inputs=null;
  function dispose() {
    if(blobURL) URL.revokeObjectURL(blobURL);
    blobURL='';file=null;share.hidden=true;download.hidden=true;preview.hidden=true;preview.removeAttribute('src');
  }
  pick('.pl-ticket-close').addEventListener('click',()=>panel.close());
  // Close only a backdrop click begun and released outside the card.
  let outsideDown=false;
  const outside=event=>{const r=panel.getBoundingClientRect();return event.target===panel&&(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)};
  panel.addEventListener('pointerdown',event=>{outsideDown=outside(event)});
  panel.addEventListener('click',event=>{if(outsideDown&&outside(event))panel.close();outsideDown=false});
  panel.addEventListener('close',()=>{if(panel.open) return; version++; dialogId++; dispose(); inputs=null; ticket=null; inviteCheck.checked=false; inviteChoice.hidden=true; if(opener?.isConnected) opener.focus({preventScroll:true}); opener=null;});
  function launch(data, button) {
    const opening=++dialogId;
    dispose();ticket=data;opener=button;manual.hidden=true;
    inviteCheck.checked=false;inviteChoice.hidden=true;
    inputs=Promise.all([photoFor(data.actual),ticketBrand()]);
    pick('#pl-ticket-heading').textContent=data.heading;
    pick('.pl-ticket-copy').hidden=false;pick('.pl-ticket-note').hidden=false;
    if(!panel.open)panel.showModal();
    inviteRequest('presence').then(r=>r.ok?r.json():null).then(result=>{
      if(opening===dialogId && panel.open && result?.available===true) inviteChoice.hidden=false;
    }).catch(()=>{});
    generate(false);
  }
  inviteCheck.addEventListener('change',()=>generate(inviteCheck.checked));
  async function generate(personalize) {
    if(!ticket || !inputs) return;
    const data=ticket, current=++version;
    // Invalidate the old image immediately; it cannot be shared while switching modes.
    dispose();
    status.textContent='Gerando a imagem do evento…';
    let profile=null;
    try {
      if(personalize) profile=await inviteProfile();
    } catch {
      if(current!==version) return;
      inviteCheck.checked=false;
    }
    try {
      const [source, brand]=await inputs;
      if(current!==version) return;
      let blob;
      try { blob=await png(data,source,brand,profile); }
      catch (error) { if (!source) throw error; blob=await png(data,null,brand,profile); }
      if(!blob && source) blob=await png(data,null,brand,profile);
      if(current!==version) return;
      if(!blob) throw new Error('PNG indisponível');
      const name=(slug(data.heading).slice(0,65)||'evento')+'-portal-livresom.png';
      file=new File([blob],name,{type:'image/png'});
      blobURL=URL.createObjectURL(blob);
      preview.src=blobURL;preview.alt='Ingresso digital de divulgação: '+data.heading;preview.hidden=false;
      download.href=blobURL; download.download=name; download.hidden=false;
      try {share.hidden=typeof navigator.share!=='function' || !navigator.canShare?.({files:[file]});} catch {share.hidden=true;}
      status.textContent=personalize && !profile?'Perfil indisponível. A imagem foi gerada sem nome e foto.':share.hidden?'Imagem pronta para baixar.':'Imagem pronta para compartilhar.';
    } catch {if(current===version) status.textContent='Não foi possível gerar a imagem neste navegador. O link do evento continua disponível.';}
  }
  share.addEventListener('click',async()=>{
    if(!file || !ticket) return;
    const open=version;
    const text=(ticket.state ? ticket.state+': ' : 'Bora? ')+ticket.heading+' · '+ticket.date+(ticket.city?' · '+ticket.city:'')+'\n'+ticket.detail+(ticket.extra?' · '+ticket.extra:'')+'\n'+ticket.url;
    try {
      // Include the URL in text as well so apps that drop the dedicated URL can retain it.
      await navigator.share({files:[file],title:ticket.heading,text});
    } catch(err) {if(open===version && err.name!=='AbortError') status.textContent='O aplicativo não aceitou a imagem. Você ainda pode baixar o ingresso e copiar o link.';}
  });
  pick('.pl-ticket-copy').addEventListener('click',async()=>{
    const open=version, url=ticket?.url;
    if(!url) return;
    try {await navigator.clipboard.writeText(url); if(open===version) status.textContent='Link do evento copiado.';}
    catch {if(open===version){manual.hidden=false;const field=manual.querySelector('input');field.value=url;field.focus();field.select();}}
  });
  // Portalzinho: fetch the current, public agenda and use exactly the same
  // original ticket renderer. No navigation, no model-generated event data.
  async function openFromPortalzinho(href, button) {
    if (!/^\/shows\.html\?convite=1#evento-[a-z0-9-]+$/.test(href)) return;
    const opening=++dialogId;
    version++; dispose(); ticket=null; inputs=null; opener=button;
    manual.hidden=true; inviteCheck.checked=false; inviteChoice.hidden=true;
    pick('.pl-ticket-copy').hidden=true;pick('.pl-ticket-note').hidden=true;
    pick('#pl-ticket-heading').textContent='Convite do evento';
    status.textContent='Consultando a programação atual…';
    if(!panel.open)panel.showModal();
    try {
      const response=await fetch('/shows.html',{credentials:'same-origin',cache:'no-store',mode:'same-origin',
        signal:typeof AbortSignal?.timeout==='function'?AbortSignal.timeout(8000):undefined});
      if(!response.ok)throw new Error('Agenda indisponível');
      const doc=new DOMParser().parseFromString(await response.text(),'text/html');
      if(opening!==dialogId||!panel.open)return;
      const agenda=doc.querySelector('main[data-pl-event-tickets]');
      if(!agenda)throw new Error('Agenda indisponível');
      const anchor=href.split('#')[1];
      const entry=Array.from(agenda.querySelectorAll('article.pl-card, article.pl-show')).map(info).find(data=>data&&new URL(data.url).hash==='#'+anchor);
      if(!entry||entry.state){status.textContent='Este evento mudou de situação ou não está mais na agenda atual. Nenhum convite foi gerado.';return}
      const dates=clean(agenda.querySelector('.pl-kicker')).match(/(20\d\d)\s*\/\s*(20\d\d)/);
      edition=dates?dates[1].slice(-2)+' / '+dates[2].slice(-2):'';
      launch(entry,button);
    } catch {
      if(opening===dialogId&&panel.open)status.textContent='Não foi possível consultar a agenda agora. Feche e tente novamente, sem sair da conversa.';
    }
  }
  window.LivreSomEventTicket=Object.freeze({open:openFromPortalzinho});
  if(!main)return;
  const directInvite=new URLSearchParams(location.search).get('convite')==='1';
  let requested=null;
  for (const card of main.querySelectorAll('article.pl-card, article.pl-show')) {
    const data=info(card);
    if (!data) continue;
    const tag=card.querySelector('.pl-tag');
    if(!tag) continue;
    const actions=document.createElement('div');
    actions.className='pl-event-actions';
    tag.before(actions);actions.append(tag);
    const btn=document.createElement('button');
    btn.type='button';btn.className='pl-event-share';
    btn.setAttribute('aria-label','Compartilhar evento: '+data.heading);
    btn.setAttribute('aria-haspopup','dialog');
    btn.innerHTML='Compartilhar Evento <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="m8.6 10.5 6.8-4m-6.8 7 6.8 4"/><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/></svg>';
    btn.addEventListener('click',()=>launch(data,btn)); actions.append(btn);
    if(directInvite&&!data.state&&card.id===location.hash.slice(1))requested={data,btn};
  }
  // Editorial cards created later receive their IDs before following a shared link.
  const anchor=location.hash.slice(1);
  if(anchor.startsWith('evento-')) requestAnimationFrame(()=>{document.getElementById(anchor)?.scrollIntoView({block:'start'});if(requested)launch(requested.data,requested.btn);});
})();

