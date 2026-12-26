<?php
declare(strict_types=1);
try{
 $base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';headers_private();ls_session($cfg);$user=ls_current($cfg);
 define('PLZ_VIP_CONTEXT',true);require dirname(__DIR__).'/portalzinho-vip-lib.php';
 define('PLZ_ADMIN_CONTEXT',true);require dirname(__DIR__).'/portal-admin-accounts-lib.php';
 define('PLZ_AUTH_CONTEXT',true);require dirname(__DIR__).'/portalzinho-auth.php';
}catch(Throwable $e){http_response_code(503);exit('Auditoria temporariamente indisponível.');}
header('Cache-Control: private, no-store');header('Content-Type: text/html; charset=utf-8');plzAdmLoginGate($user,'/control-center/portalzinho-auditoria.php');
$csrf=(string)($_SESSION['csrf']??'');if(session_status()===PHP_SESSION_ACTIVE)session_write_close();
function auditHistory(string $base,string $sub):array {
 $root=realpath($base);if($root===false)return [];
 $dir=plzLogDir($base,dirname(__DIR__));$f=$dir.'/'.hash('sha256',$sub).'.json';$lock=$f.'.lock';
 if(is_link($dir)||is_link($f)||is_link($lock)||!is_file($f))return [];
 $fd=is_file($lock)?@fopen($lock,'r'):null;
 if($fd&&!flock($fd,LOCK_SH)){fclose($fd);throw new RuntimeException('Histórico indisponível.');}
 try{$raw=file_get_contents($f);if($raw===false)throw new RuntimeException('Histórico indisponível.');$d=json_decode($raw,true,512,JSON_THROW_ON_ERROR);}
 finally{if(is_resource($fd)){flock($fd,LOCK_UN);fclose($fd);}}
 $cut=time()-30*86400;$out=[];
 foreach($d['history']??[] as $r){if(!is_array($r)||!is_int($r['ts']??null)||$r['ts']<$cut||isset($r['voice_reserved_day'])||isset($r['text_reserved_day'])||!is_string($r['question']??null)||!is_string($r['response']??null))continue;$out[]=['ts'=>$r['ts'],'kind'=>$r['kind']??'text','question'=>$r['question'],'response'=>$r['response']];}
 return array_reverse($out);
}
$error='';$list=[];$rows=[];$total=0;$selected='';$npage=1;$accountPage=1;$filter='';
try{
 $acct=new LSAccounts(ls_config($cfg),$base);
 if(($_SERVER['REQUEST_METHOD']??'GET')==='POST'){
  if($csrf===''||!is_string($_POST['csrf']??null)||!hash_equals($csrf,$_POST['csrf'])){http_response_code(403);throw new DomainException('Sessão vencida. Reabra a auditoria.');}
  $selected=is_string($_POST['account']??null)?trim($_POST['account']):'';$npage=max(1,min(32000,(int)($_POST['page']??1)));$accountPage=max(1,min(2000,(int)($_POST['account_page']??1)));$filter=is_string($_POST['filter']??null)?mb_substr(trim($_POST['filter']),0,80):'';
 }
 $directory=plzAdmAccounts($cfg,$acct,'',$accountPage);$list=$directory['rows'];$accountTotal=$directory['total'];
 $scan=$selected!==''?[plzAdmSelectAccount($cfg,$acct,$selected)]:$list;
 foreach($scan as $person){$sub=$person['google_sub']??null;if(!is_string($sub)||$sub==='')continue;$data=auditHistory($base,$sub);
  foreach($data as $r){if($filter!==''&&mb_stripos($r['question'].' '.$r['response'],$filter,0,'UTF-8')===false)continue;$total++;$rows[]=$r+['name'=>(string)($person['name']??'Leitor'),'email'=>(string)($person['email']??'')];}
  usort($rows,static fn($a,$b)=>$b['ts']<=>$a['ts']);$rows=array_slice($rows,0,$npage*50);
 }
 $rows=array_slice($rows,($npage-1)*50,50);
}catch(DomainException $x){$error=$x->getMessage();}catch(Throwable $x){$error='Não foi possível consultar o histórico de contas nesta sessão.';}
?>
<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Auditoria Portalzinho · LivreSom</title>
<style>body{margin:0;background:#f1f5f8;color:#13334f;font:15px system-ui}header{background:#102e4e;color:#fff;padding:18px}header a{color:#e0efff}main{max-width:960px;margin:auto;padding:16px}section,article{background:white;border:1px solid #d5e2ed;padding:16px;border-radius:13px;margin-bottom:12px}h1,h2{margin:0 0 10px}p{white-space:pre-wrap;overflow-wrap:anywhere}.muted{color:#536e86}.q{font-weight:750}.answer{background:#f2f6f9;padding:12px;border-radius:9px}form{display:flex;gap:8px;flex-wrap:wrap;align-items:center}select,input,button{padding:10px;max-width:100%;font:inherit;border:1px solid #b1c8da;border-radius:9px}button{background:#123c60;color:white;font-weight:700;cursor:pointer}.error{color:#8e1e2a}</style>
<header><a href="/control-center/administracao.php">← Administração geral</a><h1>Auditoria do Portalzinho</h1></header><main>
<section><h2>Histórico restrito ao ADM</h2><p class="muted">Últimos 30 dias de perguntas e respostas confirmadas, associadas à conta. Não inclui áudio original. Registros já descartados pela regra anterior não podem ser recuperados. Use para avaliação de qualidade, segurança e correções; não publique dados pessoais dos leitores.</p>
<form method="post"><input type="hidden" name="csrf" value="<?=plzAdmEsc($csrf)?>"><input type="hidden" name="account_page" value="<?=$accountPage?>"><label>Conta <select name="account"><option value="">Todas desta página de contas</option><?php foreach($list as $r):$email=(string)($r['email']??'');?><option value="<?=plzAdmEsc($email)?>" <?=$selected===$email?'selected':''?>><?=plzAdmEsc(($r['name']??'Leitor').' · '.$email)?></option><?php endforeach;?></select></label><input name="filter" placeholder="Buscar pergunta/resposta" value="<?=plzAdmEsc($filter)?>" maxlength="80" aria-label="Buscar texto"><button>Consultar</button></form>
<?php if(isset($accountTotal)&&$accountTotal>50):?><form method="post"><input type="hidden" name="csrf" value="<?=plzAdmEsc($csrf)?>"><?php if($accountPage>1):?><button name="account_page" value="<?=$accountPage-1?>">Contas anteriores</button><?php endif;if($accountPage*50<$accountTotal):?><button name="account_page" value="<?=$accountPage+1?>">Próximas contas</button><?php endif;?></form><?php endif;?>
</section><?php if($error):?><section class="error"><?=plzAdmEsc($error)?></section><?php else:?><section><b><?=$total?> perguntas encontradas</b> · Página <?=$npage?></section><?php foreach($rows as $r):?><article><b><?=plzAdmEsc($r['name'])?></b> · <?=plzAdmEsc($r['email'])?><p class="muted"><?=plzAdmEsc(plzVipDate($r['ts']))?> · <?=($r['kind']==='voice'?'Voz transcrita':'Texto')?></p><p class="q">Pergunta: <?=plzAdmEsc($r['question'])?></p><p class="answer">Resposta: <?=plzAdmEsc($r['response'])?></p></article><?php endforeach;?>
<?php if(!$rows):?><section>Nenhum registro nesta seleção.</section><?php endif;?>
<form method="post"><input type="hidden" name="csrf" value="<?=plzAdmEsc($csrf)?>"><input type="hidden" name="account" value="<?=plzAdmEsc($selected)?>"><input type="hidden" name="account_page" value="<?=$accountPage?>"><input type="hidden" name="filter" value="<?=plzAdmEsc($filter)?>"><?php if($npage>1):?><button name="page" value="<?=$npage-1?>">Anterior</button><?php endif;if($npage*50<$total):?><button name="page" value="<?=$npage+1?>">Próxima</button><?php endif;?></form><?php endif;?></main></html>
