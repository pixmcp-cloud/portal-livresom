(()=>{
'use strict';
const shell=document.getElementById('rd-live-shell'),btn=document.getElementById('rd-expand'),frame=document.getElementById('rd-alt-frame'),city=document.getElementById('wx-city'),name=document.getElementById('rd-live-city'),link=document.getElementById('rd-alt-link');
if(!shell||!btn||!frame||!city)return;
let opened=false,locked=[],lastFocus=null;
function syncCity(){name.textContent=city.selectedOptions[0]?.textContent||'Sul de SC e norte do RS'}
city.addEventListener('change',syncCity);syncCity();
function open(){if(opened)return;opened=true;lastFocus=document.activeElement;shell.classList.add('rd-expanded');shell.setAttribute('role','dialog');shell.setAttribute('aria-modal','true');shell.setAttribute('aria-labelledby','rd-heading');document.body.classList.add('rd-scroll-lock');for(let p=shell;p&&p!==document.body;p=p.parentElement){for(const s of p.parentElement.children){if(s!==p&&!s.inert){s.inert=true;locked.push(s)}}}btn.setAttribute('aria-expanded','true');btn.setAttribute('aria-label','Fechar mapa ampliado');btn.querySelector('span').textContent='Fechar mapa';btn.focus()}
function close(){if(!opened)return;opened=false;shell.classList.remove('rd-expanded');shell.removeAttribute('role');shell.removeAttribute('aria-modal');shell.removeAttribute('aria-labelledby');document.body.classList.remove('rd-scroll-lock');for(const s of locked)s.inert=false;locked=[];btn.setAttribute('aria-expanded','false');btn.setAttribute('aria-label','Expandir mapa');btn.querySelector('span').textContent='Expandir mapa';lastFocus?.focus()}
btn.hidden=false;btn.addEventListener('click',()=>opened?close():open());
document.addEventListener('keydown',e=>{if(opened&&e.key==='Escape'){e.preventDefault();close()}});
window.addEventListener('pagehide',close);
window.addEventListener('message',e=>{if(e.origin!=='https://weatherscope.com'||e.source!==frame.contentWindow||e.data?.type!=='ws-embed-state'||!link)return;const {lat,lon,zoom,layer}=e.data;if(!Number.isFinite(lat)||Math.abs(lat)>90||!Number.isFinite(lon)||Math.abs(lon)>180||!Number.isFinite(zoom)||zoom<1||zoom>18)return;const u=new URL('https://weatherscope.com/embed/map');u.search=new URLSearchParams({lat,lon,zoom,layer:typeof layer==='string'&&/^[a-z-]+$/.test(layer)?layer:'radar',theme:'light',controls:1,timeline:1});link.href=u.href});
})();