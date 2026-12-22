(()=>{
'use strict';
const nav=document.querySelector('header .main-nav,.masthead .main-nav');if(!nav)return;
const paths=['/','/?categoria=politica','/?categoria=policia','/?categoria=esporte','/colunistas.html','/cidades.html','/horoscopo.html','/tempo.html','/videos.html#tv-amesc','/brasil-e-mundo.html'];
const names=['Início','POLÍTICA','Polícia','Esporte','COLUNISTAS','Cidades','Horóscopo','Tempo','TV AMESC','Brasil e Mundo'];
const icons=['M3 10l9-7 9 7v10h-6v-6H9v6H3z','M3 8l9-5 9 5M3 20h18M5 10v8m5-8v8m4-8v8m5-8v8','M12 22s8-3 8-11V5l-8-3-8 3v6c0 8 8 11 8 11z M9 12l2 2 4-4','M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z M12 8l4 3-1 5h-6l-1-5z M12 3v5M3 10l5 1m8 0 5-1M6 19l3-3m6 0 3 3','M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z','M3 21V8h7v13M10 21V3h11v18M6 12h1m7-5h3m-3 4h3m-3 4h3M1 21h22','M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5z','M6 16a4 4 0 1 1 1-7.9A6 6 0 0 1 18.5 9 3.5 3.5 0 0 1 19 16h-3 M12 13l-3 5h4l-2 4','M3 6h18v13H3z M8 2l4 4 4-4M8 22h8','M12 2.5l8 4.6v9.3l-8 4.6-8-4.6V7.1z M12 9.2a2.8 2.8 0 1 0 0 5.6 2.8 2.8 0 0 0 0-5.6z'];
const svg=d=>{const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.setAttribute('viewBox','0 0 24 24');s.setAttribute('aria-hidden','true');s.setAttribute('fill','none');s.setAttribute('stroke','currentColor');s.setAttribute('stroke-width','1.7');s.setAttribute('stroke-linecap','round');s.setAttribute('stroke-linejoin','round');const p=document.createElementNS(s.namespaceURI,'path');p.setAttribute('d',d);s.append(p);return s};
const isHome=!!document.getElementById('ed-picker');
let links=[...nav.querySelectorAll('.nav-link')];
if(!isHome){links=names.map((name,i)=>{const a=document.createElement('a');a.className='nav-link';a.href=paths[i];a.textContent=name;return a});nav.replaceChildren(...links)}
if(links.length!==10)return;
links.forEach((a,i)=>{a.prepend(svg(icons[i]));a.classList.add('pl-nav-item');if(i!==0&&i!==1&&i!==3&&i!==4)a.classList.add('pl-nav-extra')});
const more=document.createElement('button');more.type='button';more.className='pl-nav-more';more.setAttribute('aria-expanded','false');more.setAttribute('aria-label','Mais opções do menu');const moreIcon=svg('M4 6h16M4 12h16M4 18h16');more.append(moreIcon);const label=document.createElement('span');label.textContent='Mais';more.append(label);nav.append(more);nav.classList.add('pl-nav-ready');
/* Ordem Maikon 14/12/2026 23:38: COLUNISTAS e Tempo trocam de lugar (Colunistas na 1a linha mobile, Tempo nos extras). Ordens 23:04/23:18: icone Videos removido (TV AMESC e a mesma area); no lugar dele entra COLUNISTAS, mesma posicao. */
/* Ordem Maikon 14/12/2026 22:26: ao tocar, o proprio botao Mais vira Fechar
   (icone X + rotulo) no mesmo lugar, imediatamente; tocar Fechar volta a Mais. */
function expanded(open){nav.classList.toggle('pl-nav-open',open);more.setAttribute('aria-expanded',String(open));more.setAttribute('aria-label',open?'Fechar menu':'Mais opções do menu');moreIcon.firstChild.setAttribute('d',open?'M6 6l12 12M18 6L6 18':'M4 6h16M4 12h16M4 18h16');label.textContent=open?'Fechar':'Mais'}
more.addEventListener('click',()=>expanded(!nav.classList.contains('pl-nav-open')));
nav.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('pl-nav-open')){expanded(false);more.focus()}});
function active(){if(!isHome){let i=paths.findIndex((p,j)=>(j>=4)&&new URL(p,location.origin).pathname===location.pathname&&(!new URL(p,location.origin).hash||new URL(p,location.origin).hash===(location.hash||'#tv-amesc')));links.forEach((a,j)=>{a.classList.toggle('active',i===j);if(i===j)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')})}more.classList.toggle('active',links.some(a=>a.classList.contains('pl-nav-extra')&&a.classList.contains('active')))}
if(isHome)new MutationObserver(active).observe(nav,{subtree:true,attributes:true,attributeFilter:['aria-pressed']});window.addEventListener('hashchange',active);active();
})();/* Rádio 100,7 persistente (ordem do Maikon 14/12/2026 20:31): o motor da rádio
   carrega em todas as páginas para ela continuar tocando ao trocar de página,
   em segundo plano, e pausar se outro áudio tocar. */
(()=>{if(window.PortalRadio||document.querySelector('script[src*="portal-radio.js"]'))return;const s=document.createElement('script');s.src='/portal-radio.js?v=20261214-radio2';s.defer=true;document.body.appendChild(s)})();

/* LivreSom: login unificado */
(()=>{if(document.querySelector('script[src*="portal-conta.js"]'))return;const s=document.createElement('script');s.src='/portal-conta.js?v=20261216-bmplay1';s.defer=true;document.body.appendChild(s)})();

/* LivreSom: pop-up de recibo novo para o admin, em qualquer página (inclusive feed). */
(()=>{if(document.querySelector('script[src*="portal-recibos-aviso.js"]'))return;const s=document.createElement('script');s.src='/portal-recibos-aviso.js?v=20261218-fundador1';s.defer=true;document.body.appendChild(s)})();

/* LivreSom: estatísticas agregadas, sem interferir na edição. */
(()=>{if(document.querySelector('script[src*="portal-metricas.js"]'))return;const s=document.createElement('script');s.src='/portal-metricas.js?v=20261216-metricas1';s.defer=true;document.body.appendChild(s)})();

/* LIA 22/12: resgate estritamente da página interna quando o navegador ainda executa leitor em cache antigo. */
(()=>{const article=document.querySelector('main article.artigo,main[data-pl-column-audio],main.report article'),c=document.querySelector('link[rel="canonical"]');
 if(!article||!c||!document.querySelector('meta[property="og:type"][content="article"]'))return;
 const u=new URL(c.href,location.href),p=u.pathname,alias=location.pathname==='/noticias/salvetti-gaivota.html'&&p==='/salvetti-gaivota.html';
 if(u.origin!==location.origin||(p!==location.pathname&&!alias)||!(/^\/(?:noticias|brasil-e-mundo)\/[a-z0-9-]+\.html$/.test(p)||/^\/[a-z0-9-]+\/coluna-[a-z0-9-]+\.html$/.test(p)||p==='/salvetti-gaivota.html'))return;
 const standard=document.querySelector('#pl-audio.pl-player-editorial');
 if(standard&&(document.querySelector('.qa-social,script[data-pl-conversa]')||document.querySelector('script[src*="/portal-leitor-compacto.js?v=3"]')))return;
 if(document.querySelector('script[data-pl-reader-recovery]'))return;
 const obsolete=document.querySelector('#pl-audio:not(.pl-player-editorial)');if(obsolete)obsolete.hidden=true;
 const reader=document.createElement('script');reader.dataset.plReaderRecovery='1';reader.src='/portal-leitor-compacto.js?v=3';reader.onerror=()=>{if(obsolete)obsolete.hidden=false;};document.head.append(reader);
})();
