<?php
declare(strict_types=1);
// INPE BIG/STAC, radar Araranguá (SDC/SC), CC BY 4.0.
const RADAR_BOX=[-51.9809365,-31.166759,-46.7444365,-26.66109433];
const RADAR_TTL=300;
function radarFrames(array $doc,int $now):array{
 $frames=[];
 foreach($doc['features']??[] as $f){
  $p=$f['properties']??[];$a=$f['assets']['thumbnail']??[];$box=$f['bbox']??[];
  if(($p['radar']??'')!=='ararangua'||($p['owner']??'')!=='sdcsc'||count($box)!==4)continue;
  foreach(RADAR_BOX as $i=>$v)if(!is_numeric($box[$i])||abs((float)$box[$i]-$v)>0.00001)continue 2;
  $t=strtotime($p['datetime']??'');$url=$a['href']??'';
  if(!$t||$t>$now+60||$t<$now-7200||!is_string($url)||!preg_match('~^https://data\.inpe\.br/bdc/data/br-weather-radar-cappi/sdcsc/ararangua/cappi/cappi3km/[0-9]{4}/[0-9]{2}/[A-Za-z0-9_-]+\.png$~D',$url))continue;
  $hash=$a['checksum:multihash']??null;
  $frames[$t]=['time'=>gmdate('c',$t),'url'=>$url,'hash'=>is_string($hash)&&preg_match('/^[0-9a-f]{68}$/D',$hash)?$hash:null];
 }
 ksort($frames);$frames=array_values($frames);
 if(count($frames)>12){$all=$frames;$frames=[];for($i=0;$i<12;$i++)$frames[]=$all[(int)round($i*(count($all)-1)/11)];}
 return $frames;
}
if(PHP_SAPI==='cli'&&defined('PORTAL_RADAR_TEST'))return;
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: public, max-age=60');
function reply(int $code,array $data):void{http_response_code($code);echo json_encode($data,JSON_UNESCAPED_UNICODE|JSON_UNESCAPED_SLASHES);exit;}
if(($_SERVER['REQUEST_METHOD']??'GET')!=='GET')reply(405,['message'=>'Método não permitido.']);
if(getenv('PORTAL_RADAR_ENABLED')==='0')reply(503,['message'=>'Radar temporariamente desativado.']);
$dir=dirname(__DIR__,2).'/portal-radar-cache';
if(!is_dir($dir)&&!@mkdir($dir,0700,true)&&!is_dir($dir))reply(503,['message'=>'Cache indisponível.']);
$file=$dir.'/ararangua.json';$lock=@fopen($dir.'/ararangua.lock','c');
if(!$lock)reply(503,['message'=>'Cache indisponível.']);
function loadCache(string $file):array{$d=is_file($file)?json_decode((string)@file_get_contents($file),true):null;return is_array($d)?$d:[];}
function storeCache(string $file,array $data):bool{$tmp=$file.'.tmp';if(@file_put_contents($tmp,json_encode($data),LOCK_EX)===false)return false;@chmod($tmp,0600);return @rename($tmp,$file);}
function present(array $entry,int $now,bool $failed=false):void{
 $frames=array_values(array_filter($entry['frames']??[],fn($f)=>strtotime($f['time']??'')>=$now-7200));
 if(!$frames)reply(503,['message'=>'Sem imagens recentes disponíveis. Consulte o radar oficial.']);
 $last=strtotime($frames[count($frames)-1]['time']);
 reply(200,['radar'=>'Araranguá / Defesa Civil SC','bbox'=>RADAR_BOX,'frames'=>$frames,'fetched_at'=>gmdate('c',(int)($entry['saved']??$now)),'stale'=>$failed||$last<$now-1800,'source'=>'INPE / SDC-SC','license'=>'CC BY 4.0']);
}
$now=time();$cache=loadCache($file);
if(($cache['next']??0)>$now)present($cache,$now,($cache['failed']??false));
if(!flock($lock,LOCK_EX|LOCK_NB))present($cache,$now,true);
$cache=loadCache($file);$now=time();
if(($cache['next']??0)>$now)present($cache,$now,($cache['failed']??false));
if(!function_exists('curl_init'))present($cache,$now,true);
$cache['next']=$now+RADAR_TTL;$cache['failed']=true;
if(!storeCache($file,$cache))reply(503,['message'=>'Cache indisponível.']);
$query=['collections'=>['br-weather-radar-cappi-1'],'datetime'=>gmdate('Y-m-d\TH:i:s\Z',$now-7200).'/'.gmdate('Y-m-d\TH:i:s\Z',$now),'query'=>['radar'=>['eq'=>'ararangua']],'limit'=>50];
$ch=curl_init('https://data.inpe.br/bdc/stac/v1/search');
curl_setopt_array($ch,[CURLOPT_POST=>true,CURLOPT_POSTFIELDS=>json_encode($query),CURLOPT_RETURNTRANSFER=>true,CURLOPT_CONNECTTIMEOUT=>5,CURLOPT_TIMEOUT=>15,CURLOPT_PROTOCOLS=>CURLPROTO_HTTPS,CURLOPT_FOLLOWLOCATION=>false,CURLOPT_SSL_VERIFYPEER=>true,CURLOPT_SSL_VERIFYHOST=>2,CURLOPT_USERAGENT=>'PortalLivreSom/1.0 (+https://portal.livresom.com/) ',CURLOPT_HTTPHEADER=>['Accept: application/json','Content-Type: application/json']]);
$raw=curl_exec($ch);$code=(int)curl_getinfo($ch,CURLINFO_HTTP_CODE);curl_close($ch);
if($code===200&&is_string($raw)&&strlen($raw)<3000000){
 $doc=json_decode($raw,true);$frames=is_array($doc)?radarFrames($doc,$now):[];
 if($frames){$entry=['frames'=>$frames,'saved'=>$now,'next'=>$now+RADAR_TTL,'failed'=>false];if(storeCache($file,$entry))present($entry,$now);}
}
present($cache,$now,true);
