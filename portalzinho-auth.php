<?php
declare(strict_types=1);
if(!defined('PLZ_AUTH_CONTEXT')){http_response_code(404);exit;}
if(!defined('PLZ_VIP_CONTEXT'))define('PLZ_VIP_CONTEXT',true);
require_once __DIR__.'/portalzinho-vip-lib.php';
const PLZ_DAILY_LIMIT=25;
// Ordem do Maikon (2026-12-26): administrador tem 1000 perguntas/dia.
// VIP/assinante autenticado: 100 perguntas por dia; sem cobrança ou promoção automática.
const PLZ_ADMIN_DAILY_LIMIT=1000;
// Ordem de Maikon: editores/colunistas autenticados têm 50 perguntas por dia.
const PLZ_EDITOR_DAILY_LIMIT=50;
const PLZ_SUBSCRIBER_DAILY_LIMIT=100; // VIP/assinante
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
    $isEditor=is_array($user)&&(($user['role']??'')==='editor'||(($user['role']??'')==='columnist'&&is_string($user['author']??null)&&trim($user['author'])!==''));
    $vipInfo=plzVipInfo(plzPrivateBase(),$user);$isVip=$vipInfo['active'];
    $limit=$isAdmin?PLZ_ADMIN_DAILY_LIMIT:($isVip?PLZ_SUBSCRIBER_DAILY_LIMIT:($isEditor?PLZ_EDITOR_DAILY_LIMIT:PLZ_DAILY_LIMIT));
    return [is_string($sub)&&$sub!==''?$sub:null,is_string($csrf)&&$csrf!==''?$csrf:null,is_string($name)&&trim($name)!==''?trim($name):null,$limit,$isVip,$vipInfo['trial'],$vipInfo['expires_at']];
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
        // Reclaim abandoned requests of the current account/day.
        foreach($data['history'] as $i=>$row)if(is_array($row)&&($row['kind']??null)==='voice'&&array_key_exists('response',$row)&&$row['response']===null&&isset($row['voice_reserved_day'],$row['voice_reserved_until'])&&(int)$row['voice_reserved_until']<time()){
            if($row['voice_reserved_day']===$data['day'])$data['count']=max(0,$data['count']-1);
            unset($data['history'][$i]);
        }
        foreach($data['history'] as $i=>$row)if(is_array($row)&&($row['kind']??null)==='text'&&array_key_exists('response',$row)&&$row['response']===null&&isset($row['text_reserved_day'],$row['text_reserved_until'])&&(int)$row['text_reserved_until']<time()){
             if($row['text_reserved_day']===$data['day'])$data['count']=max(0,$data['count']-1);
             unset($data['history'][$i]);
         }
         $cutoff=time()-PLZ_RETENTION_DAYS*86400;
        $data['history']=array_values(array_filter($data['history'],fn($v)=>is_array($v)&&is_int($v['ts']??null)&&$v['ts']>=$cutoff));
        $result=$fn($data);
        $data['history']=array_slice($data['history'],-(PLZ_RETENTION_DAYS+1)*PLZ_ADMIN_DAILY_LIMIT);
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
    $history=array_values(array_filter($data['history'],static fn($r)=>!isset($r['voice_reserved_day'])&&!isset($r['text_reserved_day'])));
    return ['daily_count'=>$data['count'],'daily_limit'=>$limit,'history'=>array_reverse(array_slice($history,-300))];
}
function plzLogHistory(string $dir,string $sub,int $limit=PLZ_DAILY_LIMIT):array {
    return plzLogTransaction($dir,$sub,static fn(array &$d)=>plzSummary($d,$limit));
}
function plzReserve(string $dir,string $sub,string $kind,string $question,int $limit=PLZ_DAILY_LIMIT):array {
    return plzLogTransaction($dir,$sub,static function(array &$d)use($kind,$question,$limit){
        if($d['count']>=$limit)return ['id'=>null]+plzSummary($d,$limit);
        $id=bin2hex(random_bytes(16));
        $d['count']++;
        $row=['id'=>$id,'ts'=>time(),'kind'=>$kind,'question'=>$question,'response'=>null];
        if($kind==='voice'){$row['voice_reserved_day']=$d['day'];$row['voice_reserved_until']=time()+180;}
        if($kind==='text'){$row['text_reserved_day']=$d['day'];$row['text_reserved_until']=time()+120;}
        $d['history'][]=$row;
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

/** Only keep references to already-public media, never raw microphone data. */
function plzHistoryRelated(array &$row,array $related):void {
    $media=[];foreach(array_slice(is_array($related['media']??null)?$related['media']:[],0,2) as $m){
        if(!is_array($m)||!in_array($m['kind']??null,['news','horoscope'],true)||!is_string($m['src']??null)||!preg_match('~^/audios/[a-zA-Z0-9_/-]+\\.mp3$~D',$m['src'])||!is_string($m['title']??null))continue;
        $media[]=['kind'=>$m['kind'],'src'=>$m['src'],'title'=>mb_substr($m['title'],0,220)];
    }
    $invites=[];foreach(array_slice(is_array($related['invites']??null)?$related['invites']:[],0,4) as $i){
        if(!is_array($i)||!is_string($i['href']??null)||!preg_match('~^/shows\\.html\\?convite=1#evento-[a-z0-9-]+$~D',$i['href'])||!is_string($i['title']??null))continue;
        $invites[]=['href'=>$i['href'],'title'=>mb_substr($i['title'],0,220),'city'=>mb_substr((string)($i['city']??''),0,100),'date'=>mb_substr((string)($i['date']??''),0,10),'details'=>mb_substr((string)($i['details']??''),0,950),'price'=>mb_substr((string)($i['price']??''),0,120)];
    }
    if($media)$row['media']=$media;if($invites)$row['invites']=$invites;
}
/** Settle a single pending text request; failures do not consume a reader question. */
function plzSettleText(string $dir,string $sub,string $id,?string $response,int $limit=PLZ_DAILY_LIMIT,array $related=[]):array {
    return plzLogTransaction($dir,$sub,static function(array &$d)use($id,$response,$limit,$related){
        $settled=false;
        foreach($d['history'] as $i=>&$row){
            if(($row['id']??null)!==$id||($row['kind']??null)!=='text'||!array_key_exists('response',$row)||$row['response']!==null||!isset($row['text_reserved_day']))continue;
            if($response===null){if($row['text_reserved_day']===$d['day'])$d['count']=max(0,$d['count']-1);unset($d['history'][$i]);}
            else{$row['response']=mb_substr($response,0,4000);plzHistoryRelated($row,$related);unset($row['text_reserved_day'],$row['text_reserved_until']);}
            $settled=true;break;
        }
        unset($row);$d['history']=array_values($d['history']);return ['settled'=>$settled]+plzSummary($d,$limit);
    });
}

/** Voice-only confirmation/refund. A completed record can never be refunded. */
function plzSettleVoice(string $dir,string $sub,string $id,?string $transcript,?string $response,int $limit=PLZ_DAILY_LIMIT,array $related=[]):array {
    return plzLogTransaction($dir,$sub,static function(array &$d)use($id,$transcript,$response,$limit,$related){
        $settled=false;
        foreach($d['history'] as $i=>&$row){
            if(($row['id']??null)!==$id||($row['kind']??null)!=='voice'||!array_key_exists('response',$row)||$row['response']!==null||!isset($row['voice_reserved_day']))continue;
            if($transcript===null||$response===null){
                if($row['voice_reserved_day']===$d['day'])$d['count']=max(0,$d['count']-1);
                unset($d['history'][$i]);
            }else{
                $row['question']=$transcript;$row['response']=mb_substr($response,0,4000);plzHistoryRelated($row,$related);
                unset($row['voice_reserved_day'],$row['voice_reserved_until']);
            }
            $settled=true;break;
        }
        unset($row);
        $d['history']=array_values($d['history']);
        return ['settled'=>$settled]+plzSummary($d,$limit);
    });
}
/** Global ASR expense guard, separate from per-reader question quota.
 * Reserve all rounded-up seconds BEFORE transport, never credit back uncertain provider usage.
 * No positive default; an explicit approved cap is required alongside the opt-in flag.
 */
function plzAsrDailyCap():int {
    if(getenv('PORTALZINHO_ASR_ENABLED')!=='1')return 0;
    $raw=getenv('PORTALZINHO_ASR_DAILY_SECONDS');
    if(!is_string($raw)||!preg_match('/^[1-9][0-9]{0,8}$/D',$raw))return 0;
    return (int)$raw;
}
function plzReserveAsrSeconds(string $dir,int $seconds,int $cap):bool {
    if($seconds<1||$cap<1||$seconds>$cap)return false;
    $path=$dir.'/.asr-budget.json';$lockPath=$path.'.lock';
    if(is_link($path)||is_link($lockPath))throw new RuntimeException('Cota de voz indisponível.');
    $lock=@fopen($lockPath,'c');
    if(!$lock)throw new RuntimeException('Cota de voz indisponível.');
    @chmod($lockPath,0600);$tmp=null;
    try{
        if(!flock($lock,LOCK_EX))throw new RuntimeException('Cota de voz indisponível.');
        $day=plzDay();$used=0;
        if(is_file($path)){
            $raw=file_get_contents($path);
            if($raw===false)throw new RuntimeException('Cota de voz indisponível.');
            $v=json_decode($raw,true,512,JSON_THROW_ON_ERROR);
            if(!is_array($v)||!is_string($v['day']??null)||!is_int($v['seconds']??null)||$v['seconds']<0)throw new RuntimeException('Cota de voz inválida.');
            if($v['day']===$day)$used=$v['seconds'];
        }
        if($used>$cap-$seconds)return false;
        $json=json_encode(['day'=>$day,'seconds'=>$used+$seconds],JSON_THROW_ON_ERROR);
        $tmp=tempnam($dir,'plz-');
        if($tmp===false)throw new RuntimeException('Cota de voz indisponível.');
        @chmod($tmp,0600);
        if(file_put_contents($tmp,$json)!==strlen($json)||!rename($tmp,$path))throw new RuntimeException('Cota de voz indisponível.');
        return true;
    }finally{
        if(is_string($tmp)&&is_file($tmp))@unlink($tmp);
        flock($lock,LOCK_UN);fclose($lock);
    }
}


