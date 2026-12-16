<?php
declare(strict_types=1);
try{$base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';headers_private();ls_session($cfg);define('LS_PRO_CONTEXT',true);require dirname(__DIR__).'/portal-profissional-lib.php';$user=ls_current($cfg);$authors=$store->run(fn($s)=>$s['authors']);}catch(Throwable $e){http_response_code(503);exit('Área profissional indisponível.');}
if(!$user){header('Location: /conta.php?action=login&next=%2Fcontrol-center%2Feditorial.php',true,303);exit;}
$author=pro_author($user,$authors);$admin=pro_admin($user);
if(!$admin&&$author===null){http_response_code(403);exit('Acesso restrito à equipe editorial.');}
$csrf=(string)$_SESSION['csrf'];$error='';
require dirname(__DIR__).'/portal-publicacao-privada.php';
$directQa=pro_column_direct_qa($base);$direct=pro_column_direct_enabled($base);
if($direct)$_SESSION['pl_direct_forms']??=[];
try{
 if($_SERVER['REQUEST_METHOD']==='POST'){
  pro_need($csrf!==''&&hash_equals($csrf,(string)($_POST['csrf']??'')),'Sessão inválida.');
  $action=(string)($_POST['action']??'');
  if($action==='publish'){
   pro_need($direct,'Publicação direta ainda indisponível.');
   $id=pro_request_column_form($base,$user,$authors,$_POST,$_FILES,$_SESSION['pl_direct_forms']);
   header('Location: /control-center/editorial.php?id='.rawurlencode($id),true,303);exit;
  }
  if($action==='save'||(!$direct&&$action==='submit')){$id=pro_save($base,$user,$authors,$_POST,pro_upload($_FILES));}
  elseif(in_array($action,['approve','return'],true)){$id=(string)($_POST['id']??'');pro_review($base,$user,$id,$action,(string)($_POST['revision']??''),(string)($_POST['note']??''));}
  else throw new DomainException('Ação inválida.');
  header('Location: /control-center/editorial.php?id='.rawurlencode($id).'&saved=1',true,303);exit;
 }
 $rows=pro_list($base,$user,$authors);$id=(string)($_GET['id']??'');$selected=null;
 foreach($rows as $r)if($r['id']===$id)$selected=$r;
 if($id!==''&&$selected===null){http_response_code(404);exit('Matéria não encontrada.');}
 if(($_GET['action']??'')==='photo'){
  if(!$selected||!isset($selected['photo'])){http_response_code(404);exit;}
  $raw=base64_decode($selected['photo']['data'],true);pro_need(is_string($raw),'Foto indisponível.');$p=pro_photo($raw);header('Content-Type: '.$p['mime']);header('Content-Disposition: inline');echo $raw;exit;
 }
 if(($_GET['action']??'')==='export'){
  pro_need($admin&&$selected&&$selected['status']==='approved','Exportação restrita a matérias aprovadas.');
  header('Content-Type: application/json; charset=utf-8');header('Content-Disposition: attachment; filename="coluna-'.$selected['id'].'.json"');
  echo json_encode($selected+['author_name'=>$authors[$selected['author']]['name']??$selected['author']],JSON_UNESCAPED_UNICODE|JSON_PRETTY_PRINT|JSON_THROW_ON_ERROR);exit;
 }
}catch(DomainException $e){$error=$e->getMessage();$rows=pro_list($base,$user,$authors);$selected=null;foreach($rows as $r)if($r['id']===(string)($_POST['id']??''))$selected=$r;}catch(Throwable $e){http_response_code(503);exit('Operação indisponível.');}
$waiting=$direct&&$selected&&pro_column_pending($base,$selected['id'],$selected['author']);
$publicUrl=$waiting?pro_column_public_url($base,$selected):null;
header('Content-Type: text/html; charset=utf-8');
function efield(string $name,string $label,string $value,int $max,bool $required=false):string{return '<label>'.h($label).'<input name="'.h($name).'" maxlength="'.$max.'" value="'.h($value).'"'.($required?' required':'').'></label>';}
function etheme(string $author,mixed $current,bool $admin=false):string{
 $options=pro_themes($author,$admin);
 $value=is_string($current)&&isset($options[$current])?$current:'';
 $html='<label>Tema:<select name="tema"><option value=""'.($value===''?' selected':'').'>Selecione um tema</option>';
 foreach($options as $id=>$label)$html.='<option value="'.h($id).'"'.($value===$id?' selected':'').'>'.h($label).'</option>';
 return $html.'</select></label>';
}
function estate(string $s):string{return ['draft'=>'Rascunho','submitted'=>'Em revisão','approved'=>'Aprovado para publicação','returned'=>'Devolvido para ajustes'][$s]??$s;}
echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Área profissional · LivreSom</title><style>body{font:15px system-ui;background:#f4f5f7;color:#20232a;margin:0}header{background:#15191f;color:white;padding:20px}header a{color:white}main{max-width:1150px;margin:auto;padding:16px}section{background:#fff;border:1px solid #dfe1e5;border-radius:12px;padding:18px;margin:12px 0}h1,h2{margin:0 0 12px}a{color:#a91220}label{display:grid;gap:5px;font-weight:600;margin:12px 0}input:not([type=checkbox]):not([type=hidden]),textarea{box-sizing:border-box;width:100%;padding:10px;border:1px solid #b9bec6;border-radius:7px;font:inherit}select[name=tema]{box-sizing:border-box;width:100%;min-height:44px;padding:10px;border:1px solid #b9bec6;border-radius:7px;background:white;color:#20232a;font:inherit}textarea{min-height:320px;resize:vertical}.note{min-height:100px}button,.btn{display:inline-block;border:0;border-radius:7px;padding:10px 14px;background:#a91220;color:#fff;text-decoration:none;font:600 14px system-ui;cursor:pointer;margin:3px}.secondary{background:#3a4654}.grid{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:14px}.muted{color:#59616c;font-size:13px}.error{color:#ad1224;font-weight:600}.photo{max-width:100%;max-height:360px;object-fit:contain;border-radius:7px}.item{border-bottom:1px solid #ddd;padding:10px 0;overflow-wrap:anywhere}.preview{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.6}.preview h1{white-space:normal}.pubmodal{border:0;border-radius:16px;padding:28px 24px;max-width:min(92vw,420px);text-align:center;box-shadow:0 18px 50px rgba(0,0,0,.35)}.pubmodal::backdrop{background:rgba(10,12,16,.55)}.pubmodal h2{margin:14px 0 8px;font-size:20px}.pubmodal p{margin:0;color:#3a4654;line-height:1.5}.spinner{width:44px;height:44px;margin:auto;border-radius:50%;border:5px solid #f0d4d8;border-top-color:#a91220;animation:spin 0.9s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}@media(prefers-reduced-motion:reduce){.spinner{animation:none}}@media(max-width:760px){.grid{grid-template-columns:1fr}main{padding:10px}section{padding:14px}}</style><header><a href="/conta.php">← Meu perfil</a><h1>Área profissional</h1>Portal LivreSom · Produção editorial</header><main>';
if($error!=='')echo '<p class="error">'.h($error).'</p>';elseif($publicUrl)echo '<p role="status">Coluna publicada. <a href="'.h($publicUrl).'">Abrir a página pública</a></p>';elseif($waiting)echo '<p role="status">'.($directQa?'Solicitação registrada no teste. A coluna ainda não foi publicada.':'Publicação a caminho. O link aparece aqui quando a coluna estiver no ar.').'</p>';elseif(($_GET['saved']??'')==='1')echo '<p role="status">Alteração salva.</p>';
echo '<p><a class="btn secondary" href="/control-center/colunistas.php?view=mine">Minha coluna e financeiro</a>'.($admin?'<a class="btn secondary" href="/control-center/estatisticas.php">Estatísticas</a><a class="btn secondary" href="/control-center/colunistas.php">Control Center</a>':'').'</p><div class="grid"><div>';
if($author!==null&&!$waiting&&(!$selected||pro_can_edit($user,$selected,$authors))){
 $v=$selected??[];$directField='';
 if($direct){
  $token=bin2hex(random_bytes(16));
  $_SESSION['pl_direct_forms'][$token]=['actor'=>$user['sub']??null,'input_id'=>$v['id']??'','input_revision'=>(string)($v['revision']??'')];
  while(count($_SESSION['pl_direct_forms'])>24)array_shift($_SESSION['pl_direct_forms']);
  $directField='<input type="hidden" name="publish_token" value="'.h($token).'">';
 }
 $value=fn($k)=>h((string)($_POST[$k]??$v[$k]??''));echo '<section><h2>Escrever coluna</h2><p class="muted">Autoria: '.h($authors[$author]['name']).'. '.($directQa?'Ambiente de teste: o clique registra a publicação, sem colocar a coluna no ar.':($direct?'Publique direto na sua coluna. Os rascunhos ficam privados.':'O texto e a foto ficam privados até o fluxo editorial aprovar e publicar.')).'</p><form method="post" enctype="multipart/form-data"><input type="hidden" name="csrf" value="'.h($csrf).'"><input type="hidden" name="id" value="'.h($v['id']??'').'"><input type="hidden" name="revision" value="'.h((string)($v['revision']??'')).'">'.$directField.efield('title','Título',(string)($_POST['title']??$v['title']??''),240,true).etheme($author,$_POST['tema']??$v['tema']??'',$admin).efield('subtitle','Subtítulo',(string)($_POST['subtitle']??$v['subtitle']??''),400).'<label>Texto da matéria<textarea name="body" maxlength="100000" required>'.$value('body').'</textarea></label><label>Foto da matéria (JPG, JPEG, PNG ou WebP até 5 MB)<input type="file" name="photo" accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"></label>';
 if(isset($v['photo']))echo '<img class="photo" src="?action=photo&amp;id='.h($v['id']).'" alt="Foto atual"><label><input type="checkbox" name="remove_photo" value="1"> Remover foto atual</label>';
 echo efield('caption','Legenda',(string)($_POST['caption']??$v['caption']??''),400).efield('credit','Crédito da imagem',(string)($_POST['credit']??$v['credit']??''),240).'<button name="action" value="save">Visualizar rascunho</button>'.($direct?'<button id="btn-publicar-agora" name="action" value="publish">Publicar Agora</button>':'<button name="action" value="submit">Enviar para revisão</button>').'</form></section>';
 if(isset($v['review_note']))echo '<section><h2>Observação da revisão</h2><p>'.nl2br(h($v['review_note'])).'</p></section>';
}
if($selected){echo '<section><h2>Prévia · '.h(estate($selected['status'])).'</h2><article class="preview"><h1>'.h($selected['title']).'</h1><p>'.h($selected['subtitle']).'</p><p class="muted">'.h($authors[$selected['author']]['name']??$selected['author']).'</p>';
 $themeLabel=pro_themes($selected['author'],true)[$selected['tema']??'']??'';
 if($themeLabel!=='')echo '<p class="muted">Tema: '.h($themeLabel).'</p>';
 if(isset($selected['photo']))echo '<img class="photo" src="?action=photo&amp;id='.h($selected['id']).'" alt="'.h($selected['caption']).'"><p class="muted">'.h($selected['caption']).' · '.h($selected['credit']).'</p>';
 echo '<div>'.h($selected['body']).'</div></article>';
 if($admin&&$selected['status']==='submitted')echo '<form method="post"><input type="hidden" name="csrf" value="'.h($csrf).'"><input type="hidden" name="id" value="'.h($selected['id']).'"><input type="hidden" name="revision" value="'.h((string)$selected['revision']).'"><label>Observação da revisão<textarea class="note" name="note" maxlength="1000"></textarea></label><button name="action" value="approve">Aprovar para publicação</button><button class="secondary" name="action" value="return">Devolver para ajustes</button></form>';
 if($admin&&$selected['status']==='approved')echo '<p class="muted">Aprovação não publica a matéria automaticamente. Entregue o pacote à edição editorial, preservando a Muse.</p><a class="btn" href="?action=export&amp;id='.h($selected['id']).'">Exportar matéria aprovada</a>';echo '</section>';}
echo '<dialog id="pub-modal" class="pubmodal" aria-labelledby="pub-modal-title" aria-describedby="pub-modal-text"><div class="spinner" aria-hidden="true"></div><h2 id="pub-modal-title">Publicando…</h2><p id="pub-modal-text" role="status">Sua coluna está atualizando e pode demorar até 3 minutos para entrar no ar. Pode deixar esta tela aberta — o link aparece aqui quando estiver no ar.</p><p style="margin-top:16px"><button type="button" class="secondary" id="pub-modal-close">Entendi</button></p></dialog>';
echo '<script>window.__plWaiting='.(($waiting&&!$directQa)?'1':'0').';</script>';
echo '<script>(function(){var m=document.getElementById("pub-modal");if(!m||typeof m.showModal!=="function")return;var b=document.getElementById("btn-publicar-agora");if(b){b.addEventListener("click",function(){try{m.showModal();}catch(e){}});}var c=document.getElementById("pub-modal-close");if(c)c.addEventListener("click",function(){m.close();});if(window.__plWaiting===1){try{m.showModal();}catch(e){}setTimeout(function(){location.reload();},20000);}})();</script>';
echo '</div><aside><section><h2>'.($admin?'Rascunhos e fila editorial':'Minhas matérias').'</h2>';if($author!==null)echo '<a class="btn" href="/control-center/editorial.php">Nova matéria</a>';if(!$rows)echo '<p class="muted">Nenhum rascunho registrado.</p>';foreach($rows as $r)echo '<div class="item"><a href="?id='.h($r['id']).'">'.h($r['title']).'</a><p class="muted">'.h($authors[$r['author']]['name']??$r['author']).' · '.h(estate($r['status'])).' · '.h(date_br($r['updated'])).'</p></div>';echo '</section></aside></div></main></html>';
