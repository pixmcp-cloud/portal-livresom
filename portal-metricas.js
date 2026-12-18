(()=>{'use strict';if(window.LivreSomMetrics)return;window.LivreSomMetrics=true;
let sid;try{sid=sessionStorage.getItem('ls-metric-session');if(!/^[a-f0-9]{32}$/.test(sid||'')){sid=Array.from(crypto.getRandomValues(new Uint8Array(16)),n=>n.toString(16).padStart(2,'0')).join('');sessionStorage.setItem('ls-metric-session',sid)}}catch{return}
let path=location.pathname;if(path==='/index.html')path='/';if(path!=='/'&&!/^\/(?:[a-z0-9][a-z0-9-]*\/)?[a-z0-9][a-z0-9-]*\.html$/.test(path))return;
function send(event,section=''){const body=JSON.stringify({event,path,section,session:sid});fetch('/portal-metricas.php',{method:'POST',headers:{'Content-Type':'application/json'},credentials:'omit',cache:'no-store',keepalive:true,body}).catch(()=>{})}
if(document.visibilityState==='visible')send('view');else document.addEventListener('visibilitychange',function visible(){if(document.visibilityState==='visible'){document.removeEventListener('visibilitychange',visible);send('view')}});
if(path==='/'){const sec=new URLSearchParams(location.search).get('categoria');if(['politica','policia','esporte'].includes(sec))send('filter',sec);}
document.addEventListener('click',e=>{if(!e.isTrusted)return;const t=e.target.closest?.('a,button');if(!t)return;if(path==='/'&&t.matches('.main-nav [data-filter]')&&['politica','policia','esporte'].includes(t.dataset.filter)){send('filter',t.dataset.filter);return;}if(t.matches('.whatsapp-share,.report-share,[data-share],button[data-copy-link]')&&/^\/[a-z0-9-]+\/[a-z0-9-]+\.html$/.test(path)&&!path.endsWith('/index.html'))send('share');
/* Cliques na publicidade dos colunistas (desempenho no painel adm +
   GA4): banner grande, rodapé da coluna e WhatsApp do patrocinador.
   Só agregado: colunista, patrocinador e página. */
const reservados=['noticias','brasil-e-mundo','patrocinador','cidades','videos','audios','images','og'];
const seg=path.split('/')[1]?.replace(/\.html$/,'');
const colunista=seg&&!reservados.includes(seg)?seg:'';
const href=t.getAttribute?.('href')||'';
const patr=href.match(/\/patrocinador\/([a-z0-9-]+)\.html/)?.[1]||'';
let adEvent='',adGa='',sponsor=patr;
if(t.matches('.cl-patrocinio-banner')&&patr){adEvent='ad_banner';adGa='clique_banner_coluna';}
else if(colunista&&t.closest('.pl-banner-rodape')&&patr){adEvent='ad_rodape';adGa='clique_rodape_coluna';}
else if(path.startsWith('/patrocinador/')&&/wa\.me\//.test(href)){adEvent='ad_whatsapp';adGa='clique_whatsapp_patrocinador';sponsor=path.split('/')[2]?.replace(/\.html$/,'')||'';}
if(adEvent&&sponsor){send(adEvent,sponsor);try{window.gtag?.('event',adGa,{colunista:colunista||'(pagina do patrocinador)',patrocinador:sponsor,pagina:path});}catch{}}
},{capture:true,passive:true});
})();