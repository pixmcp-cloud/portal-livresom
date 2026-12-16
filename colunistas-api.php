<?php
declare(strict_types=1);
try{
 $base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';headers_private();
 if(isset($_GET['landing'])){
  $id=ident((string)$_GET['landing']);$author=ident((string)($_GET['author']??''));
  $c=$store->run(fn($s)=>$s['contracts'][$id]??null);
  if(!$c||$c['author']!==$author||!active($c,time())){http_response_code(404);echo 'Patrocínio não disponível.';exit;}
  header('Content-Type: text/html; charset=utf-8');echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'.h($c['title']).' — Portal LivreSom</title><style>body{font:17px system-ui;max-width:860px;margin:30px auto;padding:18px;color:#222}img{max-width:100%;border-radius:12px}small{color:#555}a{color:#a00}</style><small>Publicidade · Portal LivreSom</small><h1>'.h($c['title']).'</h1><img src="'.h($c['image']).'" alt="'.h($c['title']).'"><p>'.h($c['description']).'</p>'.(!empty($c['contact'])?'<p><a rel="nofollow sponsored noopener" href="'.h($c['contact']).'">Contato da empresa</a></p>':'').'<a href="/'.h($author).'">Voltar à página do colunista</a></html>';exit;
 }
 header('Content-Type: application/json; charset=utf-8');$path=(string)($_GET['profile']??'');$out=$store->run(function($s)use($root,$path){if(profile_owner($s,$path)===null)return ['ads'=>[],'articles'=>[]];sync_catalog($s,$root);return projection($s,$path,time());});echo json_encode($out,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);
}catch(Throwable $e){http_response_code(503);header('Cache-Control: no-store');header('Content-Type: application/json; charset=utf-8');echo '{"ads":[],"articles":[],"unavailable":true}';}
