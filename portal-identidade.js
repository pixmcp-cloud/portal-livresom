(()=>{'use strict';
const root=document.documentElement,key='portal-livresom-theme';
root.classList.add('pl-public-internal');
const read=()=>{try{const v=localStorage.getItem(key);return ['light','dark','diversity'].includes(v)?v:'light'}catch(e){return 'light'}};
const next={light:'dark',dark:'diversity',diversity:'light'},label={light:'Ativar tema escuro',dark:'Ativar Modo Diversidade',diversity:'Ativar tema claro'},metaColor={light:'#ffffff',dark:'#08090b',diversity:'#fff8fb'};
function apply(mode){root.dataset.portalTheme=mode;const m=document.querySelector('meta[name="theme-color"]');if(m)m.content=metaColor[mode];const b=document.getElementById('pl-theme-toggle');if(b){b.title=label[mode];b.setAttribute('aria-label',label[mode]);b.querySelectorAll('[data-next]').forEach(i=>i.hidden=i.dataset.next!==next[mode]);}}
apply(read());
function setup(){
 const h=document.querySelector('header.masthead');if(!h)return;
 const img=h.querySelector('.logo img');if(img){img.src='/logo-quadrado.webp?v=0a2ff502';}
 const logoRow=h.querySelector('.logo-row');
 if(logoRow&&!logoRow.querySelector('.tagline')){const p=document.createElement('p');p.className='tagline';p.textContent='O jornal do sul de Santa Catarina — região da AMESC';logoRow.append(p);}
 let top=h.querySelector('.masthead-top');
 if(!top){top=document.createElement('div');top.className='masthead-top';h.prepend(top);}
 const date=document.createElement('span');date.className='pl-global-date';date.textContent=new Intl.DateTimeFormat('pt-BR',{timeZone:'America/Sao_Paulo',day:'2-digit',month:'2-digit',year:'numeric'}).format(new Date())+' · AMESC';
 top.append(date);
 const b=document.createElement('button');b.type='button';b.id='pl-theme-toggle';b.className='pl-global-theme-toggle';
 const icons={dark:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M20.9 13.35A9 9 0 0 1 10.65 3.1 9 9 0 1 0 20.9 13.35Z"/></svg>',diversity:'<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path stroke="#e44853" d="M2 18a10 10 0 0 1 20 0"/><path stroke="#e88a24" d="M5 18a7 7 0 0 1 14 0"/><path stroke="#c69b00" d="M8 18a4 4 0 0 1 8 0"/><path stroke="#238649" d="M11 18a1 1 0 0 1 2 0"/><path stroke="#3975cc" d="M3 21h8"/><path stroke="#8d42bd" d="M13 21h8"/></svg>',light:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"/></svg>'};
 for(const [mode,svg] of Object.entries(icons)){const span=document.createElement('span');span.dataset.next=mode;span.className='pl-global-theme-icon';span.innerHTML=svg;b.append(span);}
 top.append(b);b.addEventListener('click',()=>{const mode=next[root.dataset.portalTheme]||'light';apply(mode);try{localStorage.setItem(key,mode)}catch(e){}});
 let m=document.querySelector('meta[name="theme-color"]');if(!m){m=document.createElement('meta');m.name='theme-color';document.head.append(m);}
 apply(root.dataset.portalTheme);
}
document.addEventListener('DOMContentLoaded',setup,{once:true});
window.addEventListener('storage',e=>{if(e.key===key||e.key===null)apply(read())});
window.addEventListener('pageshow',()=>apply(read()));
})();