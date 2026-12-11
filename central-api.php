<?php
declare(strict_types=1);
const SAT_ROOT='https://cdn.star.nesdis.noaa.gov/GOES19/ABI/SECTOR/ssa/GEOCOLOR/';
const DC_FEED='https://www.defesacivil.sc.gov.br/categoria/alerta/feed/';
function satFrames(string $html,int $now):array{
 preg_match_all('~href="(\d{11}_GOES19-ABI-ssa-GEOCOLOR-450x270\.jpg)"~',$html,$matches);$frames=[];
 foreach(array_unique($matches[1]) as $name){
  $year=(int)substr($name,0,4);$day=(int)substr($name,4,3);$hour=(int)substr($name,7,2);$min=(int)substr($name,9,2);
  if($year<2025||$year>2100||$day<1||$day>(date('L',gmmktime(0,0,0,1,1,$year))?366:365)||$hour>23||$min>59)continue;
  $t=gmmktime($hour,$min,0,1,$day,$year);
  if($t>$now+60||$t<$now-10800)continue;
  $frames[$t]=['time'=>gmdate('c',$t),'url'=>SAT_ROOT.$name];
 }
 ksort($frames);return array_slice(array_values($frames),-12);
}
function alertItems(string $xml,int $now):array{
 if(!function_exists('simplexml_load_string')||stripos($xml,'<!DOCTYPE')!==false||stripos($xml,'<!ENTITY')!==false)return [];
 $doc=@simplexml_load_string($xml,'SimpleXMLElement',LIBXML_NONET|LIBXML_NOCDATA);
 if(!$doc||!isset($doc->channel))return [];
 $out=[];
 foreach($doc->channel->item as $i){
  $title=trim(strip_tags((string)$i->title));$link=trim((string)$i->link);$t=strtotime((string)$i->pubDate);
  if(!$t||$t>$now+300||$t<$now-604800||!$title||strlen($title)>1500||!preg_match('~^https://(?:www\.)?defesacivil\.sc\.gov\.br/\d{4}/\d{2}/\d{2}/[a-z0-9-]+/?$~D',$link))continue;
  $out[$link]=['title'=>$title,'url'=>$link,'published'=>gmdate('c',$t)];
 }
 usort($out,fn($a,$b)=>strcmp($b['published'],$a['published']));return array_slice($out,0,8);
}
if(PHP_SAPI==='cli'&&defined('PORTAL_CENTRAL_TEST'))return;
header('Content-Type: application/json; charset=utf-8');header('X-Content-Type-Options: nosniff');header('Cache-Control: no-store');
function answer(int $code,array $d):void{http_response_code($code);echo json_encode($d,JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES|JSON_INVALID_UTF8_SUBSTITUTE);exit;}
if(($_SERVER['REQUEST_METHOD']??'GET')!=='GET')answer(405,['message'=>'Método não permitido.']);
$kind=$_GET['kind']??'';if($kind==='sat')answer(410,['message'=>'A animação oficial está disponível diretamente no vídeo NOAA.','url'=>SAT_ROOT.'GOES19-SSA-GEOCOLOR-900x540.mp4']);if($kind!=='alerts')answer(400,['message'=>'Fonte inválida.']);
if(getenv('PORTAL_CENTRAL_ENABLED')==='0')answer(503,['message'=>'Fonte temporariamente desativada.']);
$ttl=$kind==='sat'?600:180;$dir=dirname(__DIR__,2).'/portal-central-cache';
if(!is_dir($dir)&&!@mkdir($dir,0700,true)&&!is_dir($dir))answer(503,['message'=>'Cache indisponível.']);
$file=$dir.'/'.$kind.'.json';$lock=@fopen($dir.'/'.$kind.'.lock','c');
function readEntry(string $f):array{$v=is_file($f)?json_decode((string)@file_get_contents($f),true):null;return is_array($v)?$v:[];}
function saveEntry(string $f,array $v):bool{$tmp=$f.'.tmp';if(@file_put_contents($tmp,json_encode($v),LOCK_EX)===false)return false;@chmod($tmp,0600);return @rename($tmp,$f);}
function presentEntry(array $e,int $now,string $kind,bool $failed=false):void{
 if(!isset($e['saved'],$e['items'])||$e['saved']<$now-3600)answer(503,['message'=>'Fonte indisponível. Consulte o canal oficial.']);
 $items=$e['items'];if($kind==='sat')$items=array_values(array_filter($items,fn($i)=>strtotime($i['time'])>=$now-10800));
 if($kind==='sat'&&!$items)answer(503,['message'=>'Sem imagens recentes.']);
 answer(200,['items'=>$items,'fetched_at'=>gmdate('c',$e['saved']),'stale'=>$failed||($kind==='sat'&&strtotime(end($items)['time'])<$now-2700)]);
}
$now=time();$e=readEntry($file);if(($e['next']??0)>$now)presentEntry($e,$now,$kind,$e['failed']??false);
if(!$lock||!flock($lock,LOCK_EX|LOCK_NB))presentEntry($e,$now,$kind,true);
$e=readEntry($file);$now=time();if(($e['next']??0)>$now)presentEntry($e,$now,$kind,$e['failed']??false);
$e['next']=$now+$ttl;$e['failed']=true;if(!saveEntry($file,$e)||!function_exists('curl_init'))presentEntry($e,$now,$kind,true);
$ch=curl_init($kind==='sat'?SAT_ROOT:DC_FEED);$body='';
curl_setopt_array($ch,[CURLOPT_RETURNTRANSFER=>false,CURLOPT_CONNECTTIMEOUT=>5,CURLOPT_TIMEOUT=>12,CURLOPT_PROTOCOLS=>CURLPROTO_HTTPS,CURLOPT_FOLLOWLOCATION=>false,CURLOPT_SSL_VERIFYPEER=>true,CURLOPT_SSL_VERIFYHOST=>2,CURLOPT_ENCODING=>'',CURLOPT_USERAGENT=>'PortalLivreSom/1.0 (+https://portal.livresom.com/)',CURLOPT_WRITEFUNCTION=>function($ch,$chunk)use(&$body){if(strlen($body)+strlen($chunk)>4000000)return 0;$body.=$chunk;return strlen($chunk);}]);
$ok=curl_exec($ch);$code=(int)curl_getinfo($ch,CURLINFO_HTTP_CODE);curl_close($ch);
if($ok&&$code===200){
 $items=$kind==='sat'?satFrames($body,$now):alertItems($body,$now);
 // Empty or unparseable feed is not proof of an all-clear.
 if($items){$entry=['items'=>$items,'saved'=>$now,'next'=>$now+$ttl,'failed'=>false];if(saveEntry($file,$entry))presentEntry($entry,$now,$kind);}
}
presentEntry($e,$now,$kind,true);
