/* Super Alpha V8 — campanha homologada por Maikon em 24/12/2026.
   Mascote persistente na home, com zoom por pinça e campanhas restantes independentes. */
(() => {
 'use strict';
 const slug='telemensagem-alpha-homenagem-ao-vivo-criancas-amesc';
 const url='/noticias/'+slug+'.html', root='/images/super-alpha-v8/';
 const zone='America/Sao_Paulo';
 const weekDay=new Intl.DateTimeFormat('en-US',{timeZone:zone,weekday:'short'});
 function pinActive(record, now=new Date()){
   return !!record?.fixado && (record.slug!==slug || ['Fri','Sat'].includes(weekDay.format(now)));
 }
 window.PortalAlphaSchedule=Object.freeze({slug,pinActive});
 function pinchSize(startWidth,startDistance,distance,maxWidth){
  const max=Math.max(48,maxWidth),min=Math.min(76,max);
  return Math.min(max,Math.max(min,startWidth*distance/Math.max(startDistance,1)));
 }
 window.PortalAlphaGestures=Object.freeze({pinchSize});
 if (!['/','/index.html'].includes(location.pathname)) return;
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const load=src=>new Promise((res,rej)=>{const img=new Image();img.onload=()=>res(img);img.onerror=rej;img.src=root+src;});
 let instance;
 function mount(banner){
  if(instance)return instance;
  const holder=document.createElement('div');holder.id='pl-super-alpha';holder.hidden=true;
  holder.setAttribute('aria-label','Telemensagem Alpha, publicidade interativa');
  const link=document.createElement('a');link.href=url;link.rel='sponsored';link.setAttribute('aria-label','Abrir matéria da Telemensagem Alpha');
  const sprite=document.createElement('span');sprite.className='pl-alpha-sprite';sprite.setAttribute('aria-hidden','true');
  const canvas=document.createElement('canvas');canvas.width=canvas.height=512;sprite.append(canvas);link.append(sprite);
  const close=document.createElement('button');close.type='button';close.className='pl-alpha-x';close.textContent='×';close.setAttribute('aria-label','Fechar mascote');
  holder.append(link,close);document.body.append(holder);
  const ctx=canvas.getContext('2d',{alpha:true}), images={}, rigs={}, capeRows={};
  let hero=null, phase=0,last=0,raf=0,yaw=0,pos=null,start=null,blocked=false,visible=false,closed=false,preload=false,pinch=null;
  const pointers=new Map();let docked=true;
  const wrap=a=>((a%(2*Math.PI))+2*Math.PI)%(2*Math.PI);
  const clamp=(n,min,max)=>Math.max(min,Math.min(max,n));
  function place(x,y){
   const w=Math.max(0,document.documentElement.clientWidth-holder.offsetWidth-20),h=Math.max(0,innerHeight-holder.offsetHeight-20);
   pos={x:clamp(x,10,w+10),y:clamp(y,10,h+10)};
   holder.style.transform='translate3d('+pos.x+'px,'+pos.y+'px,0)';
  }
  // Começa junto ao rodapé; afasta uma única vez se o banner normal for liberado.
  const dockSpace=()=>document.documentElement.clientWidth>1080||!banner.isConnected||!banner.offsetHeight?0:Math.min(Math.max(banner.offsetHeight+12,document.documentElement.clientWidth>560?170:130),innerHeight*.31);
  function avoidBanner(){if(!docked||!visible||!pos)return;let gap=dockSpace();if(gap>0)place(pos.x,Math.min(pos.y,innerHeight-holder.offsetHeight-12-gap));}
  if(window.ResizeObserver)new ResizeObserver(avoidBanner).observe(banner);
  const position=()=>{if(!holder.hidden)place(pos?.x??document.documentElement.clientWidth-holder.offsetWidth-12,pos?.y??innerHeight-holder.offsetHeight-12-dockSpace());};
  function resizeTo(w,cx,cy){
   docked=false;const max=Math.min(320,document.documentElement.clientWidth-20,innerHeight-20);
   holder.style.width=pinchSize(w,1,1,max)+'px';
   place(cx-holder.offsetWidth/2,cy-holder.offsetHeight/2);
   holder.dataset.size=String(holder.offsetWidth);
  }
  const waveAmount=time=>{const t=time%2.1;let e=Math.max(0,Math.min(1,t/.30,(2.1-t)/.38));e=e*e*(3-2*e);return Math.sin(t*2*Math.PI*1.3)*e;};
  function paint(time){
   let n=Math.round(wrap(yaw)/(Math.PI/8))%16;if(n===5)n=6;
   const im=n===0?hero:images[n]||hero;if(!ctx||!im)return;
   holder.dataset.view=String(n);holder.dataset.frame=String(Math.floor((time%2.1)*60));
   ctx.clearRect(0,0,512,512);
   const rig=rigs[n];if(reduced.matches||!rig){ctx.drawImage(im,0,0);sprite.classList.add('pl-alpha-ready');return;}
   const {base,hand,rect}=rig;const [x,y,px,py]=rect;
   ctx.drawImage(base,0,0);
   for(const [yy,outer,inner,w,side] of capeRows[n]||[]){
    const d=Math.sin(time*2.4+yy*.024+side*1.1)*3.8*w;
    const l=side?inner:Math.max(0,outer-5),r=side?Math.min(512,outer+6):inner;if(r-l<8)continue;
    ctx.clearRect(side?l:Math.max(0,l-5),yy,side?Math.min(512-l,r-l+5):r-Math.max(0,l-5),2);
    if(side)ctx.drawImage(base,l,yy,r-l,2,l,yy,r-l+d,2);
    else ctx.drawImage(base,l,yy,r-l,2,l+d,yy,r-l-d,2);
   }
   const angle=waveAmount(time)*(n>=7&&n<=14?-1:1)*Math.PI/180*(n===0?8:7);
   ctx.save();ctx.translate(px,py);ctx.rotate(angle);ctx.drawImage(hand,x-px,y-py);ctx.restore();
   sprite.classList.add('pl-alpha-ready');
  }
  function tick(ms){raf=0;if(!visible||document.hidden||closed)return;phase+=last?Math.min((ms-last)/1000,.05):0;last=ms;paint(phase);if(!reduced.matches)raf=requestAnimationFrame(tick);}
  function update(){if(raf)cancelAnimationFrame(raf);raf=0;last=0;if(visible&&!document.hidden&&!closed)raf=requestAnimationFrame(tick);}
  let metaPromise;
  function loadMeta(){return metaPromise||(metaPromise=Promise.all([fetch(root+'rig.json').then(r=>{if(!r.ok)throw Error();return r.json()}),fetch(root+'cape-rig.json').then(r=>{if(!r.ok)throw Error();return r.json()})]).then(([meta,cape])=>{Object.assign(capeRows,cape);return meta;}));}
  async function angleLoad(i){if(rigs[i])return;let n=String(i).padStart(2,'0');let meta=await loadMeta();let [base,hand,img]=await Promise.all([load('rig-base'+n+'.webp'),load('rig-hand'+n+'.webp'),i===0?Promise.resolve(hero):load('view'+n+'.webp')]);if(img)images[i]=img;rigs[i]={base,hand,rect:meta[i]};if(!raf)update();}
  function preloadAngles(){if(preload)return;preload=true;let queue=[1,15,2,14,3,13,4,12,6,11,7,10,8,9];(async()=>{for(let i=0;i<queue.length;i+=3)await Promise.allSettled(queue.slice(i,i+3).map(angleLoad));})();}
  function show(ad){
   // Called just once from the active campaign inventory. Later ads never hide Alpha.
   if(closed||visible||ad?.id!=='telemensagem-alpha')return;
   visible=true;holder.hidden=false;position();
   if(!hero)load('hero.webp').then(im=>{hero=im;update();angleLoad(0).catch(()=>{});if('requestIdleCallback' in window)requestIdleCallback(preloadAngles,{timeout:1200});else setTimeout(preloadAngles,350);})
    .catch(()=>{sprite.dataset.fallback='true';});
   update();
  }
  function distance(){const [a,b]=[...pointers.values()];return a&&b?Math.hypot(a.x-b.x,a.y-b.y):0;}
  function capture(e){try{link.setPointerCapture(e.pointerId);}catch(_){}}
  link.addEventListener('pointerdown',e=>{
   if(e.pointerType==='mouse'&&e.button!==0)return;
   if(!pointers.size){blocked=false;pinch=null;start={id:e.pointerId,x:e.clientX,y:e.clientY,px:pos.x,py:pos.y,lastX:e.clientX,drag:false,rotate:false};preloadAngles();}
   pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});capture(e);
   if(pointers.size===2){
    blocked=true;start=null;
    pinch={distance:Math.max(1,distance()),width:holder.offsetWidth,cx:pos.x+holder.offsetWidth/2,cy:pos.y+holder.offsetHeight/2};
    e.preventDefault();
   }else if(pointers.size>2){blocked=true;e.preventDefault();}
  });
  link.addEventListener('pointermove',e=>{
   if(!pointers.has(e.pointerId))return;
   pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
   if(pinch){e.preventDefault();if(pointers.size>=2){const max=Math.min(320,document.documentElement.clientWidth-20,innerHeight-20);resizeTo(pinchSize(pinch.width,pinch.distance,distance(),max),pinch.cx,pinch.cy);}return;}
   if(!start||start.id!==e.pointerId)return;
   let dx=e.clientX-start.x,dy=e.clientY-start.y;
   if(!start.drag&&Math.hypot(dx,dy)>5){blocked=true;start.drag=true;start.rotate=Math.abs(dx)>=Math.abs(dy)*.85;}
   if(!start.drag)return;e.preventDefault();
   if(start.rotate){yaw+=(e.clientX-start.lastX)*.035;start.lastX=e.clientX;if(reduced.matches)paint(phase);}
   else {docked=false;place(start.px+dx,start.py+dy);}
  });
  function end(e){
   if(!pointers.has(e.pointerId))return;
   pointers.delete(e.pointerId);
   if(start?.id===e.pointerId)start=null;
   if(!pointers.size)pinch=null;
   try{if(link.hasPointerCapture(e.pointerId))link.releasePointerCapture(e.pointerId);}catch(_){}
  }
  link.addEventListener('pointerup',end);link.addEventListener('pointercancel',e=>{blocked=true;end(e)});
  link.addEventListener('lostpointercapture',e=>{if(pointers.has(e.pointerId)){blocked=true;end(e);}});
  link.addEventListener('click',e=>{if(blocked&&e.detail!==0){e.preventDefault();}});
  link.addEventListener('dragstart',e=>e.preventDefault());link.addEventListener('contextmenu',e=>e.preventDefault());
  link.addEventListener('keydown',e=>{
   if(['+','=','-','_'].includes(e.key)){e.preventDefault();resizeTo(holder.offsetWidth*((e.key==='-'||e.key==='_') ? 0.85 : 1.15),pos.x+holder.offsetWidth/2,pos.y+holder.offsetHeight/2);return;}
   if(!['ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();preloadAngles();yaw+=(e.key==='ArrowLeft'?-1:1)*Math.PI/8;if(reduced.matches)paint(phase);
  });
  close.addEventListener('click',e=>{e.preventDefault();closed=true;visible=false;update();holder.remove();});
  window.addEventListener('resize',position);document.addEventListener('visibilitychange',update);
  instance={show};return instance;
 }
 window.PortalAlpha=Object.freeze({mount});
})();
