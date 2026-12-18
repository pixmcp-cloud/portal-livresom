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
 echo rec_render_html($r,($_GET['print']??'')==='1',(string)$_SESSION['csrf']);exit;
}
if(!$user){header('Location: /conta.php?action=login&next=%2Fcontrol-center%2Frecibos.php',true,303);exit;}
$admin=pro_admin($user);$author=pro_author($user,$authors);
if(!$admin&&$author===null){http_response_code(403);exit('Acesso restrito a colunistas e ao administrador.');}
$csrf=(string)$_SESSION['csrf'];$error='';
try{
 if($_SERVER['REQUEST_METHOD']==='POST'){
  pro_need(hash_equals($csrf,(string)($_POST['csrf']??'')),'Sessão inválida.');
  if(($_POST['action']??'')==='share'){
   $link=rec_share_link($base,$user,$authors,(string)($_POST['id']??''));
   header('Content-Type: application/json; charset=utf-8');header('Cache-Control: no-store');
   echo json_encode($link,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);exit;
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
.'#divisao-preview{background:#faf7f2;border:1px solid #e8ddc8;border-radius:9px;padding:11px 14px;margin:12px 0}'
.'@media(max-width:560px){main{padding:10px}section{padding:14px}}'
.'</style></head><body><header><h1>Recibos de patrocínio</h1>'.($admin?'Todos os recibos das colunas':'Recibos da sua coluna').'</header><main>'
.'<p><a href="/conta.php">Minha conta</a> · <a href="/control-center/colunistas.php'.($admin?'':'?view=mine').'">'.($admin?'Control Center · Colunistas':'Minha coluna e financeiro').'</a> · <a href="/control-center/editorial.php">Escrever coluna</a></p>';
if($error)echo '<p class="error">'.rec_h($error).'</p>';
echo '<section><h2>Gerar recibo novo</h2>'
.'<p class="muted">Modelo padrão do Portal: vigência de 30 dias, vencimento calculado, divisão automática de 70% para o colunista e 30% para o Portal.'.($admin?'':' Ao gerar, o Maikon recebe o aviso na hora.').'</p>'
.'<form method="post"><input type="hidden" name="csrf" value="'.rec_h($csrf).'"><input type="hidden" name="action" value="create">';
if($admin){
 echo '<label>Colunista<select name="author" required>';
 foreach($authors as $a)echo '<option value="'.rec_h($a['id']).'"'.($author===$a['id']?' selected':'').'>'.rec_h($a['name']).'</option>';
 echo '</select></label>';
}
echo '<div class="grid">'
.'<label>Patrocinador (quem pagou)<input name="patrocinador" maxlength="120" required placeholder="Ex.: Patrola Lanches"></label>'
.'<label>Valor total (R$)<input name="valor" id="valor" inputmode="decimal" required placeholder="200,00"></label>'
.'<label>Início da vigência<input name="inicio" id="inicio" type="date" required value="'.$hoje.'"></label>'
.'<label>Vencimento<input name="vencimento" id="vencimento" type="date" required value="'.$venc.'"></label>'
.'</div>'
.'<label>Página do patrocinador no Portal (opcional)<input name="pagina" maxlength="160" placeholder="/patrocinador/nome.html"></label>'
.'<div id="divisao-preview" aria-live="polite">Informe o valor para ver a divisão 70/30.</div>'
.'<button type="submit">🧾 Gerar recibo</button></form></section>';
echo rec_financeiro_html($rows,$admin);
echo '<section><h2>'.($admin?'Recibos gerados':'Meus recibos').'</h2>';
if(!$rows)echo '<p class="muted">Nenhum recibo gerado ainda.</p>';
else{
 echo '<div class="scroll"><table><tr><th>Recibo</th>'.($admin?'<th>Colunista</th>':'').'<th>Patrocinador</th><th>Valor</th><th>Portal (30%)</th><th>Vencimento</th><th>Ações</th></tr>';
 foreach($rows as $r){
  echo '<tr><td>'.rec_h($r['numero']??'').($admin&&empty($r['visto_admin'])?' <span class="novo">NOVO</span>':'').'<br><span class="muted">'.rec_data_br(gmdate('Y-m-d',(int)$r['emissao']-10800)).'</span></td>'
  .($admin?'<td>'.rec_h($r['author_name']).'</td>':'')
  .'<td>'.rec_h($r['patrocinador']).'</td><td>'.rec_brl((int)$r['valor_centavos']).'</td><td>'.rec_brl((int)$r['portal_centavos']).'</td>'
  .'<td>'.rec_data_br((string)$r['vencimento']).'</td>'
  .'<td><a class="btn sec" href="/control-center/recibos.php?id='.rec_h($r['id']).'" target="_blank" rel="noopener">Visualizar</a> '
  .'<a class="btn sec" href="/control-center/recibos.php?id='.rec_h($r['id']).'&amp;print=1" target="_blank" rel="noopener">Imprimir</a> '
  .'<button type="button" class="btn sec rec-share-btn" data-id="'.rec_h($r['id']).'" style="background:#128c4b;color:#fff;border-color:#128c4b">↗ Compartilhar</button></td></tr>';
 }
 echo '</table></div>';
}
echo '</section></main>'.rec_share_js($csrf).'<script>'
.'(function(){var valor=document.getElementById("valor"),inicio=document.getElementById("inicio"),venc=document.getElementById("vencimento"),prev=document.getElementById("divisao-preview");'
.'function brl(c){return "R$ "+(c/100).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2})}'
.'function parse(v){v=v.replace(/[^0-9.,]/g,"");if(v.indexOf(",")>=0)v=v.replace(/\\./g,"").replace(",",".");var n=parseFloat(v);return isNaN(n)?0:Math.round(n*100)}'
.'function atualiza(){var c=parse(valor.value);if(c>0){var p=Math.round(c*0.30);prev.textContent="Divisão: colunista "+brl(c-p)+" (70%) · Portal LivreSom "+brl(p)+" (30%)";}else prev.textContent="Informe o valor para ver a divisão 70/30."}'
.'valor.addEventListener("input",atualiza);'
.'inicio.addEventListener("change",function(){if(!inicio.value)return;var d=new Date(inicio.value+"T12:00:00");d.setDate(d.getDate()+30);venc.value=d.toISOString().slice(0,10)});'
.'})();</script></body></html>';
