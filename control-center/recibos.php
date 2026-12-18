<?php
declare(strict_types=1);
/* Gerador de recibo de patrocínio de coluna (ordem do Maikon, 18/12/2026).
   Colunista gera o recibo da própria coluna; administrador vê todos.
   Cada recibo novo de colunista gera pop-up de aviso para o Maikon
   (portal-recibos-aviso.js), visível em qualquer página, inclusive no feed. */
try{$base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';headers_private();ls_session($cfg);define('LS_PRO_CONTEXT',true);require dirname(__DIR__).'/portal-profissional-lib.php';require dirname(__DIR__).'/portal-recibos-lib.php';$user=ls_current($cfg);$authors=$store->run(fn($s)=>$s['authors']);}catch(Throwable $e){http_response_code(503);exit('Área de recibos indisponível.');}
if(isset($_GET['compartilhado'])){
 $r=rec_by_token($base,(string)$_GET['compartilhado']);
 if($r===null){http_response_code(404);exit('Recibo não encontrado.');}
 header('Content-Type: text/html; charset=utf-8');header('X-Robots-Tag: noindex, nofollow');header('Cache-Control: no-store');
 /* Link compartilhado: quem recebe vê só este recibo, com Imprimir premium;
    Compartilhar e voltar à lista ficam só para quem está logado. */
 echo rec_render_html($r,($_GET['print']??'')==='1',null);exit;
}
if(!$user){header('Location: /conta.php?action=login&next=%2Fcontrol-center%2Frecibos.php',true,303);exit;}
$admin=pro_admin($user);$author=pro_author($user,$authors);
if(!$admin&&$author===null){http_response_code(403);header('Content-Type: text/html; charset=utf-8');echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Recibos · Portal LivreSom</title><style>body{font:16px system-ui;max-width:560px;margin:auto;padding:24px}a.btn,button{display:inline-block;background:#b10b19;color:#fff;padding:12px 18px;border:0;border-radius:8px;text-decoration:none;font-weight:700;font-size:16px;margin:6px 6px 0 0;cursor:pointer}</style><h1>Recibos são da área dos colunistas</h1><p>Você entrou como <strong>'.rec_h($user['email']??'').'</strong>, e essa conta não está vinculada a uma coluna do Portal.</p><p>Se você é colunista ou o administrador, saia e entre com a conta Google cadastrada no Portal.</p><form method="post" action="/conta.php?action=logout" style="display:inline"><input type="hidden" name="csrf" value="'.rec_h((string)$_SESSION['csrf']).'"><button type="submit">Sair e trocar de conta</button></form><a class="btn" href="/conta.php">Minha conta</a><a class="btn" href="/">Voltar ao Portal</a></html>';exit;}
$csrf=(string)$_SESSION['csrf'];$error='';
try{
 if($_SERVER['REQUEST_METHOD']==='POST'){
  pro_need(hash_equals($csrf,(string)($_POST['csrf']??'')),'Sessão inválida.');
  if(($_POST['action']??'')==='share'){
   $link=rec_share_link($base,$user,$authors,(string)($_POST['id']??''));
   header('Content-Type: application/json; charset=utf-8');header('Cache-Control: no-store');
   echo json_encode($link,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);exit;
  }
  if(($_POST['action']??'')==='preview'){
   /* Prévia (botão Visualizar ao lado do Gerar): valida e mostra o recibo
      exatamente como vai sair, sem gravar, sem número e sem pop-up. */
   $r=rec_montar($user,$authors,$_POST);
   header('Content-Type: text/html; charset=utf-8');header('Cache-Control: no-store');
   echo rec_render_html($r,false,null,array_merge($_POST,['csrf'=>$csrf]));exit;
  }
  pro_need(($_POST['action']??'')==='create','Ação inválida.');
  $r=rec_create($base,$user,$authors,$_POST);
  header('Location: /control-center/recibos.php?id='.rawurlencode($r['id']).'&novo=1',true,303);exit;
 }
 $id=(string)($_GET['id']??'');
 if($id!==''){
  $r=rec_get($base,$user,$authors,$id);
  if($r===null){http_response_code(404);exit('Recibo não encontrado.');}
  header('Content-Type: text/html; charset=utf-8');
  echo rec_render_html($r,($_GET['print']??'')==='1',(string)$_SESSION['csrf']);exit;
 }
 $rows=rec_list($base,$user,$authors);
}catch(DomainException $e){$error=$e->getMessage();$rows=rec_list($base,$user,$authors);}catch(Throwable $e){http_response_code(503);exit('Operação indisponível.');}
$autorForm=$author;
if($admin){
 $pedido=(string)($_GET['author']??'');
 if(isset($authors[$pedido]))$autorForm=$pedido;
 else{$autorForm=$author??array_key_first($authors);
  /* Admin sem escolha: abre já num colunista com cliente ativo publicado,
     para o patrocínio aparecer selecionável de cara (ex.: Patrola/Pimentel). */
  if(!rec_clientes_ativos((string)$autorForm))foreach($authors as $aid=>$a)if(rec_clientes_ativos($aid)){$autorForm=$aid;break;}}
}
$clientes=$autorForm!==null?rec_clientes_ativos($autorForm):[];
$tz=new DateTimeZone('America/Sao_Paulo');
$hoje=(new DateTimeImmutable('now',$tz))->format('Y-m-d');
$venc=(new DateTimeImmutable('now',$tz))->modify('+30 days')->format('Y-m-d');
header('Content-Type: text/html; charset=utf-8');
echo '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Recibos de patrocínio · Portal LivreSom</title><style>'
.'body{font:16px system-ui;background:#f4f5f7;color:#16191f;margin:0}header{background:#121722;color:#fff;padding:20px}main{max-width:900px;margin:auto;padding:18px}'
.'section{background:#fff;border:1px solid #d9dce2;border-radius:12px;padding:18px;margin:12px 0}h1,h2{margin:0 0 12px}'
.'label{display:block;margin:11px 0;font-weight:600}input,select{display:block;box-sizing:border-box;width:100%;padding:11px;border:1px solid #aaa;border-radius:7px;font:inherit;margin-top:4px}'
.'button,.btn{display:inline-block;background:#b10b19;color:#fff;border:0;border-radius:7px;padding:11px 16px;font:700 15px system-ui;cursor:pointer;text-decoration:none}'
.'.btn.sec{background:#fff;color:#b10b19;border:1px solid #b10b19;padding:8px 12px;font-size:14px}'
.'table{width:100%;border-collapse:collapse}td,th{padding:9px 7px;border-bottom:1px solid #e4e6ea;text-align:left;vertical-align:top}'
.'.scroll{overflow:auto}.error{color:#9b1320;font-weight:700}.novo{background:#fff3cd;border:1px solid #e6c34a;color:#6b5200;border-radius:20px;padding:1px 9px;font-size:12px;font-weight:800}'
.'.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:0 16px}.muted{color:#555;font-size:14px}'
.'#divisao-preview{background:#faf7f2;border:1px solid #e8ddc8;border-radius:9px;padding:11px 14px;margin:12px 0;line-height:1.55}'
.'#divisao-preview .linha{display:flex;justify-content:space-between;gap:12px}'
.'#divisao-preview .total{font-weight:800;font-size:17px;border-bottom:1px solid #e8ddc8;padding-bottom:5px;margin-bottom:5px}'
.'#divisao-preview .sobra{font-weight:800;border-top:1px solid #e8ddc8;padding-top:5px;margin-top:5px}'
.'input[readonly]{background:#eef0f3;color:#555;cursor:not-allowed;border-style:dashed}'
.'.valores{display:flex;gap:10px;flex-wrap:wrap;margin:6px 0 4px}'
.'.valores label{margin:0;flex:1;min-width:130px;position:relative}'
.'.valores input{position:absolute;opacity:0;pointer-events:none;width:1px;height:1px;padding:0;margin:0}'
.'.valores span{display:block;text-align:center;padding:14px 10px;border:2px solid #c8ccd4;border-radius:12px;font-weight:800;font-size:17px;cursor:pointer;background:#fff}'
.'.valores input:checked+span{border-color:#b10b19;background:#b10b19;color:#fff;box-shadow:0 6px 16px rgba(177,11,25,.35)}'
.'.valores input:focus-visible+span{outline:3px solid #121722;outline-offset:2px}'
.'.composicao{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}'
.'.vazio{background:#f7f8fa;border:1px dashed #c8ccd4;border-radius:10px;padding:20px;text-align:center;color:#444}'
.'button:disabled{background:#9aa0aa;cursor:not-allowed}'
.'.acoes-form{display:flex;gap:12px;flex-wrap:wrap;margin-top:14px}'
.'.acoes-form button{flex:1;min-width:200px;min-height:54px;border-radius:12px;font-size:17px;font-weight:800}'
.'#btn-gerar{background:linear-gradient(180deg,#d11425,#9c0a17);box-shadow:0 6px 16px rgba(177,11,25,.35)}'
.'#btn-visualizar{background:#fff;color:#121722;border:2px solid #121722;box-shadow:0 6px 16px rgba(18,23,34,.15)}'
.'input.invalido,select.invalido{border:2px solid #d11425!important;background:#fff1f2!important;box-shadow:0 0 0 3px rgba(209,20,37,.18)}'
.'.erro-campo{display:none;color:#b10b19;font-size:13.5px;font-weight:700;margin-top:4px}'
.'.erro-campo.mostrar{display:block}'
.'@media(prefers-color-scheme:dark){body{background:#10131a;color:#eef1f6}section{background:#171b23;border-color:#2c333f}'
.'input,select{background:#1f2530;color:#eef1f6;border-color:#3a4250}.muted{color:#aab3c0}td,th{border-bottom-color:#2c333f}'
.'#divisao-preview{background:#241f16;border-color:#4a3f28}#divisao-preview .total{border-bottom-color:#4a3f28}#divisao-preview .sobra{border-top-color:#4a3f28}'
.'input[readonly]{background:#141922;color:#9aa5b5;border-color:#3a4250}.valores span{background:#1f2530;border-color:#3a4250;color:#eef1f6}'
.'.valores input:checked+span{background:#b10b19;border-color:#ff6b76;color:#fff}.vazio{background:#1f2530;border-color:#3a4250;color:#c6cdd8}'
.'input.invalido,select.invalido{background:#3a1420!important;border-color:#ff4757!important}.erro-campo{color:#ff8a94}'
.'#btn-visualizar{background:#1f2530;color:#eef1f6;border-color:#eef1f6}}'
.'@media(max-width:560px){main{padding:10px}section{padding:14px}.acoes-form{flex-direction:column}.acoes-form button{width:100%;min-width:0}}'
.'</style></head><body><header><h1>Recibos de patrocínio</h1>'.($admin?'Todos os recibos das colunas':'Recibos da sua coluna').'</header><main>'
.'<p><a href="/conta.php">Minha conta</a> · <a href="/control-center/colunistas.php'.($admin?'':'?view=mine').'">'.($admin?'Control Center · Colunistas':'Minha coluna e financeiro').'</a> · <a href="/control-center/editorial.php">Escrever coluna</a></p>';
if($error)echo '<p class="error">'.rec_h($error).'</p>';
echo '<section><h2>Gerar recibo novo</h2>'
.'<p class="muted">Escolha o patrocínio ativo já publicado na coluna, o valor e a composição do pagamento. Modelo padrão do Portal: vigência de 30 dias, vencimento calculado, divisão automática de 70% para o colunista e 30% para o Portal.'.($admin?'':' Ao gerar, o Maikon recebe o aviso na hora.').'</p>';
if($admin){
 echo '<form method="get"><label>Colunista<select name="author" onchange="this.form.submit()">';
 foreach($authors as $a)echo '<option value="'.rec_h($a['id']).'"'.($autorForm===$a['id']?' selected':'').'>'.rec_h($a['name']).'</option>';
 echo '</select></label></form>';
}
if(!$clientes){
 echo '<div class="vazio">Nenhum cliente ativo publicado nesta coluna ainda.<br>'
 .'O recibo só é gerado para patrocínio já publicado e ativo no Portal — quando o patrocínio entrar no ar, o cliente aparece aqui para selecionar.</div></section>';
}else{
 echo '<form method="post" id="form-recibo" novalidate><input type="hidden" name="csrf" value="'.rec_h($csrf).'"><input type="hidden" name="action" id="acao-form" value="create">'
 .($admin?'<input type="hidden" name="author" value="'.rec_h($autorForm).'">':'')
 .'<label>Patrocínio (cliente ativo publicado na coluna)<select name="cliente" id="cliente" required>';
 foreach($clientes as $c){
  echo '<option value="'.rec_h($c['id']).'">'.rec_h($c['nome'])
  .($c['validade_ate']!==''?' · vigente até '.rec_data_br($c['validade_ate']):'').'</option>';
 }
 echo '</select><span class="erro-campo" id="erro-cliente"></span></label>'
 .'<label style="margin-bottom:2px">Valor do patrocínio</label>'
 .'<div class="valores" role="radiogroup" aria-label="Valor do patrocínio">'
 .'<label><input type="radio" name="valor_opcao" value="100"><span>R$ 100,00</span></label>'
 .'<label><input type="radio" name="valor_opcao" value="200" checked><span>R$ 200,00</span></label>'
 .'<label><input type="radio" name="valor_opcao" value="personalizado"><span>Personalizado</span></label>'
 .'</div>'
 .'<div id="valor-personalizado" hidden><label>Valor personalizado (R$)<input name="valor" id="valor" inputmode="decimal" placeholder="Ex.: 350,00"><span class="erro-campo" id="erro-valor"></span></label></div>'
 .'<div class="composicao">'
 .'<label>Parte do colunista em dinheiro (%)<input name="pct_dinheiro" id="pct-dinheiro" type="number" min="0" max="100" step="1" value="100" inputmode="numeric"><span class="erro-campo" id="erro-pct-dinheiro"></span></label>'
 .'<label>Parte do colunista em permuta (%) — automático<input id="pct-permuta" type="number" value="0" readonly tabindex="-1" aria-readonly="true" title="Calculado automático: 100% menos a parte em dinheiro"></label>'
 .'</div>'
 .'<div id="divisao-preview" aria-live="polite"></div>'
 .'<p class="muted" style="margin-top:0"><strong>Os 30% do Portal são sempre em dinheiro</strong> — a permuta sai só da parte do colunista (70%), e dinheiro + permuta somam sempre 100% dessa parte. Exemplo: recibo de R$ 200,00 com 50% de permuta = Portal R$ 60,00 em dinheiro + colunista R$ 70,00 em dinheiro e R$ 70,00 em permuta.</p>'
 .'<div class="grid">'
 .'<label>Início da vigência<input name="inicio" id="inicio" type="date" required value="'.$hoje.'"><span class="erro-campo" id="erro-inicio"></span></label>'
 .'<label>Vencimento<input name="vencimento" id="vencimento" type="date" required value="'.$venc.'"><span class="erro-campo" id="erro-vencimento"></span></label>'
 .'</div>'
 .'<div class="acoes-form"><button type="button" id="btn-visualizar">👁 Visualizar</button>'
 .'<button type="submit" id="btn-gerar">🧾 Gerar recibo</button></div></form></section>';
}
echo rec_financeiro_html($rows,$admin);
echo '<section><h2>'.($admin?'Recibos gerados':'Meus recibos').'</h2>';
if(!$rows)echo '<p class="muted">Nenhum recibo gerado ainda.</p>';
else{
 echo '<div class="scroll"><table><tr><th>Recibo</th>'.($admin?'<th>Colunista</th>':'').'<th>Patrocinador</th><th>Valor</th><th>Portal (30%)</th><th>Vencimento</th><th>Ações</th></tr>';
 foreach($rows as $r){
  echo '<tr><td>'.rec_h($r['numero']??'').($admin&&empty($r['visto_admin'])?' <span class="novo">NOVO</span>':'').'<br><span class="muted">'.rec_data_br(gmdate('Y-m-d',(int)$r['emissao']-10800)).'</span></td>'
  .($admin?'<td>'.rec_h($r['author_name']).'</td>':'')
  .'<td>'.rec_h($r['patrocinador']).'</td><td>'.rec_brl((int)$r['valor_centavos'])
  .(rec_comp($r)['permuta_centavos']>0?'<br><span class="muted">'.rec_h(rec_comp_texto($r)).'</span>':'').'</td><td>'.rec_brl((int)$r['portal_centavos']).'</td>'
  .'<td>'.rec_data_br((string)$r['vencimento']).'</td>'
  .'<td><a class="btn sec" href="/control-center/recibos.php?id='.rec_h($r['id']).'" target="_blank" rel="noopener">Visualizar</a> '
  .'<a class="btn sec" href="/control-center/recibos.php?id='.rec_h($r['id']).'&amp;print=1" target="_blank" rel="noopener">Imprimir</a> '
  .'<button type="button" class="btn sec rec-share-btn" data-id="'.rec_h($r['id']).'" style="background:#128c4b;color:#fff;border-color:#128c4b">↗ Compartilhar</button></td></tr>';
 }
 echo '</table></div>';
}
echo '</section></main>'.rec_share_js($csrf).'<script>'
.'(function(){var inicio=document.getElementById("inicio"),venc=document.getElementById("vencimento"),prev=document.getElementById("divisao-preview");'
.'if(!prev)return;'
.'var valorInput=document.getElementById("valor"),pers=document.getElementById("valor-personalizado");'
.'var pctDin=document.getElementById("pct-dinheiro"),pctPerm=document.getElementById("pct-permuta");'
.'function brl(c){return "R$ "+(c/100).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2})}'
.'function parse(v){v=(v||"").replace(/[^0-9.,]/g,"");if(v.indexOf(",")>=0)v=v.replace(/\\./g,"").replace(",",".");var n=parseFloat(v);return isNaN(n)?0:Math.round(n*100)}'
.'function opcao(){var r=document.querySelector("input[name=valor_opcao]:checked");return r?r.value:"200"}'
.'function total(){var o=opcao();return o==="100"?10000:(o==="200"?20000:parse(valorInput.value))}'
.'function clampPct(el){var n=parseInt(el.value,10);if(isNaN(n))n=0;return Math.max(0,Math.min(100,n))}'
.'function atualiza(){var o=opcao();pers.hidden=o!=="personalizado";valorInput.required=o==="personalizado";'
.'var pd=clampPct(pctDin),pp=100-pd;pctPerm.value=pp;'
.'var c=total(),p=Math.round(c*0.30),col=c-p,perm=Math.round(col*pp/100),colDin=col-perm;'
.'if(c>0){prev.innerHTML="<div class=\"linha total\"><span>Valor total do patrocínio</span><span>"+brl(c)+"</span></div>"'
.'+"<div class=\"linha\"><span>− 30% do Portal (sempre em dinheiro)</span><span>"+brl(p)+"</span></div>"'
.'+"<div class=\"linha sobra\"><span>Sobra pro colunista (70%)</span><span>"+brl(col)+"</span></div>"'
.'+"<div class=\"linha\"><span>&nbsp;&nbsp;em dinheiro ("+pd+"%)</span><span>"+brl(colDin)+"</span></div>"'
.'+"<div class=\"linha\"><span>&nbsp;&nbsp;em permuta ("+pp+"%, automático)</span><span>"+brl(perm)+"</span></div>";}'
.'else prev.textContent="Informe o valor personalizado para ver o total já descontando os 30% do Portal."}'
.'document.querySelectorAll("input[name=valor_opcao]").forEach(function(r){r.addEventListener("change",atualiza)});'
.'valorInput.addEventListener("input",atualiza);'
.'pctDin.addEventListener("input",atualiza);pctDin.addEventListener("change",atualiza);'
.'inicio.addEventListener("change",function(){if(!inicio.value)return;var d=new Date(inicio.value+"T12:00:00");d.setDate(d.getDate()+30);venc.value=d.toISOString().slice(0,10)});'
.'function marca(el,msg){el.classList.add("invalido");el.setAttribute("aria-invalid","true");var e=document.getElementById("erro-"+el.id);if(e){e.textContent=msg;e.classList.add("mostrar")}return false}'
.'function limpa(el){el.classList.remove("invalido");el.removeAttribute("aria-invalid");var e=document.getElementById("erro-"+el.id);if(e){e.textContent="";e.classList.remove("mostrar")}return true}'
.'function pctValido(el){return el.value.trim()!==""&&/^\d{1,3}$/.test(el.value.trim())&&+el.value>=0&&+el.value<=100}'
.'function validaCampo(el){'
.'if(el.id==="cliente")return el.value?limpa(el):marca(el,"Escolha o patrocínio ativo publicado na coluna.");'
.'if(el.id==="valor"){if(opcao()!=="personalizado")return limpa(el);return parse(el.value)>0?limpa(el):marca(el,"Informe um valor maior que zero, ex.: 350,00.");}'
.'if(el.id==="pct-dinheiro")return pctValido(el)?limpa(el):marca(el,"Percentual em dinheiro de 0% a 100%. A permuta completa sozinha.");'
.'if(el.id==="inicio")return el.value?limpa(el):marca(el,"Informe o início da vigência.");'
.'if(el.id==="vencimento"){'
.'if(!el.value)return marca(el,"Informe o vencimento.");'
.'if(inicio.value&&el.value<inicio.value)return marca(el,"O vencimento não pode ser antes do início da vigência.");'
.'if(inicio.value&&(new Date(el.value)-new Date(inicio.value))/86400000>366)return marca(el,"Vigência longa demais. Confira as datas.");'
.'return limpa(el)}'
.'return true}'
.'var campos=[document.getElementById("cliente"),valorInput,pctDin,inicio,venc].filter(Boolean);'
.'campos.forEach(function(el){el.addEventListener("input",function(){if(el.classList.contains("invalido"))validaCampo(el)});'
.'el.addEventListener("change",function(){if(el.classList.contains("invalido"))validaCampo(el)})});'
.'document.querySelectorAll("input[name=valor_opcao]").forEach(function(r){r.addEventListener("change",function(){validaCampo(valorInput)})});'
.'var form=document.getElementById("form-recibo"),acao=document.getElementById("acao-form");'
.'function validaTudo(){var primeiro=null;'
.'campos.forEach(function(el){if(!validaCampo(el)&&!primeiro)primeiro=el});'
.'if(primeiro){primeiro.focus();primeiro.scrollIntoView({behavior:"smooth",block:"center"});return false}'
.'return true}'
.'if(form)form.addEventListener("submit",function(ev){if(acao)acao.value="create";if(!validaTudo())ev.preventDefault()});'
.'var btnVis=document.getElementById("btn-visualizar");'
.'if(btnVis&&form)btnVis.addEventListener("click",function(){if(!validaTudo())return;if(acao)acao.value="preview";form.submit()});'
.'atualiza();'
.'})();</script></body></html>';
