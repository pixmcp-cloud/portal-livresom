'use strict';
(()=>{
const $=id=>document.getElementById(id),nav=document.querySelector('.wx-monitor-nav'),tabs=[...document.querySelectorAll('[data-wx-tab]')],panels=tabs.map(t=>$(t.dataset.wxTab));
if(!nav||tabs.length!==3||panels.some(p=>!p))return;
nav.setAttribute('role','tablist');
tabs.forEach((t,i)=>{t.id='wx-tab-'+i;t.setAttribute('role','tab');t.setAttribute('aria-controls',panels[i].id);panels[i].setAttribute('role','tabpanel');panels[i].setAttribute('aria-labelledby',t.id);});
let active='';
function select(id,{scroll=false,focus=false,hash=false}={}){
 if(!panels.some(p=>p.id===id))return;
 active=id;
 for(let i=0;i<tabs.length;i++){const on=panels[i].id===id;tabs[i].setAttribute('aria-selected',String(on));tabs[i].tabIndex=on?0:-1;panels[i].hidden=!on;if(on&&focus)tabs[i].focus();}
 if(id!=='ct-sat')$('ct-video')?.pause();
 else if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&!document.hidden)$('ct-video')?.play().catch(()=>{});
 if(id!=='rd-panel'&&$('rd-official')?.open)$('rd-official').open=false;
 if(hash)history.replaceState(null,'','#'+id);
 if(scroll)$(id).scrollIntoView({block:'start',behavior:'auto'});
}
tabs.forEach((t,i)=>{
 t.addEventListener('click',e=>{e.preventDefault();select(t.dataset.wxTab,{hash:true})});
 t.addEventListener('keydown',e=>{let j=e.key==='ArrowRight'?(i+1)%tabs.length:e.key==='ArrowLeft'?(i+tabs.length-1)%tabs.length:e.key==='Home'?0:e.key==='End'?tabs.length-1:null;if(j===null)return;e.preventDefault();select(tabs[j].dataset.wxTab,{focus:true,hash:true})});
});
document.querySelectorAll('[data-wx-open]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();select(a.dataset.wxOpen,{scroll:true,hash:true})}));
function handleHash(scroll){const p=panels.find(p=>p.id===location.hash.slice(1)||p.contains($(location.hash.slice(1))));if(p)select(p.id,{scroll});else if(!active)select('rd-panel');}
handleHash(false);if(location.hash&&active===location.hash.slice(1))requestAnimationFrame(()=>$(active).scrollIntoView({block:'start'}));
window.addEventListener('hashchange',()=>handleHash(true));
const mode=$('wx-mode'),notice=$('wx-notice'),exit=$('wx-exit-demo');
function state(){const demo=mode.value==='demo';exit.hidden=!demo;notice.dataset.kind=demo?'demo':notice.textContent.startsWith('Previsão por modelo')?'normal':'status';}
new MutationObserver(state).observe(notice,{childList:true,subtree:true,characterData:true});
mode.addEventListener('change',state);$('wx-demo').addEventListener('change',()=>{state();$('wx-hero').scrollIntoView({block:'start'})});
exit.addEventListener('click',()=>{mode.value='live';mode.dispatchEvent(new Event('change'));state()});state();
})();
