(()=>{
'use strict';
const nav=document.querySelector('header .main-nav,.masthead .main-nav');if(!nav)return;
const paths=['/','/?categoria=politica','/?categoria=amesc','/?categoria=policia','/?categoria=esporte','/?categoria=escolas','/tempo.html','/cidades.html','/horoscopo.html','/videos.html#videos','/videos.html#tv-amesc'];
const names=['Início','POLÍTICA','AMESC','Polícia','Esporte','Escolas','Tempo','Cidades','Horóscopo','Vídeos','TV AMESC'];
const icons=['M3 10l9-7 9 7v10h-6v-6H9v6H3z','M3 8l9-5 9 5M3 20h18M5 10v8m5-8v8m4-8v8m5-8v8','M12 21s7-6 7-12a7 7 0 1 0-14 0c0 6 7 12 7 12z M12 7a2 2 0 1 0 0 4 2 2 0 1 0 0-4','M12 22s8-3 8-11V5l-8-3-8 3v6c0 8 8 11 8 11z M9 12l2 2 4-4','M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M12 8l4 3-1 5h-6l-1-5z M12 3v5M3 10l5 1m8 0 5-1M6 19l3-3m6 0 3 3','M2 9l10-5 10 5-10 5z M6 11v7q6 4 12 0v-7M22 9v7','M8 7V3M3 12H1m3-8L2 2m10 2 2-2M5 16a6 6 0 1 1 10-5M8 20h11a4 4 0 1 0-1-8 6 6 0 0 0-11 2 3 3 0 0 0 1 6z','M3 21V8h7v13M10 21V3h11v18M6 12h1m7-5h3m-3 4h3m-3 4h3M1 21h22','M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5z','M3 5h18v14H3z M10 8l6 4-6 4z','M3 6h18v13H3z M8 2l4 4 4-4M8 22h8'];
const svg=d=>{const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.setAttribute('viewBox','0 0 24 24');s.setAttribute('aria-hidden','true');s.setAttribute('fill','none');s.setAttribute('stroke','currentColor');s.setAttribute('stroke-width','1.7');s.setAttribute('stroke-linecap','round');s.setAttribute('stroke-linejoin','round');const p=document.createElementNS(s.namespaceURI,'path');p.setAttribute('d',d);s.append(p);return s};
const isHome=!!document.getElementById('ed-picker');
let links=[...nav.querySelectorAll('.nav-link')];
if(!isHome){links=names.map((name,i)=>{const a=document.createElement('a');a.className='nav-link';a.href=paths[i];a.textContent=name;return a});nav.replaceChildren(...links)}
if(links.length!==11)return;
links.forEach((a,i)=>{a.prepend(svg(icons[i]));a.classList.add('pl-nav-item');if(i>=3)a.classList.add('pl-nav-extra')});
const more=document.createElement('button');more.type='button';more.className='pl-nav-more';more.setAttribute('aria-expanded','false');more.append(svg('M4 6h16M4 12h16M4 18h16'));const label=document.createElement('span');label.textContent='Mais';more.append(label);nav.append(more);nav.classList.add('pl-nav-ready');
function expanded(open){nav.classList.toggle('pl-nav-open',open);more.setAttribute('aria-expanded',String(open));label.textContent=open?'Fechar':'Mais'}
more.addEventListener('click',()=>expanded(!nav.classList.contains('pl-nav-open')));
nav.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('pl-nav-open')){expanded(false);more.focus()}});
function active(){if(!isHome){let i=paths.findIndex((p,j)=>j>=6&&new URL(p,location.origin).pathname===location.pathname&&(j<9||new URL(p,location.origin).hash===(location.hash||'#videos')));links.forEach((a,j)=>{a.classList.toggle('active',i===j);if(i===j)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')})}more.classList.toggle('active',links.slice(3).some(a=>a.classList.contains('active')))}
if(isHome)new MutationObserver(active).observe(nav,{subtree:true,attributes:true,attributeFilter:['aria-pressed']});window.addEventListener('hashchange',active);active();
})();