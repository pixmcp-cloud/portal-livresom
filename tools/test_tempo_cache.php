<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
define('PORTAL_MET_UNIT_TEST',true);
require __DIR__.'/../tempo-api.php';
function check($condition,$msg){if(!$condition)throw new RuntimeException($msg);}
$now=strtotime('2026-12-10T20:00:00Z');
check(nextAllowed($now,[])===$now+10800,'minimum TTL');
check(nextAllowed($now,['expires'=>gmdate('D, d M Y H:i:s',$now+3600).' GMT'])===$now+10800,'short expiry ignored');
check(nextAllowed($now,['expires'=>gmdate('D, d M Y H:i:s',$now+14400).' GMT'])===$now+14400,'long expiry respected');
check(nextAllowed($now,['retry-after'=>'18000'])===$now+18000,'retry seconds');
check(nextAllowed($now,['retry-after'=>gmdate('D, d M Y H:i:s',$now+21600).' GMT'])===$now+21600,'retry date');
$c=portalMetCities();check(count($c)===16,'cities');check(count(array_unique(array_map('json_encode',$c)))===16,'unique city coordinates');check($c['sombrio']===[-29.1080,-49.6328],'Sombrio municipal coordinates');check($c['passo-de-torres']!==$c['torres'],'distinct locations');
$data=['properties'=>['meta'=>['updated_at'=>gmdate('c',$now-3600)],'timeseries'=>[['time'=>gmdate('c',$now),'data'=>['instant'=>['details'=>['air_temperature'=>24]]]],['time'=>gmdate('c',$now+3600),'data'=>['instant'=>['details'=>['air_temperature'=>25]]]]]]];
check(validForecast($data,$now),'valid fixture');check(!validForecast($data,$now+86400),'stale fixture');
$bad=$data;$bad['properties']['timeseries'][1]['time']=$bad['properties']['timeseries'][0]['time'];check(!validForecast($bad,$now),'duplicate time');
check(!validForecast(['properties'=>['timeseries'=>[]]],$now),'missing fields');
$f=tempnam(sys_get_temp_dir(),'portalwx');check(store($f,['retry_after'=>$now+10800]),'atomic write');check(json_decode(file_get_contents($f),true)['retry_after']===$now+10800,'stored marker');unlink($f);
echo "PASS: cache TTL, expiry, retry, 16 distinct coordinates, data validation and cache write; no upstream requests.\n";
