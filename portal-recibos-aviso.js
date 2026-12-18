(()=>{'use strict';
/* Pop-up de recibo novo para o Maikon (admin), em qualquer página do Portal,
   inclusive no feed. Para quem não é admin a API responde 403 e nada aparece. */
if(window.__lsRecibosAviso)return;window.__lsRecibosAviso=true;
let csrf='',fila=[],mostrando=null,checando=false;
const dispensados=new Set(JSON.parse(sessionStorage.getItem('ls-recibos-dispensados')||'[]'));
function salvarDispensados(){try{sessionStorage.setItem('ls-recibos-dispensados',JSON.stringify([...dispensados]))}catch(e){}}
function el(tag,texto,css){const n=document.createElement(tag);if(texto)n.textContent=texto;if(css)n.style.cssText=css;return n}
function fechar(){const c=document.getElementById('ls-recibo-popup');if(c)c.remove();mostrando=null}
function mostrar(r){
 fechar();mostrando=r;
 const box=el('div',null,'position:fixed;right:14px;bottom:14px;z-index:2147483000;width:min(360px,calc(100vw - 28px));box-sizing:border-box;background:#fff;color:#16191f;border:2px solid #b10b19;border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.35);padding:16px;font:15px/1.45 system-ui,sans-serif');
 box.id='ls-recibo-popup';box.setAttribute('role','alertdialog');box.setAttribute('aria-label','Recibo novo gerado');
 const feed=r.frente!=='coluna';
 const comVaga=['topo','resumo','bom-dia','videos'].includes(r.frente);
 const titulos={topo:'🏆 Venda de banner do topo',tempo:'🌦️ Venda de patrocínio Tempo',horoscopo:'🔮 Venda de patrocínio Horóscopo','brasil-mundo':'🌎 Venda de patrocínio Brasil e Mundo',feed:'📣 Venda de publicidade no feed',resumo:'🎬 Venda do pacote Resumo do Dia','bom-dia':'☀️ Venda do pacote Bom Dia AMESC',esporte:'⚽ Venda de patrocínio Esporte',videos:'📺 Venda de patrocínio Vídeos/TV AMESC'};
 box.append(el('div',titulos[r.frente]||'🧾 Recibo novo gerado','font-size:17px;font-weight:900;margin-bottom:6px'));
 box.append(el('div',r.patrocinador+' · '+r.valor,'font-weight:700'));
 if(r.fundador)box.append(el('div','⭐ Patrocinador Fundador — preço travado por 6 meses da confirmação do pagamento, com prioridade de renovação.','color:#8a5a00;font-weight:800;margin:2px 0'));
 box.append(el('div',feed
  ?('Vendido por '+r.colunista+' · Portal fica com '+r.portal+' · comissão dele '+r.comissao+' · vencimento '+r.vencimento)
  :('Coluna de '+r.colunista+' · Portal fica com '+r.portal+' · vencimento '+r.vencimento),
  'color:#444;margin:2px 0 '+((r.composicao||feed)?'2px':'12px')));
 if(feed)box.append(el('div',r.status==='reserva_expirada'?'⌛ Reserva da vaga expirada (72h sem confirmação) — vaga liberada.':'⏳ Anúncio aguardando tua confirmação de pagamento para entrar no ar'+(comVaga?' · vaga reservada por 72h da venda.':'.'),'color:#8a5a00;font-weight:700;margin:0 0 12px'));
 if(r.composicao)box.append(el('div','Pagamento: '+r.composicao,'color:#444;margin:0 0 12px'));
 const acoes=el('div',null,'display:flex;gap:8px;flex-wrap:wrap');
 const btnCss='display:inline-block;padding:9px 13px;border-radius:8px;border:0;background:#b10b19;color:#fff;font:700 14px system-ui;text-decoration:none;cursor:pointer';
 const secCss='display:inline-block;padding:9px 13px;border-radius:8px;border:1px solid #b10b19;background:#fff;color:#b10b19;font:700 14px system-ui;text-decoration:none;cursor:pointer';
 const ver=el('a','Visualizar',btnCss);ver.href='/control-center/recibos.php?id='+encodeURIComponent(r.id);ver.target='_blank';ver.rel='noopener';
 const imp=el('a','Imprimir',secCss);imp.href='/control-center/recibos.php?id='+encodeURIComponent(r.id)+'&print=1';imp.target='_blank';imp.rel='noopener';
 const comp=el('button','↗ Compartilhar',btnCss);comp.type='button';comp.style.background='#128c4b';
 comp.addEventListener('click',async()=>{
  comp.disabled=true;const rotulo=comp.textContent;comp.textContent='Gerando link…';
  try{
   const resp=await fetch('/control-center/recibos.php',{method:'POST',credentials:'same-origin',cache:'no-store',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams({csrf:csrf,action:'share',id:r.id})});
   const j=await resp.json();
   if(!resp.ok||!j.url)throw new Error('falha');
   if(navigator.share){try{await navigator.share({title:j.titulo,text:j.texto,url:j.url})}catch(e){if(e&&e.name!=='AbortError')window.open('https://wa.me/?text='+encodeURIComponent(j.texto),'_blank','noopener')}}
   else window.open('https://wa.me/?text='+encodeURIComponent(j.texto),'_blank','noopener');
  }catch(e){alert('Não consegui gerar o link agora. Tente de novo.')}
  comp.disabled=false;comp.textContent=rotulo;
 });
 const visto=el('button','Marcar como visto',secCss);visto.type='button';
 visto.addEventListener('click',async()=>{
  visto.disabled=true;
  try{await fetch('/portal-recibos-api.php',{method:'POST',credentials:'same-origin',cache:'no-store',body:new URLSearchParams({csrf:csrf,action:'seen',id:r.id})})}catch(e){}
  fila=fila.filter(x=>x.id!==r.id);fechar();proximo();
 });
 const depois=el('button','Depois',secCss);depois.type='button';
 depois.addEventListener('click',()=>{dispensados.add(r.id);salvarDispensados();fechar()});
 acoes.append(ver,imp,comp,visto,depois);box.append(acoes);
 document.body.append(box);
}
function proximo(){
 if(mostrando)return;
 const r=fila.find(x=>!dispensados.has(x.id));
 if(r)mostrar(r);
}
async function checar(){
 if(checando||document.hidden)return;checando=true;
 try{
  const resp=await fetch('/portal-recibos-api.php',{credentials:'same-origin',cache:'no-store'});
  if(resp.ok){const j=await resp.json();csrf=j.csrf||csrf;fila=Array.isArray(j.unseen)?j.unseen:[];proximo()}
 }catch(e){}
 checando=false;
}
checar();
setInterval(checar,60000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)checar()});
window.addEventListener('pageshow',checar);
})();
