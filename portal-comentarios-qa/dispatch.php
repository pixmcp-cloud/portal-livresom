<?php
declare(strict_types=1);
if (!defined('PL_COMMENTS_CONTEXT')) { http_response_code(404); exit; }
require_once __DIR__.'/core.php';
function pl_comments_dispatch(?array $user, string $csrf, string $storage, string $webRoot,array $vipBadges=[]): never {
    header('Cache-Control: private, no-store');
    header('X-Content-Type-Options: nosniff');
    header('Content-Type: application/json; charset=utf-8');
    try {
        $method=$_SERVER['REQUEST_METHOD']??'';
        if ($method==='POST' && (int)($_SERVER['CONTENT_LENGTH']??0)>4096) throw new PLCError('Mensagem muito longa.',413);
        $data=(new PLComments($storage,$webRoot))->route($method,$_GET,$_POST,$user,$csrf,$vipBadges);
        echo json_encode($data,JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE);
    } catch(PLCError $e){
        http_response_code($e->getCode());
        echo json_encode(['error'=>$e->getMessage()],JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE);
    } catch(Throwable $e){
        http_response_code(503);
        echo '{"error":"Comentários temporariamente indisponíveis."}';
    }
    exit;
}
