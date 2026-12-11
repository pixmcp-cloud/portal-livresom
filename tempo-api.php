<?php
declare(strict_types=1);
// MET Norway: https://docs.api.met.no/doc/TermsOfService.html
// Owner explicitly accepted MET terms and authorized free activation on 2026-12-10.
// PORTAL_MET_ENABLED=0 remains an emergency shutdown override.
// Global Locationforecast: >=3 hours between identical upstream requests.
const PORTAL_MET_MIN_TTL=10800;
function nextAllowed(int $now,array $headers):int {
    $expires=strtotime($headers['expires']??'')?:0;
    $retry=$headers['retry-after']??'';
    $retryAt=ctype_digit($retry)?$now+(int)$retry:(strtotime($retry)?:0);
    return max($now+PORTAL_MET_MIN_TTL,$expires,$retryAt);
}
function portalMetCities():array {
    // Municipal reference points, not street-level or station observations.
    // Source: kelvins/municipios-brasileiros, revision 503e2f70 (MIT).
    return ['ararangua'=>[-28.9356,-49.4918],'arroio-do-silva'=>[-28.9806,-49.4237],'gaivota'=>[-29.1527,-49.5841],'criciuma'=>[-28.6723,-49.3729],'ermo'=>[-28.9869,-49.6430],'jacinto-machado'=>[-28.9961,-49.7623],'maracaja'=>[-28.8475,-49.4539],'meleiro'=>[-28.8244,-49.6378],'morro-grande'=>[-28.8006,-49.7214],'passo-de-torres'=>[-29.3099,-49.7220],'praia-grande'=>[-29.1918,-49.9525],'santa-rosa-do-sul'=>[-29.1313,-49.7109],'sao-joao-do-sul'=>[-29.2154,-49.8094],'sombrio'=>[-29.1080,-49.6328],'timbe-do-sul'=>[-28.8287,-49.8420],'torres'=>[-29.3334,-49.7333],'turvo'=>[-28.9272,-49.6831]];
}
function validForecast($data,int $now):bool {
    if(!is_array($data))return false;
    $updated=strtotime($data['properties']['meta']['updated_at']??'');
    $rows=$data['properties']['timeseries']??null;
    if(!$updated||$updated>$now+300||$updated<$now-86400||!is_array($rows)||!count($rows))return false;
    $last=0;$future=false;
    foreach($rows as $row){
        $t=strtotime($row['time']??'');
        $d=$row['data']['instant']['details']??null;
        if(!$t||$t<=$last||!is_array($d)||!isset($d['air_temperature'])||!is_numeric($d['air_temperature']))return false;
        $last=$t;if($t>=$now)$future=true;
    }
    return $future;
}
function store(string $file,array $data):bool {
    $tmp=$file.'.tmp';
    $encoded=json_encode($data,JSON_INVALID_UTF8_SUBSTITUTE);
    if($encoded===false||@file_put_contents($tmp,$encoded,LOCK_EX)===false)return false;
    @chmod($tmp,0600);return @rename($tmp,$file);
}
if(PHP_SAPI==='cli'&&defined('PORTAL_MET_UNIT_TEST'))return;
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');
function fail(int $code,string $message):void {http_response_code($code);echo json_encode(['message'=>$message],JSON_UNESCAPED_UNICODE);exit;}
function deliver(array $cached,bool $stale=false):void {
    $data=$cached['data'];
    $data['portal_stale']=$stale;
    $data['portal_retrieved_at']=gmdate('c',(int)($cached['saved']??time()));
    $data['portal_next_update_at']=gmdate('c',(int)($cached['expires']??time()));
    echo json_encode($data,JSON_UNESCAPED_UNICODE|JSON_INVALID_UTF8_SUBSTITUTE);exit;
}
if(($_SERVER['REQUEST_METHOD']??'GET')!=='GET')fail(405,'Método não permitido.');
$cities=portalMetCities();$city=$_GET['city']??'sombrio';
if(!is_string($city)||!isset($cities[$city]))fail(400,'Cidade inválida.');
if(getenv('PORTAL_MET_ENABLED')==='0')fail(503,'Fonte meteorológica temporariamente desativada.');
if(!function_exists('curl_init'))fail(503,'Conexão meteorológica indisponível.');
$dir=dirname(__DIR__,2).'/portal-tempo-cache-v2';
if(!is_dir($dir)&&!@mkdir($dir,0700,true)&&!is_dir($dir))fail(503,'Cache indisponível.');
$file=$dir.'/'.$city.'.json';$lock=@fopen($dir.'/'.$city.'.lock','c');
if(!$lock||!flock($lock,LOCK_EX|LOCK_NB))fail(503,'Atualização em andamento. Tente novamente em instantes.');
$cached=is_file($file)?json_decode((string)@file_get_contents($file),true):null;
$cached=is_array($cached)?$cached:[];$now=time();
$valid=isset($cached['data'])&&validForecast($cached['data'],$now);
if($valid&&($cached['expires']??0)>$now)deliver($cached);
function staleOrFail(array $cached,bool $valid,int $now):void{
    if($valid&&($cached['saved']??0)>$now-21600)deliver($cached,true);
    fail(503,'Fonte meteorológica temporariamente indisponível.');
}
if(($cached['retry_after']??0)>$now)staleOrFail($cached,$valid,$now);
// One outbound request at a time across all sixteen municipalities.
$global=@fopen($dir.'/upstream.lock','c');
if(!$global||!flock($global,LOCK_EX|LOCK_NB))staleOrFail($cached,$valid,$now);
$rateFile=$dir.'/upstream-rate.json';
$rate=is_file($rateFile)?json_decode((string)@file_get_contents($rateFile),true):null;
if(($rate['until']??0)>$now)staleOrFail($cached,$valid,$now);
$pauseFile=$dir.'/upstream-pause.json';
$pause=is_file($pauseFile)?json_decode((string)@file_get_contents($pauseFile),true):null;
if(($pause['until']??0)>$now)staleOrFail($cached,$valid,$now);
// Reserve the minimum retry interval before any network request; fail closed if unwritable.
$cached['retry_after']=$now+PORTAL_MET_MIN_TTL;
if(!store($file,$cached)||!store($rateFile,['until'=>$now+2]))fail(503,'Não foi possível reservar o cache.');
[$lat,$lon]=$cities[$city];
$url='https://api.met.no/weatherapi/locationforecast/2.0/compact?'.http_build_query(['lat'=>$lat,'lon'=>$lon]);
$headers=[];$req=['Accept: application/json'];if($valid&&!empty($cached['last_modified']))$req[]='If-Modified-Since: '.$cached['last_modified'];
$ch=curl_init($url);
curl_setopt_array($ch,[CURLOPT_RETURNTRANSFER=>true,CURLOPT_CONNECTTIMEOUT=>5,CURLOPT_TIMEOUT=>10,CURLOPT_FOLLOWLOCATION=>true,CURLOPT_MAXREDIRS=>2,CURLOPT_PROTOCOLS=>CURLPROTO_HTTPS,CURLOPT_REDIR_PROTOCOLS=>CURLPROTO_HTTPS,CURLOPT_SSL_VERIFYPEER=>true,CURLOPT_SSL_VERIFYHOST=>2,CURLOPT_ENCODING=>'',CURLOPT_USERAGENT=>'PortalLivreSom/1.1 (+https://portal.livresom.com/)',CURLOPT_HTTPHEADER=>$req,CURLOPT_HEADERFUNCTION=>function($ch,$line)use(&$headers){if(stripos($line,'HTTP/')===0)$headers=[];$parts=explode(':',$line,2);if(count($parts)===2)$headers[strtolower(trim($parts[0]))]=trim($parts[1]);return strlen($line);}]);
$body=curl_exec($ch);$code=(int)curl_getinfo($ch,CURLINFO_HTTP_CODE);curl_close($ch);
$now=time();$expires=nextAllowed($now,$headers);
if($code===304&&$valid){$cached['expires']=$expires;$cached['saved']=$now;$cached['retry_after']=0;if(!store($file,$cached))fail(503,'Cache indisponível.');deliver($cached);}
if(in_array($code,[200,203],true)&&is_string($body)){
    $data=json_decode($body,true);
    if(validForecast($data,$now)){
        $data['portal_deprecated']=$code===203;
        $entry=['data'=>$data,'expires'=>$expires,'saved'=>$now,'last_modified'=>$headers['last-modified']??null,'retry_after'=>0];
        if(!store($file,$entry))fail(503,'Cache indisponível.');
        deliver($entry);
    }
}
$cached['retry_after']=$expires;store($file,$cached);
if(in_array($code,[403,429,502,503],true))store($pauseFile,['until'=>$expires]);
staleOrFail($cached,$valid,$now);
