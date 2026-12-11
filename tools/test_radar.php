<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
define('PORTAL_RADAR_TEST',true);require __DIR__.'/../radar-api.php';
function check($ok,$msg){if(!$ok)throw new RuntimeException($msg);}
$now=strtotime('2026-12-11T02:00:00Z');$features=[];
for($i=0;$i<20;$i++){
 $t=$now-$i*300;
 $features[]=['bbox'=>RADAR_BOX,'properties'=>['radar'=>'ararangua','owner'=>'sdcsc','datetime'=>gmdate('c',$t)],'assets'=>['thumbnail'=>['href'=>'https://data.inpe.br/bdc/data/br-weather-radar-cappi/sdcsc/ararangua/cappi/cappi3km/2026/12/Radar_'.$i.'.png','checksum:multihash'=>str_repeat('a',68)]]];
}
$f=radarFrames(['features'=>$features],$now);
check(count($f)===12,'sample cap');
check($f[0]['time']===gmdate('c',$now-19*300)&&end($f)['time']===gmdate('c',$now),'chronological boundaries');
$bad=$features[0];$bad['assets']['thumbnail']['href']='https://evil.example/test.png';check(radarFrames(['features'=>[$bad]],$now)===[],'untrusted URL');
$bad=$features[0];$bad['bbox'][0]=0;check(radarFrames(['features'=>[$bad]],$now)===[],'invalid bounding box');
$bad=$features[0];$bad['properties']['radar']='lontras';check(radarFrames(['features'=>[$bad]],$now)===[],'wrong radar');
$bad=$features[0];$bad['properties']['datetime']=gmdate('c',$now-7201);check(radarFrames(['features'=>[$bad]],$now)===[],'old data');
check(count(radarFrames(['features'=>[$features[0],$features[0]]],$now))===1,'deduplicate');
check(RADAR_TTL===300,'five minute cache');
echo "PASS: radar cap, chronology, allowlist, bbox, radar ID, stale data, duplicates and cache.\n";
