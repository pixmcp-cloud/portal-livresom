<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli')exit(2);
define('LS_PRO_CONTEXT',true);
require dirname(__DIR__).'/portal-profissional-lib.php';
require dirname(__DIR__).'/portal-publicacao-privada.php';
$base=sys_get_temp_dir().'/coluna-horario-qa-'.bin2hex(random_bytes(8));
mkdir($base,0700);
$n=0;
function eq2($a,$b){global $n;if($a!==$b)throw new RuntimeException('assert '.($n+1).' '.var_export([$a,$b],true));$n++;}
function ts(string $s):int{return (new DateTimeImmutable($s,new DateTimeZone('America/Sao_Paulo')))->getTimestamp();}
try{
 eq2(pro_column_due(ts('2026-12-29 11:59:59')),ts('2026-12-29 12:00:00'));
 eq2(pro_column_due(ts('2026-12-29 12:00:00')),ts('2026-12-29 12:00:00'));
 eq2(pro_column_due(ts('2026-12-29 12:00:01')),ts('2026-12-30 12:00:00'));
 eq2(pro_column_due(ts('2026-12-31 23:00:00')),ts('2027-01-01 12:00:00'));
 putenv('LS_COLUMN_DIRECT_QA=1');touch($base.'/column-direct-qa.enabled');
 $authors=['franco'=>['name'=>'Fixture A'],'pimentel'=>['name'=>'Fixture B']];
 $f=['role'=>'columnist','author'=>'franco','sub'=>'123'];
 $g=['role'=>'columnist','author'=>'pimentel','sub'=>'124'];
 $data=['title'=>'Título QA','subtitle'=>'Subtítulo','body'=>'Texto de teste','credit'=>'QA','caption'=>'QA','tema'=>'humor','action'=>'save'];
 $photo=pro_photo(base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+yKD0AAAAASUVORK5CYII='));
 $rev=null;$id=pro_save($base,$f,$authors,$data,$photo,$rev);
 eq2($rev,1);
 $job=pro_stage_column($base,$f,$authors,$id,$rev);
 $draft=pro_store($base,'drafts',fn($x)=>$x[$id]);
 $key='publication-'.$id;
 pro_store($base,$key,function(&$x){$x['requested_at']=ts('2026-12-29 12:01:00');},true);
 $original=pro_store($base,$key,fn($x)=>$x);
 eq2(pro_column_state($base,$draft,[],ts('2026-12-30 11:59:59'))['state'],'scheduled');
 eq2(pro_column_state($base,$draft,[],ts('2026-12-30 12:00:00'))['state'],'pending');
 eq2(pro_column_state($base,$draft,[],ts('2026-12-30 12:15:00'))['state'],'delayed');
 eq2(pro_column_state($base,$draft,[],ts('2026-12-29 12:02:00'))['due_label'],'30/12/2026 às 12h');
 $repeat=pro_save($base,$f,$authors,$data,$photo,$rev);
 eq2($repeat,$id);eq2($rev,1);
 eq2(pro_stage_column($base,$f,$authors,$repeat,$rev),$job);
 $other=pro_save($base,$f,$authors,array_replace($data,['body'=>'Outro texto']),$photo,$rev);
 eq2($other!==$id,true);
 eq2(pro_stage_column($base,$f,$authors,$other,$rev)['id'],$other);
 try{pro_column_requeue($base,$g,$authors,$id);throw new RuntimeException('unauthorized');}catch(DomainException $e){eq2(true,true);}
 pro_column_requeue($base,$f,$authors,$id);
 $after=pro_store($base,$key,fn($x)=>$x);
 eq2($after['requested_at'],$original['requested_at']);
 eq2($after['payload'],$original['payload']);
 eq2($after['attempts'],1);
 eq2(pro_column_state($base,$draft+['published_url'=>'https://example.invalid/'],[],ts('2026-12-29 15:00:00'))['state'],'scheduled');
 eq2(count(pro_list($base,$f,$authors)),2);
 eq2(pro_list($base,$g,$authors),[]);
 echo "PASS: $n verificações de prazo, revisão, segurança e retenção\n";
}finally{foreach(glob($base.'/professional-v1/*')?:[] as $p)unlink($p);if(is_dir($base.'/professional-v1'))rmdir($base.'/professional-v1');unlink($base.'/column-direct-qa.enabled');rmdir($base);}
