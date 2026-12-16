<?php
declare(strict_types=1);
header('Cache-Control: no-store');header('X-Content-Type-Options: nosniff');header('Content-Type: application/json; charset=utf-8');
function metric_reply(int $status,array $v):never{http_response_code($status);echo json_encode($v,JSON_UNESCAPED_UNICODE);exit;}
if($_SERVER['REQUEST_METHOD']!=='POST')metric_reply(405,['ok'=>false]);
if(($_SERVER['HTTP_ORIGIN']??'')!=='https://portal.livresom.com'||!in_array($_SERVER['HTTP_SEC_FETCH_SITE']??'same-origin',['same-origin'],true))metric_reply(403,['ok'=>false]);
if((int)($_SERVER['CONTENT_LENGTH']??0)>1500)metric_reply(413,['ok'=>false]);
try{
 $base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';define('LS_PRO_CONTEXT',true);require __DIR__.'/portal-profissional-lib.php';
 $in=json_decode((string)file_get_contents('php://input',false,null,0,1501),true,32,JSON_THROW_ON_ERROR);pro_need(is_array($in),'Evento inválido.');
 $event=(string)($in['event']??'');$path=pro_path($root,(string)($in['path']??''));pro_need($path!==null,'Página inválida.');
 if($event==='share'){$authors=$store->run(fn($s)=>$s['authors']);ls_article($root,$path,$authors);}
 $recorded=pro_metric($base,$path,$event,(string)($in['section']??''),(string)($in['session']??''),time());metric_reply(200,['ok'=>true,'recorded'=>$recorded]);
}catch(DomainException|JsonException $e){metric_reply(400,['ok'=>false]);}catch(Throwable $e){metric_reply(503,['ok'=>false]);}
