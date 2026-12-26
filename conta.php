<?php
declare(strict_types=1);
try{$base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';require $base.'/google-gis.php';headers_private();ls_session($cfg);$accounts=new LSAccounts(ls_config($cfg),$base);}catch(Throwable $e){http_response_code(503);exit('Área de conta ainda indisponível.');}
try{define('LS_PROFILE_CONTEXT',true);require __DIR__.'/portal-perfil-lib.php';}catch(Throwable $e){http_response_code(503);exit('Área de perfil temporariamente indisponível.');}
$action=(string)($_GET['action']??'');$user=ls_current($cfg);
$profileVip=false;$profileVipInfo=['active'=>false,'trial'=>false,'expires_at'=>null];if($user){try{if(!defined('PLZ_VIP_CONTEXT'))define('PLZ_VIP_CONTEXT',true);require_once __DIR__.'/portalzinho-vip-lib.php';$profileVipInfo=plzVipInfo($base,$user);$profileVip=$profileVipInfo['active'];}catch(Throwable $e){$profileVip=false;}}
$error='';$gis=null;$gisMode=(ls_config($cfg)['google_mode']??'gis')==='gis';
function ls_json(mixed $v,int $status=200):never{http_response_code($status);header('Content-Type: application/json; charset=utf-8');echo json_encode($v,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);exit;}
if (in_array($action,['invite','gis'],true) && is_file(__DIR__.'/portal-ingresso-perfil.php')) {
 define('LS_INVITE_CONTEXT',true);
 require __DIR__.'/portal-ingresso-perfil.php';
}
if ($action==='invite') {
 if (!function_exists('ls_invite_send')) ls_json(['available'=>false],503);
 ls_invite_send($user,(string)($_GET['mode']??'presence'),$base);
}
/* Colunas publicadas usam o catálogo editorial, não o cadastro privado de autores. */
function ls_published_column_favorite(string $root,string $path):?array{
 if(!preg_match('~^/[a-z0-9][a-z0-9-]*/coluna-[a-z0-9][a-z0-9-]*\\.html$~D',$path))return null;
 $expected='https://portal.livresom.com'.$path;
 $raw=file_get_contents($root.'/colunas.json');
 if($raw===false)throw new RuntimeException('Catálogo indisponível.');
 $catalog=json_decode($raw,true,512,JSON_THROW_ON_ERROR);
 foreach(($catalog['artigos']??[]) as $item){
  if(!is_array($item)||(($item['url']??'')!==$expected&&($item['url']??'')!==$path))continue;
  $title=is_string($item['titulo']??null)?trim($item['titulo']):'';
  $dir=realpath($root);$file=realpath($root.$path);
  need($title!==''&&$dir!==false&&$file===$dir.$path&&is_file($file),'Coluna indisponível.');
  return ['path'=>$path,'title'=>$title];
 }
 return null;
}
$profile=[];if($user){try{$profile=ls_profile_read($base,$user['sub']);}catch(Throwable $e){$profile=[];}}
if($action==='comments'){
 // Mesmo titular administrativo reconhecido pelo Control Center; não altera papéis da conta.
 $pilotAdmin=$user!==null&&(($user['role']??'')==='admin'||in_array($user['author']??'',['maikon','maikon-cristian'],true));
 // Piloto público em duas matérias; as escritas são autenticadas e validadas no serviço.
 $parent=realpath(dirname($base));$web=realpath(dirname(__DIR__));
 if($parent===false||$web===false||$parent===$web||str_starts_with($parent,$web.'/'))ls_json(['error'=>'Armazenamento indisponível.'],503);
 $storage=$parent.'/livresom-comments-public-v1';
 if(is_link($storage))ls_json(['error'=>'Armazenamento indisponível.'],503);
 if(!is_dir($storage)&&!@mkdir($storage,0700)&&!is_dir($storage))ls_json(['error'=>'Armazenamento indisponível.'],503);
 define('PL_COMMENTS_CONTEXT',true);
 require __DIR__.'/portal-comentarios-qa/dispatch.php';
 $viewer=$user?['sub'=>$user['sub'],'role'=>$pilotAdmin?'admin':($user['role']??'reader'),'vip'=>$profileVip,'display'=>trim((string)($profile['name']??''))!==''?$profile['name']:($user['name']??'')]:null;
 $commentCsrf=is_string($_SESSION['csrf']??null)?$_SESSION['csrf']:'';
 if(session_status()===PHP_SESSION_ACTIVE)session_write_close();
 $vipBadges=[];try{if(!defined('PLZ_VIP_CONTEXT'))define('PLZ_VIP_CONTEXT',true);require_once __DIR__.'/portalzinho-vip-lib.php';$vipBadges=plzVipBadgeMap($base);}catch(Throwable $e){}
 pl_comments_dispatch($viewer,$commentCsrf,$storage,__DIR__,$vipBadges);
}
try{
 if($action==='photo'){if(!$user||!isset($profile['photo'])){http_response_code(404);exit;} $raw=base64_decode($profile['photo']['data']??'',true);if($raw===false){http_response_code(404);exit;} $img=ls_profile_image($raw);header('Content-Type: '.$img['mime']);header('Content-Disposition: inline');echo $raw;exit;}
 if($action==='login'&&$user){header('Location: '.ls_return((string)($_GET['next']??'/conta.php')),true,303);exit;}
 if($action==='login'){if($gisMode){$gis=ls_gis_begin($cfg,(string)($_GET['next']??'/'));}else{header('Location: '.ls_oauth_begin($cfg,(string)($_GET['next']??'/')),true,303);exit;}}
 if($action==='callback'||$action==='gis'){if($action==='gis'){need($gisMode&&$_SERVER['REQUEST_METHOD']==='POST','Ação inválida');[$u,$next]=ls_gis_finish($cfg,(string)($_POST['credential']??''),(string)($_POST['csrf']??''));}else{need(!$gisMode,'Ação inválida');[$u,$next]=ls_oauth_finish($cfg,(string)($_GET['state']??''),(string)($_GET['code']??''));}$accounts->upsert($u);session_regenerate_id(true);unset($_SESSION['ls_invite_picture']);if($action==='gis'&&function_exists('ls_invite_verified_google_picture')){$_SESSION['ls_invite_picture']=ls_invite_verified_google_picture((string)($_POST['credential']??''),$u);}$_SESSION['ls_user']=$u;$_SESSION['ls_until']=time()+28800;$_SESSION['csrf']=bin2hex(random_bytes(32));header('Location: '.$next,true,303);exit;}
 if($action==='status'){$favorites=[];$available=true;if($user){try{$favorites=array_column($accounts->favorites($user['sub']),'path');}catch(Throwable $e){$available=false;}}ls_json(['logged_in'=>$user!==null,'role'=>$user['role']??null,'csrf'=>$user?$_SESSION['csrf']:null,'theme'=>$user?($profile['theme']??null):null,'favorites_available'=>$available,'favorites'=>$favorites]);}
 if($_SERVER['REQUEST_METHOD']==='POST'){
  need($user!==null&&hash_equals($_SESSION['csrf'],(string)($_POST['csrf']??'')),'Sessão inválida');
  if($action==='logout'){$_SESSION=[];session_destroy();setcookie(session_name(),'',time()-3600,'/');header('Location: /',true,303);exit;}
  if($action==='profile'){ $profile=ls_profile_update($base,$user['sub'],$_POST,ls_profile_upload($_POST,$_FILES));header('Location: /conta.php?saved=1',true,303);exit;}
  if($action==='unfavorite'){ $path=(string)($_POST['path']??'');need(preg_match('~^/[a-z0-9-]+/[a-z0-9-]+\.html$~D',$path)===1,'Matéria inválida');$accounts->save($user['sub'],['path'=>$path],false);header('Location: /conta.php#favoritos',true,303);exit;}
  if($action==='favorite'){
    $path=(string)($_POST['path']??'');$on=($_POST['on']??'')==='1';
    need(preg_match('~^/[a-z0-9-]+/[a-z0-9-]+\\.html$~D',$path)===1,'Matéria inválida');
    $a=$on?(ls_published_column_favorite(__DIR__,$path)??$store->run(fn($s)=>ls_article($root,$path,$s['authors']))):['path'=>$path];
    $accounts->save($user['sub'],$a,$on);ls_json(['saved'=>$on]);
  }
  throw new DomainException('Ação inválida');
 }
}catch(Throwable $e){if($action==='photo'){http_response_code(404);exit;}if($action==='status'||$action==='favorite')ls_json(['error'=>'Operação indisponível'],($e instanceof DomainException)?403:503);$error=$e instanceof DomainException?$e->getMessage():'Não foi possível concluir a conexão. Tente novamente.';}
if($user&&!$gis)header("Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; img-src 'self' data: blob:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
if($gis)header('Referrer-Policy: strict-origin-when-cross-origin');
if($gis)header("Content-Security-Policy: default-src 'none'; script-src 'self' https://accounts.google.com/gsi/client; frame-src https://accounts.google.com/gsi/; connect-src https://accounts.google.com/gsi/; style-src 'unsafe-inline' https://accounts.google.com/gsi/style; img-src 'self' https://accounts.google.com; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
$giftCss=$user&&is_readable(__DIR__.'/portal-presente-perfil.css')?file_get_contents(__DIR__.'/portal-presente-perfil.css'):'';
header('Content-Type: text/html; charset=utf-8');echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perfil · Portal LivreSom</title><style>body{font:16px system-ui;background:#f5f5f5;color:#181818;margin:0}header{padding:20px;background:white;border-bottom:2px solid #b10b19;font-weight:800}main{max-width:760px;margin:auto;padding:20px}section{background:white;border:1px solid #ddd;padding:20px;border-radius:12px;margin:12px 0}a{color:#9c1020}button,.btn{display:inline-block;padding:10px 16px;background:#b10b19;color:white;border:0;border-radius:7px;text-decoration:none;font:inherit;cursor:pointer}li{margin:12px 0}form{margin:8px 0}html{--bg:#f5f5f5;--ink:#181818;--panel:#fff;--line:#ddd;--link:#9c1020}html[data-portal-theme="dark"]{--bg:#08090b;--ink:#f4f4f4;--panel:#16171b;--line:#454545;--link:#ff9da2;color-scheme:dark}html[data-portal-theme="diversity"]{--bg:#fff8fb;--ink:#242136;--panel:#f3e9ff;--line:#cbb6e9;--link:#683198}body{background:var(--bg);color:var(--ink)}header,section{background:var(--panel);border-color:var(--line)}a{color:var(--link)}a.btn{color:white}.profile-fields{display:grid;gap:12px}.profile-fields label{display:grid;gap:5px;font-weight:600}.profile-fields input:not([type=checkbox]):not([type=hidden]),.profile-fields select{box-sizing:border-box;width:100%;min-width:0;font:inherit;padding:10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink)}.profile-photo{width:96px;height:96px;object-fit:cover;border-radius:50%;border:1px solid var(--line)}.photo-wrap{display:flex;align-items:center;gap:14px;flex-wrap:wrap}.profile-name-line{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.profile-admin-badge{display:inline-flex;align-items:center;padding:3px 8px;border:1px solid #8d101c;border-radius:5px;background:#b10b19;color:#fff;font-weight:800;font-size:11px;line-height:1.4;letter-spacing:.04em;white-space:nowrap}.muted{font-size:13px;opacity:.8}.fav-row{display:flex;gap:12px;align-items:center;justify-content:space-between}.fav-row a{overflow-wrap:anywhere}.fav-row form{flex:none}.fav-row button{font-size:14px;padding:8px 10px}section ul{padding-left:18px}button:disabled{opacity:.6}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--link);outline-offset:2px}@media(max-width:480px){main{padding:12px}section{padding:16px}.fav-row{align-items:start;flex-direction:column;gap:0}}</style>'.($giftCss?'<style>'.$giftCss.'</style>':'').'<header><a href="/">Portal LivreSom</a> · Perfil</header><main>';if($error)echo '<p>'.h($error).'</p>';
if(!$user){echo '<section><h1>Entrar</h1><p>Crie sua conta gratuita e salve suas matérias. As notícias continuam abertas a todos.</p>';if($gis){echo '<div id="ls-google" data-client-id="'.h($gis['client_id']).'" data-nonce="'.h($gis['nonce']).'"></div><p id="ls-google-status" role="status">Carregando Google…</p><form id="ls-google-form" method="post" action="/conta.php?action=gis"><input type="hidden" name="credential"><input type="hidden" name="csrf" value="'.h($gis['csrf']).'"></form><script src="https://accounts.google.com/gsi/client" defer></script><script src="/portal-google.js?v=20261216-gis1" defer></script>';}else echo '<a class="btn" href="/conta.php?action=login&amp;next=%2Fconta.php">Entrar com Google</a>';echo '</section>'; }
else{
 $display=(string)($profile['name']??$user['name']);$savedTheme=(string)($profile['theme']??'');$csrf=h($_SESSION['csrf']);$hasPhoto=isset($profile['photo']);
 echo '<section><h1>Meu perfil</h1><div class="photo-wrap"><img id="ls-profile-photo" class="profile-photo" alt="Minha foto"'.($hasPhoto?' src="/conta.php?action=photo"':' hidden').'><div><div class="profile-name-line"><strong>'.h($display).'</strong>'.(($user['role']??'')==='admin'?'<span class="profile-admin-badge" title="Administrador" aria-label="Administrador">ADM</span>':'').($profileVip?'<span title="Leitor VIP" style="display:inline-block;margin-left:6px;padding:2px 7px;border:1px solid #b08324;border-radius:5px;background:#f8deb0;color:#654209;font-size:12px;font-weight:900">'.($profileVipInfo['trial']?'VIP TESTE':'VIP').'</span>':((($user['role']??'')==='reader'||empty($user['role']))?'<span style="display:inline-block;margin-left:6px;padding:2px 7px;background:#e5edf3;color:#274c69;border:1px solid #a9bfd0;border-radius:5px;font-size:12px;font-weight:900">🆓 FREE</span>':'')).'</div><p class="muted">'.h($user['email']).'</p></div></div>';
 if(($_GET['saved']??'')==='1')echo '<p role="status">Perfil salvo.</p>';
 echo '<form id="ls-profile-form" class="profile-fields" method="post" enctype="multipart/form-data" action="/conta.php?action=profile" data-saved-theme="'.h($savedTheme).'" data-saved="'.(($_GET['saved']??'')==='1'?'1':'0').'"><input type="hidden" name="csrf" value="'.$csrf.'"><input type="hidden" name="photo_data"><label>Nome<input name="name" maxlength="80" required value="'.h($display).'"></label><label>Foto de perfil<input type="file" name="photo" accept="image/jpeg,image/png,image/webp"></label><span id="ls-photo-message" class="muted" role="status">Escolha uma foto do seu dispositivo.</span>'.($hasPhoto?'<label style="display:flex;align-items:center"><input type="checkbox" name="remove_photo" value="1"> Remover foto atual</label>':'').'<label>Tema<select name="theme">';
 foreach(['light'=>'Claro','dark'=>'Escuro','diversity'=>'Colorido'] as $key=>$title)echo '<option value="'.$key.'"'.($savedTheme===$key?' selected':'').'>'.$title.'</option>';
 echo '</select></label><button type="submit">Salvar perfil</button></form><script src="/portal-perfil.js?v=20261216-perfil1" defer></script></section>';
 echo <<<'WELCOME_GIFT'
<section id="ls-welcome-gift" aria-labelledby="ls-gift-title">
<h2 id="ls-gift-title">Seu presente de boas-vindas</h2>
<p class="lede">Um clássico do Super Nintendo para jogar no navegador.</p>
<a class="cart" href="https://thynklab.com.br/play/snes/m2q9t4.html" target="_blank" rel="noopener noreferrer" aria-label="Jogar Super Mario All-Stars no Thynk Lab (abre em outra aba)">
<span class="label" aria-hidden="true">
<span class="series">★ SUPER NINTENDO ★</span>
<span class="game"><b>M</b><b>A</b><b>R</b><b>I</b><b>O</b></span>
<span class="stars">ALL-STARS</span>
<span class="play">▶ Jogar agora</span>
</span>
</a>
<small class="disclosure">Abre o jogo no Thynk Lab, em outra aba.</small>
</section>
WELCOME_GIFT;
 if(($user['role']==='admin'||in_array($user['author']??'',['maikon','maikon-cristian'],true))||(in_array($user['role'],['admin','columnist'],true)&&$user['author']!==null)){echo '<section><h2>Área profissional</h2>';if(($user['role']==='admin'||in_array($user['author']??'',['maikon','maikon-cristian'],true)))echo '<p><a class="btn" href="/control-center/administracao.php">Painel geral do Portal</a> <a class="btn" href="/control-center/administracao.php#cadastros">Pessoas cadastradas e VIP</a> <a class="btn" href="/control-center/colunistas.php">Control Center</a> <a class="btn" href="/control-center/estatisticas.php">Estatísticas do portal</a> <a class="btn" href="/control-center/vip.php">Gerenciar VIP</a> <a class="btn" href="/control-center/portalzinho-auditoria.php">Auditoria do Portalzinho</a> <a class="btn" href="/control-center/desempenho-colunistas.php">Desempenho de colunistas</a> <a class="btn" href="/control-center/recibos.php">Recibos de patrocínio</a> <a class="btn" href="/control-center/vendas.php">VENDAS</a></p>';if(in_array($user['role'],['admin','columnist'],true)&&$user['author']!==null)echo '<p><a class="btn" href="/control-center/editorial.php">Escrever coluna</a> <a class="btn" href="/control-center/colunistas.php?view=mine">Minha coluna e financeiro</a> <a class="btn" href="/control-center/recibos.php">Gerar recibo de patrocínio</a> <a class="btn" href="/control-center/vendas.php">VENDAS</a></p>';elseif(($user['role']==='admin'||in_array($user['author']??'',['maikon','maikon-cristian'],true)))echo '<p><a class="btn" href="/control-center/editorial.php">Fila editorial</a></p>';echo '</section>';}
 echo '<section id="favoritos"><h2>Meus favoritos</h2>';
 try{$favorites=$accounts->favorites($user['sub']);if(!$favorites)echo '<p>Toque no coração de uma matéria para guardá-la aqui.</p>';else{echo '<ul>';foreach($favorites as $a){echo '<li><div class="fav-row"><a href="'.h($a['path']).'">'.h($a['title']).'</a><form method="post" action="/conta.php?action=unfavorite"><input type="hidden" name="csrf" value="'.$csrf.'"><input type="hidden" name="path" value="'.h($a['path']).'"><button type="submit" aria-label="Remover dos favoritos">Remover</button></form></div></li>';}echo '</ul>';}}catch(Throwable $e){echo '<p>Lista temporariamente indisponível.</p>';}
 echo '</section><section id="portalzinho-historico"><h2>Meu histórico com o Portalzinho (30 dias)</h2>';
 try{
  if(!defined('PLZ_AUTH_CONTEXT'))define('PLZ_AUTH_CONTEXT',true);
  require __DIR__.'/portalzinho-auth.php';
  $plzHist=plzLogHistory(plzLogDir($base,__DIR__),(string)$user['sub']);
  $plzRows=is_array($plzHist['history']??null)?$plzHist['history']:[];
  if(!$plzRows)echo '<p>Suas perguntas ao Portalzinho dos últimos 30 dias aparecerão aqui.</p>';
  else{
   echo '<ul>';
   foreach($plzRows as $row){
    if(!is_array($row))continue;
    $when='';$ts=(int)($row['ts']??0);
    if($ts>0)$when=(new DateTimeImmutable('@'.$ts))->setTimezone(new DateTimeZone('America/Sao_Paulo'))->format('d/m/Y H:i');
    $q=(($row['kind']??'')==='voice'?'🎙 ':'').(string)($row['question']??'Pergunta por voz');
    $a=is_string($row['response']??null)?$row['response']:'Resposta ainda não registrada.';
    echo '<li><p class="muted">'.h($when).'</p><p><strong>'.h($q).'</strong></p><p>'.h($a).'</p></li>';
   }
   echo '</ul>';
  }
 }catch(Throwable $e){echo '<p>Histórico temporariamente indisponível.</p>';}
 echo '</section><section><h2>Assinaturas</h2><p>'.($profileVip?'Seu benefício VIP está ativo, com selo ao lado do nome. A cota padrão VIP é de 100 perguntas por dia; administradores mantêm a cota administrativa.':'Categoria VIP disponível por concessão administrativa. Assinaturas são um recurso futuro.').'</p><p>Nenhuma assinatura ou cobrança automática foi criada.</p></section><section><form method="post" action="/conta.php?action=logout"><input type="hidden" name="csrf" value="'.$csrf.'"><button>Sair da conta</button></form></section>';
}
echo '</main></html>';
