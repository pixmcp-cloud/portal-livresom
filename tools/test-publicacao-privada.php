<?php
declare(strict_types=1);
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
define('LS_PRO_CONTEXT', true);
require dirname(__DIR__).'/portal-profissional-lib.php';
require dirname(__DIR__).'/portal-publicacao-privada.php';

$base=sys_get_temp_dir().'/ls-publicacao-qa-'.bin2hex(random_bytes(12));
if (!mkdir($base, 0700)) exit(2);
$checks=0;
function eq(mixed $a, mixed $b): void {
    global $checks;
    if ($a !== $b) throw new RuntimeException('QA assertion '.($checks+1).' failed');
    $checks++;
}
function denied(callable $fn): void {
    try { $fn(); } catch (DomainException $e) { eq(true,true); return; }
    throw new RuntimeException('QA expected denial');
}
try {
    $authors=['franco'=>['name'=>'Franco (fixture)'],'maikon'=>['name'=>'Maikon (fixture)']];
    $f=['role'=>'columnist','author'=>'franco','sub'=>'1001'];
    $a=['role'=>'admin','author'=>'maikon','sub'=>'9001'];
    $input=['action'=>'save','title'=>'Teste <privado>','subtitle'=>'Somente QA',
        'body'=>"Teste\n\nsem publicação", 'credit'=>'Crédito QA','caption'=>'Legenda QA','tema'=>'humor'];
    $bytes=base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a2ioAAAAASUVORK5CYII=',true);
    $photo=pro_photo($bytes);
    $id=pro_save($base,$f,$authors,$input,$photo);
    denied(fn()=>pro_stage_column($base,['role'=>'reader','author'=>'franco','sub'=>'1002'],$authors,$id,1));
    denied(fn()=>pro_stage_column($base,$a,$authors,$id,1));
    denied(fn()=>pro_stage_column($base,$f,$authors,$id,2));
    denied(fn()=>pro_stage_column($base,$f,$authors,'../drafts',1));
    $key='publication-'.$id;
    eq(file_exists(pro_dir($base).'/'.$key.'.json'),false);
    $st=pro_stage_column($base,$f,$authors,$id,1);
    eq($st,['id'=>$id,'revision'=>1,'status'=>'pending']);
    $job=pro_store($base,$key,fn($s)=>$s);
    eq($job['payload']['autor'],'franco');
    eq($job['audit'],['actor'=>'1001','operation'=>'request_publish']);
    eq($job['image_sha256'],hash('sha256',$bytes));
    eq($job['payload']['foto'],'images/franco-coluna-'.$id.'.png');
    eq($job['payload']['titulo'],'Teste <privado>');
    eq(fileperms(pro_dir($base).'/'.$key.'.json') & 0777,0600);
    eq(fileperms(pro_dir($base)) & 0777,0700);
    eq(pro_stage_column($base,$f,$authors,$id,1),$st);
    eq(pro_store($base,$key,fn($s)=>$s),$job);
    $updated=pro_save($base,$f,$authors,array_replace($input,['id'=>$id,'revision'=>'1','title'=>'Revisado']),null);
    eq($updated,$id);
    denied(fn()=>pro_stage_column($base,$f,$authors,$id,2));
    eq(pro_store($base,$key,fn($s)=>$s)['payload']['titulo'],'Teste <privado>');
    $noPhoto=pro_save($base,$f,$authors,$input,null);
    denied(fn()=>pro_stage_column($base,$f,$authors,$noPhoto,1));
    $noCaption=pro_save($base,$f,$authors,array_replace($input,['caption'=>'']),$photo);
    denied(fn()=>pro_stage_column($base,$f,$authors,$noCaption,1));
    $noCredit=pro_save($base,$f,$authors,array_replace($input,['credit'=>'']),$photo);
    denied(fn()=>pro_stage_column($base,$f,$authors,$noCredit,1));
    $adm=pro_save($base,$a,$authors,$input,$photo);
    eq(pro_stage_column($base,$a,$authors,$adm,1)['status'],'pending');
    eq(pro_store($base,'publication-'.$adm,fn($s)=>$s)['payload']['tema'],'humor');
    echo "OK: $checks verificações privadas, sem publicar.\n";
} finally {
    $dir=$base.'/professional-v1';
    foreach (glob($dir.'/*') ?: [] as $p) unlink($p);
    if(is_dir($dir)) rmdir($dir);
    rmdir($base);
}
