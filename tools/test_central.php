<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
define('PORTAL_CENTRAL_TEST',true);require __DIR__.'/../central-api.php';
function check($v,$s){if(!$v)throw new RuntimeException($s);}
$now=strtotime('2026-12-11T01:53:00Z');
$names=['20263450130','20263450120','20263450120','20263450230','20263440000'];
$html='';foreach($names as $n)$html.='<a href="'.$n.'_GOES19-ABI-ssa-GEOCOLOR-450x270.jpg">image</a>';
$f=satFrames($html,$now);check(count($f)===2,'valid distinct recent images only');check($f[0]['time']===gmdate('c',strtotime('2026-12-11T01:20:00Z')),'ascending timestamps');check(str_starts_with($f[0]['url'],SAT_ROOT),'source');
$xml='<rss><channel><item><title>AVISO DE TESTE</title><link>https://www.defesacivil.sc.gov.br/2026/12/10/aviso-teste/</link><pubDate>Thu, 10 Dec 2026 06:20:33 +0000</pubDate></item><item><title>INVALIDO</title><link>https://evil.example/2026/12/10/aviso/</link><pubDate>Thu, 10 Dec 2026 06:20:33 +0000</pubDate></item></channel></rss>';
$a=alertItems($xml,$now);check(count($a)===1,'official link filter');check($a[0]['title']==='AVISO DE TESTE','title');check(!isset($a[0]['active']),'no inferred validity');check(alertItems('<!DOCTYPE x [<!ENTITY e SYSTEM "file:///etc/passwd">]><rss/>',$now)===[],'XML entity blocked');
echo "PASS: satellite chronology, duplicate/future/stale exclusion, official URL, XML safety and no inferred alert validity.\n";
