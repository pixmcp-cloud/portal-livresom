<?php
declare(strict_types=1);
if(!defined('PLZ_VIP_CONTEXT')){http_response_code(404);exit;}
function plzVipAdmin(?array $u):bool {
    return is_array($u)&&(($u['role']??'')==='admin'||in_array($u['author']??'',['maikon','maikon-cristian'],true));
}
function plzVipEmail(mixed $email):?string {
    if(!is_string($email))return null;
    $email=strtolower(trim($email));return strlen($email)<=254&&filter_var($email,FILTER_VALIDATE_EMAIL)!==false?$email:null;
}
function plzVipSubject(mixed $sub):?string {
    return is_string($sub)&&trim($sub)!==''?hash('sha256',$sub):null;
}
function plzVipRegistry(string $base,callable $fn,bool $write=false):mixed {
    $root=realpath($base);if($root===false||!is_dir($root)||!is_writable($root))throw new RuntimeException('Cadastro VIP indisponível.');
    $path=$root.'/portalzinho-vip.json';$lock=$path.'.lock';
    if(is_link($path)||is_link($lock))throw new RuntimeException('Cadastro VIP indisponível.');
    $fd=@fopen($lock,'c');if($fd===false)throw new RuntimeException('Cadastro VIP indisponível.');@chmod($lock,0600);$tmp=null;
    try{
        if(!flock($fd,$write?LOCK_EX:LOCK_SH))throw new RuntimeException('Cadastro VIP indisponível.');
        $data=['version'=>1,'members'=>[],'audit'=>[]];
        if(is_file($path)){
            $raw=file_get_contents($path);if($raw===false)throw new RuntimeException('Cadastro VIP indisponível.');
            $data=json_decode($raw,true,512,JSON_THROW_ON_ERROR);
            if(!is_array($data)||($data['version']??null)!==1||!is_array($data['members']??null)||!is_array($data['audit']??null))throw new RuntimeException('Cadastro VIP inválido.');
        }
        $result=$fn($data);
        if($write){
            $data['audit']=array_slice($data['audit'],-1000);
            $tmp=tempnam($root,'vip-');if($tmp===false)throw new RuntimeException('Cadastro VIP indisponível.');
            @chmod($tmp,0600);
            $json=json_encode($data,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);
            if(file_put_contents($tmp,$json)!==strlen($json)||!rename($tmp,$path))throw new RuntimeException('Cadastro VIP indisponível.');
        }
        return $result;
    }finally{if(is_string($tmp)&&is_file($tmp))@unlink($tmp);flock($fd,LOCK_UN);fclose($fd);}
}
function plzVipExpiry(string $period,?int $start=null):int {
    $start=$start??time();$months=['1m'=>1,'3m'=>3,'6m'=>6,'12m'=>12];
    if($period==='24h')return $start+86400;
    if(!isset($months[$period]))throw new DomainException('Escolha 24 horas, 1, 3, 6 ou 12 meses.');
    $d=(new DateTimeImmutable('@'.$start))->setTimezone(new DateTimeZone('America/Sao_Paulo'));
    $m=$d->modify('first day of +'.$months[$period].' months');
    return $m->setDate((int)$m->format('Y'),(int)$m->format('n'),min((int)$d->format('j'),(int)$m->format('t')))->getTimestamp();
}
function plzVipActive(mixed $m,?int $now=null):bool {
    return is_array($m)&&($m['active']??false)===true&&(!isset($m['expires_at'])||(is_int($m['expires_at'])&&$m['expires_at']>($now??time())));
}
function plzVipPeriodLabel(?string $p):string {
    return ['24h'=>'Teste 24 horas','1m'=>'1 mês','3m'=>'3 meses','6m'=>'6 meses','12m'=>'1 ano'][$p??'']??'Sem prazo (legado)';
}
function plzVipDate(?int $ts):string {
    return $ts===null?'Sem vencimento':(new DateTimeImmutable('@'.$ts))->setTimezone(new DateTimeZone('America/Sao_Paulo'))->format('d/m/Y H:i');
}
function plzVipOptions():string {
    return '<option value="">Escolher período</option><option value="24h">Teste 24 horas</option><option value="1m">1 mês</option><option value="3m">3 meses</option><option value="6m">6 meses</option><option value="12m">1 ano</option>';
}

