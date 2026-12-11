<?php
declare(strict_types=1);
// Only enable after the site owner has reviewed MET Norway's terms.
// Set PORTAL_MET_ENABLED=1 in the server environment, not in public source.
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');
function fail(int $code,string $message): void { http_response_code($code); echo json_encode(['message'=>$message],JSON_UNESCAPED_UNICODE); exit; }
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') !== 'GET') fail(405,'Método não permitido.');
$cities=['ararangua'=>[-28.94,-49.49],'arroio-do-silva'=>[-28.98,-49.41],'gaivota'=>[-29.15,-49.58],'criciuma'=>[-28.68,-49.37],'ermo'=>[-28.99,-49.64],'jacinto-machado'=>[-28.99,-49.76],'meleiro'=>[-28.83,-49.64],'morro-grande'=>[-28.8,-49.72],'passo-de-torres'=>[-29.34,-49.73],'praia-grande'=>[-29.19,-49.95],'santa-rosa-do-sul'=>[-29.14,-49.71],'sao-joao-do-sul'=>[-29.22,-49.81],'sombrio'=>[-29.11,-49.81],'timbe-do-sul'=>[-28.83,-49.85],'torres'=>[-29.34,-49.73],'turvo'=>[-28.93,-49.68]];
$city=$_GET['city']??'sombrio';
if(!is_string($city)||!isset($cities[$city]))fail(400,'Cidade inválida.');
if(getenv('PORTAL_MET_ENABLED')!=='1')fail(503,'A fonte externa aguarda ativação pelo responsável do portal.');
if(!function_exists('curl_init'))fail(503,'Conexão meteorológica indisponível.');
// Private cache outside public_html, never user-controlled paths.
$dir=dirname(__DIR__,2).'/portal-tempo-cache';
if(!is_dir($dir)&&!@mkdir($dir,0700,true)&&!is_dir($dir))fail(503,'Cache indisponível.');
$file=$dir.'/'.$city.'.json';$lock=@fopen($dir.'/'.$city.'.lock','c');
if(!$lock||!flock($lock,LOCK_EX))fail(503,'Cache ocupado.');
$cached=is_file($file)?json_decode((string)@file_get_contents($file),true):null;
function deliver(array $data,bool $stale=false):void { $data['portal_stale']=$stale; echo json_encode($data,JSON_UNESCAPED_UNICODE|JSON_INVALID_UTF8_SUBSTITUTE);exit; }
$now=time();
if(is_array($cached)&&isset($cached['data'],$cached['expires'])&&$cached['expires']>$now)deliver($cached['data']);
if(is_array($cached)&&($cached['retry_after']??0)>$now){if(isset($cached['data'])&&($cached['saved']??0)>$now-21600)deliver($cached['data'],true);fail(503,'Fonte temporariamente indisponível.');}
[$lat,$lon]=$cities[$city];
$url='https://api.met.no/weatherapi/locationforecast/2.0/compact?'.http_build_query(['lat'=>$lat,'lon'=>$lon]);
$headers=[];$req=['Accept: application/json'];if(!empty($cached['last_modified']))$req[]='If-Modified-Since: '.$cached['last_modified'];
$ch=curl_init($url);curl_setopt_array($ch,[CURLOPT_RETURNTRANSFER=>true,CURLOPT_CONNECTTIMEOUT=>5,CURLOPT_TIMEOUT=>10,CURLOPT_FOLLOWLOCATION=>false,CURLOPT_PROTOCOLS=>CURLPROTO_HTTPS,CURLOPT_SSL_VERIFYPEER=>true,CURLOPT_SSL_VERIFYHOST=>2,CURLOPT_ENCODING=>'',CURLOPT_USERAGENT=>'PortalLivreSom/1.0 (+https://portal.livresom.com/)',CURLOPT_HTTPHEADER=>$req,CURLOPT_HEADERFUNCTION=>function($ch,$line)use(&$headers){$parts=explode(':',$line,2);if(count($parts)===2)$headers[strtolower(trim($parts[0]))]=trim($parts[1]);return strlen($line);}]);
$body=curl_exec($ch);$code=(int)curl_getinfo($ch,CURLINFO_HTTP_CODE);curl_close($ch);
$expires=max($now+900,strtotime($headers['expires']??'')?:0);
function store(string $file,array $data):void{$tmp=$file.'.tmp';if(@file_put_contents($tmp,json_encode($data,JSON_INVALID_UTF8_SUBSTITUTE),LOCK_EX)!==false){@chmod($tmp,0600);@rename($tmp,$file);}}
if($code===304&&isset($cached['data'])){$cached['expires']=$expires;$cached['saved']=$now;$cached['retry_after']=0;store($file,$cached);deliver($cached['data']);}
if($code===200&&is_string($body)){$data=json_decode($body,true);if(is_array($data)&&!empty($data['properties']['timeseries'])){store($file,['data'=>$data,'expires'=>$expires,'saved'=>$now,'last_modified'=>$headers['last-modified']??null,'retry_after'=>0]);deliver($data);}}
$cached=is_array($cached)?$cached:[];$cached['retry_after']=$now+900;store($file,$cached);
if(isset($cached['data'])&&($cached['saved']??0)>$now-21600)deliver($cached['data'],true);
fail(503,'Fonte meteorológica indisponível. Tente mais tarde.');
