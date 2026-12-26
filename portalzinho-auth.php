<?php
declare(strict_types=1);
if(!defined('PLZ_AUTH_CONTEXT')){http_response_code(404);exit;}
const PLZ_DAILY_LIMIT=10;
// Ordem do Maikon (2026-12-26): administrador tem 1000 perguntas/dia.
// Futuro assinante: 100/dia — só registrado, sem cobrança implementada.
const PLZ_ADMIN_DAILY_LIMIT=1000;
const PLZ_SUBSCRIBER_DAILY_LIMIT=100;
const PLZ_RETENTION_DAYS=30;
function plzPrivateBase():string {
    // Identical private account installation used by conta.php (no new login).
    return '/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';
}
function plzIdentity(mixed $cfg):array {
    $user=ls_current($cfg);
    $sub=is_array($user)?($user['sub']??null):null;
    $csrf=$_SESSION['csrf']??null;
    if(session_status()===PHP_SESSION_ACTIVE)session_write_close();
    $name=is_array($user)?($user['name']??null):null;
    // Mesmo reconhecimento de administrador do conta.php/Control Center
    // (papel admin ou autor titular), sem e-mail no código.
    $isAdmin=is_array($user)&&(($user['role']??'')==='admin'||in_array($user['author']??'',['maikon','maikon-cristian'],true));
    return [is_string($sub)&&$sub!==''?$sub:null,is_string($csrf)&&$csrf!==''?$csrf:null,is_string($name)&&trim($name)!==''?trim($name):null,$isAdmin?PLZ_ADMIN_DAILY_LIMIT:PLZ_DAILY_LIMIT];
}
function plzDay():string {
    return (new DateTimeImmutable('now',new DateTimeZone('America/Sao_Paulo')))->format('Y-m-d');
}
function plzLogDir(string $base,string $webRoot):string {
    $root=realpath($base);$web=realpath($webRoot);
    if($root===false||$web===false||$root===$web||str_starts_with($root,$web.'/'))throw new RuntimeException('Armazenamento indisponível.');
    $dir=$root.'/portalzinho-history';
    if(is_link($dir)||(!is_dir($dir)&&!@mkdir($dir,0700)&&!is_dir($dir)))throw new RuntimeException('Armazenamento indisponível.');
    if(realpath($dir)!==$dir||!is_writable($dir))throw new RuntimeException('Armazenamento indisponível.');
    return $dir;
}
function plzLogTransaction(string $dir,string $sub,callable $fn):mixed {
    if($sub==='')throw new DomainException('Sessão inválida.');
    $path=$dir.'/'.hash('sha256',$sub).'.json';
    $lockPath=$path.'.lock';
    if(is_link($path)||is_link($lockPath))throw new RuntimeException('Armazenamento indisponível.');
    $lock=@fopen($lockPath,'c');
    if(!$lock)throw new RuntimeException('Armazenamento indisponível.');
    @chmod($lockPath,0600);
    $tmp=null;
    try {
        if(!flock($lock,LOCK_EX))throw new RuntimeException('Armazenamento indisponível.');
        $data=['day'=>plzDay(),'count'=>0,'history'=>[]];
        if(is_file($path)){
            $raw=file_get_contents($path);
            if($raw===false)throw new RuntimeException('Histórico indisponível.');
            $data=json_decode($raw,true,512,JSON_THROW_ON_ERROR);
            if(!is_array($data)||!isset($data['day'],$data['count'],$data['history'])||!is_array($data['history']))throw new RuntimeException('Histórico inválido.');
        }
        if($data['day']!==plzDay()){$data['day']=plzDay();$data['count']=0;}
        $data['count']=max(0,(int)$data['count']);
        $cutoff=time()-PLZ_RETENTION_DAYS*86400;
        $data['history']=array_values(array_filter($data['history'],fn($v)=>is_array($v)&&is_int($v['ts']??null)&&$v['ts']>=$cutoff));
        $result=$fn($data);
        $data['history']=array_slice($data['history'],-300);
        $json=json_encode($data,JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE);
        $tmp=tempnam($dir,'plz-');
        if($tmp===false)throw new RuntimeException('Histórico indisponível.');
        @chmod($tmp,0600);
        if(file_put_contents($tmp,$json)!==strlen($json)||!rename($tmp,$path))throw new RuntimeException('Histórico indisponível.');
        return $result;
    }finally{
        if(is_string($tmp)&&is_file($tmp))@unlink($tmp);
        flock($lock,LOCK_UN);fclose($lock);
    }
}
function plzSummary(array $data,int $limit=PLZ_DAILY_LIMIT):array {
    return ['daily_count'=>$data['count'],'daily_limit'=>$limit,'history'=>array_values(array_reverse($data['history']))];
}
function plzLogHistory(string $dir,string $sub,int $limit=PLZ_DAILY_LIMIT):array {
    return plzLogTransaction($dir,$sub,static fn(array &$d)=>plzSummary($d,$limit));
}
function plzReserve(string $dir,string $sub,string $kind,string $question,int $limit=PLZ_DAILY_LIMIT):array {
    return plzLogTransaction($dir,$sub,static function(array &$d)use($kind,$question,$limit){
        if($d['count']>=$limit)return ['id'=>null]+plzSummary($d,$limit);
        $id=bin2hex(random_bytes(16));
        $d['count']++;
        $d['history'][]=['id'=>$id,'ts'=>time(),'kind'=>$kind,'question'=>$question,'response'=>null];
        return ['id'=>$id]+plzSummary($d,$limit);
    });
}
function plzFinish(string $dir,string $sub,string $id,string $response,int $limit=PLZ_DAILY_LIMIT):array {
    return plzLogTransaction($dir,$sub,static function(array &$d)use($id,$response,$limit){
        foreach($d['history'] as &$row)if(($row['id']??'')===$id){$row['response']=mb_substr($response,0,4000);break;}
        unset($row);
        return plzSummary($d,$limit);
    });
}
