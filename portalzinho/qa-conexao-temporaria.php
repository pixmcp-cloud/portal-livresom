<?php
declare(strict_types=1);
// Diagnóstico temporário, acesso por token aleatório e expiração. Não retorna segredos.
header('Content-Type: application/json');header('Cache-Control: no-store, private');header('X-Content-Type-Options: nosniff');
function qaout(int $s,array $d):never{http_response_code($s);echo json_encode($d,JSON_UNESCAPED_UNICODE);exit;}
if(time()>1798320333||!hash_equals('a1b0e1f1f4ebb8226ed124b3f81d94500ea1c0e305eab228ffd46a11c51723b4',hash('sha256',$_SERVER['HTTP_X_PLZ_QA_TOKEN']??'')))qaout(404,[]);
$priv='/home/u919125494/domains/livresom.com/portalzinho-config.php';
$base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';
function cleanQa(string $k):string{$k=trim($k,"\"' \t\r\n");return str_starts_with($k,'LLM_')?$k:'';}
function readQa(string $p):array {if(!is_readable($p))return [];try{$v=include $p;return is_array($v)?$v:[];}catch(Throwable $e){return [];}}
$cfg=readQa($priv);$fileKey=cleanQa((string)($cfg['api_key']??''));$envKey=cleanQa((string)(getenv('PORTALZINHO_API_KEY')?:getenv('MODEL_API_KEY')?:''));$key=$fileKey?:$envKey;
$expected='a6692ae5069347218dd4baa6b596122b32b9eaacca3dbf66bbb0e1fbfc50dff0';
if(($_SERVER['REQUEST_METHOD']??'')==='POST'){
 $d=json_decode((string)file_get_contents('php://input'),true);
 $k=cleanQa(is_string($d['key']??null)?$d['key']:'');
 if($k===''||!hash_equals($expected,hash('sha256',$k)))qaout(403,['ok'=>false,'error'=>'unexpected_key']);
 if(hash_equals($expected,hash('sha256',$key)))qaout(200,['ok'=>true,'changed'=>false,'key_match'=>true]);
 $dir=dirname($priv);$real=realpath($dir);$web=realpath(__DIR__);
 if($real!==$dir||$web===false||str_starts_with($real,$web.'/')||$real===$web||is_link($priv)||!is_writable($dir))qaout(503,['ok'=>false,'error'=>'private_dir_unwritable']);
 if(is_file($priv)&&!is_readable($priv))qaout(503,['ok'=>false,'error'=>'existing_config_unreadable']);
 $cfg['api_key']=$k;
 $new="<?php return ".var_export($cfg,true).";\n";
 if(is_file($priv)){$bak=$dir.'/.portalzinho-config-qa-backup-'.gmdate('YmdHis').'.php';if(!copy($priv,$bak))qaout(503,['ok'=>false,'error'=>'backup_failed']);chmod($bak,0600);}
 $tmp=tempnam($dir,'.plz-config-');if($tmp===false)qaout(503,['ok'=>false,'error'=>'tmp_failed']);chmod($tmp,0600);
 if(file_put_contents($tmp,$new)!==strlen($new)||!rename($tmp,$priv)){@unlink($tmp);qaout(503,['ok'=>false,'error'=>'write_failed']);}
 @chmod($priv,0600);$v=readQa($priv);qaout(200,['ok'=>true,'changed'=>true,'key_match'=>hash_equals($expected,hash('sha256',cleanQa((string)($v['api_key']??''))))]);
}
if(($_SERVER['REQUEST_METHOD']??'')!=='GET')qaout(405,[]);
$log=$base.'/portalzinho-history/api-diagnostico.log';$events=[];
if(is_readable($log)&&!is_link($log)){
 $fp=fopen($log,'r');if($fp){$n=filesize($log);if($n>16000)fseek($fp,-16000,SEEK_END);$tail=stream_get_contents($fp);fclose($fp);
 foreach(array_slice(explode("\n",trim((string)$tail)),-12) as $line){$r=json_decode($line,true);if(!is_array($r))continue;$err=(string)($r['error']??'');$events[]=['ts'=>$r['ts']??null,'http'=>isset($r['http'])?(int)$r['http']:null,'ok'=>$r['ok']??null,'finish'=>$r['finish']??null,'event'=>$r['event']??null,'code'=>preg_match('/^[A-Za-z0-9_.-]{1,100}$/D',$err)?$err:null];}}
}
$provider=null;
if($key!==''&&function_exists('curl_init')){
 $ch=curl_init('https://api.meta.ai/v1/models/muse-ember-1.1');
 curl_setopt_array($ch,[CURLOPT_RETURNTRANSFER=>true,CURLOPT_CONNECTTIMEOUT=>6,CURLOPT_TIMEOUT=>12,CURLOPT_FOLLOWLOCATION=>false,CURLOPT_HTTPHEADER=>['Authorization: Bearer '.$key,'Accept: application/json']]);$raw=curl_exec($ch);$http=(int)curl_getinfo($ch,CURLINFO_RESPONSE_CODE);curl_close($ch);
 $d=is_string($raw)?json_decode($raw,true):null;$e=(string)($d['error']['code']??'');$provider=['http'=>$http,'model_present'=>($d['id']??null)==='muse-ember-1.1','error'=>preg_match('/^[A-Za-z0-9_.-]{1,100}$/D',$e)?$e:null];
}
qaout(200,['config_readable'=>is_readable($priv),'key_present'=>$key!=='','key_match'=>$key!==''&&hash_equals($expected,hash('sha256',$key)),'source'=>$fileKey?'file':($envKey?'env':'none'),'provider'=>$provider,'events'=>$events]);