function plzVipTrustedRole(?array $u):bool {return is_array($u)&&in_array($u['role']??'',['vip','subscriber','assinante'],true);}
function plzVipEntitled(string $base,?array $u):bool {
    if(!is_array($u))return false;
    $sub=plzVipSubject($u['sub']??null);$email=plzVipEmail($u['email']??null);
    if($sub===null||$email===null)return false;
    if(plzVipTrustedRole($u))return true;
    $key=hash('sha256',$email);
    // A conta foi autenticada pelo login Google já existente. Não aceita alegação do cliente.
    try{
        $member=plzVipRegistry($base,static fn(array &$d)=>$d['members'][$key]??null);
        if(!plzVipActive($member))return false;
        if(isset($member['subject']))return is_string($member['subject'])&&hash_equals($member['subject'],$sub);
        // Primeira utilização vincula a concessão ao identificador estável da conta.
        return plzVipRegistry($base,static function(array &$d)use($key,$sub){
            $m=$d['members'][$key]??null;
            if(!plzVipActive($m))return false;
            if(isset($m['subject']))return is_string($m['subject'])&&hash_equals($m['subject'],$sub);
            $d['members'][$key]['subject']=$sub;return true;
        },true);
    }catch(Throwable $e){return false;}
}
function plzVipInfo(string $base,?array $u):array {
    if(!plzVipEntitled($base,$u))return ['active'=>false,'trial'=>false,'expires_at'=>null];
    if(plzVipTrustedRole($u))return ['active'=>true,'trial'=>false,'expires_at'=>null];
    $email=plzVipEmail($u['email']??null);$key=hash('sha256',$email??'');
    try{$m=plzVipRegistry($base,static fn(array &$d)=>$d['members'][$key]??null);if(plzVipActive($m))return ['active'=>true,'trial'=>($m['period']??'')==='24h','expires_at'=>$m['expires_at']??null];}catch(Throwable $e){}
    return ['active'=>false,'trial'=>false,'expires_at'=>null];
}
function plzVipSet(string $base,array $actor,string $email,bool $active,?string $period=null,?string $targetSub=null):bool {
    if(!plzVipAdmin($actor)||plzVipSubject($actor['sub']??null)===null)throw new DomainException('Apenas administradores podem gerenciar VIP.');
    $email=plzVipEmail($email);if($email===null)throw new DomainException('Informe um e-mail válido da conta Google.');
    $now=time();$expires=$active?plzVipExpiry($period??'',$now):null;
    $key=hash('sha256',$email);$who=plzVipSubject($actor['sub']);$target=plzVipSubject($targetSub);
    return plzVipRegistry($base,static function(array &$d)use($key,$email,$active,$who,$period,$now,$expires,$target){
        $old=$d['members'][$key]??null;
        if(!$active&&($old['active']??false)!==true)return false;
        if($target!==null&&is_string($old['subject']??null)&&!hash_equals($old['subject'],$target))throw new DomainException('O cadastro VIP anterior pertence a outro identificador. Não foi alterado.');
        $m=['email'=>$email,'active'=>$active,'updated'=>$now];
        if($active){$m['period']=$period;$m['expires_at']=$expires;}
        elseif(is_array($old)){if(isset($old['period']))$m['period']=$old['period'];if(isset($old['expires_at']))$m['expires_at']=$old['expires_at'];}
        if($target!==null)$m['subject']=$target;elseif(is_array($old)&&is_string($old['subject']??null))$m['subject']=$old['subject'];
        $d['members'][$key]=$m;
        $d['audit'][]=['email'=>$email,'active'=>$active,'at'=>$now,'admin'=>$who,'period'=>$active?$period:null,'expires_at'=>$expires];
        return true;
    },true);
}
function plzVipList(string $base,array $actor):array {
    if(!plzVipAdmin($actor)||plzVipSubject($actor['sub']??null)===null)throw new DomainException('Acesso administrativo obrigatório.');
    return plzVipRegistry($base,static function(array &$d){
        $list=array_values(array_filter($d['members'],static fn($m)=>is_array($m)&&isset($m['email'])));foreach($list as &$m){$m['effective_active']=plzVipActive($m);$m['expired']=($m['active']??false)===true&&!$m['effective_active'];}unset($m);
        usort($list,static fn($a,$b)=>(int)$b['effective_active']<=>(int)$a['effective_active']?:strcmp($a['email'],$b['email']));
        return $list;
    });
}

function plzVipBadgeMap(string $base):array {return plzVipRegistry($base,static function(array &$d):array{$out=[];foreach($d['members'] as $m){if(plzVipActive($m)&&is_string($m['subject']??null))$out[$m['subject']]=($m['period']??'')==='24h'?'trial':'vip';}return $out;});}
