<?php
declare(strict_types=1);
if(!defined('LS_PROFILE_CONTEXT')){http_response_code(404);exit;}
/* Profile preferences are private; authorization continues to come only from Google and ls_role. */
function ls_profile_path(string $base,string $sub):string{
 return $base.'/profiles/'.hash('sha256',$sub).'.json';
}
function ls_profile_read(string $base,string $sub):array{
 $p=ls_profile_path($base,$sub);
 if(!is_file($p))return [];
 $raw=file_get_contents($p);
 if($raw===false)throw new RuntimeException('Perfil indisponível.');
 $v=json_decode($raw,true,512,JSON_THROW_ON_ERROR);
 if(!is_array($v))throw new RuntimeException('Perfil inválido.');
 return $v;
}
function ls_profile_image(string $raw):array{
 if(strlen($raw)>524288||strlen($raw)<16)throw new DomainException('A foto deve ter até 512 KB após o ajuste.');
 $i=@getimagesizefromstring($raw);
 if(!$i||!in_array($i[2],[IMAGETYPE_JPEG,IMAGETYPE_PNG,IMAGETYPE_WEBP],true)||$i[0]<1||$i[1]<1||$i[0]>1024||$i[1]>1024)throw new DomainException('Use uma foto JPG, PNG ou WebP válida, de até 1024 pixels.');
 return ['mime'=>$i['mime'],'data'=>base64_encode($raw)];
}
function ls_profile_update(string $base,string $sub,array $input,?string $photo=null):array{
 $name=trim((string)($input['name']??''));$theme=(string)($input['theme']??'');
 if(!preg_match('/^[^\p{C}]{1,80}$/uD',$name))throw new DomainException('Informe um nome de 1 a 80 caracteres.');
 if(!in_array($theme,['light','dark','diversity'],true))throw new DomainException('Tema inválido.');
 $image=$photo!==null?ls_profile_image($photo):null;
 $dir=$base.'/profiles';
 if(is_link($dir)||(!is_dir($dir)&&!@mkdir($dir,0700)&&!is_dir($dir)))throw new RuntimeException('Perfil indisponível.');
 $p=ls_profile_path($base,$sub);$lock=fopen($p.'.lock','c');if(!$lock)throw new RuntimeException('Perfil indisponível.');
 chmod($p.'.lock',0600);$tmp=null;
 try{
  if(!flock($lock,LOCK_EX))throw new RuntimeException('Perfil indisponível.');
  $v=ls_profile_read($base,$sub);$v['name']=$name;$v['theme']=$theme;
  if(($input['remove_photo']??'')==='1')unset($v['photo']);
  if($image!==null)$v['photo']=$image;
  $j=json_encode($v,JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE);$tmp=tempnam($dir,'ls-');
  if($tmp===false)throw new RuntimeException('Falha ao salvar perfil.');
  chmod($tmp,0600);
  if(file_put_contents($tmp,$j)!==strlen($j)||!rename($tmp,$p))throw new RuntimeException('Falha ao salvar perfil.');
  return $v;
 }finally{if(is_string($tmp)&&is_file($tmp))unlink($tmp);flock($lock,LOCK_UN);fclose($lock);}
}
function ls_profile_upload(array $post,array $files):?string{
 $data=$post['photo_data']??'';
 if(!is_string($data))throw new DomainException('Foto inválida.');
 if($data!==''){
  if(strlen($data)>700000)throw new DomainException('Foto muito grande.');
  $raw=base64_decode($data,true);if($raw===false)throw new DomainException('Foto inválida.');
  return $raw;
 }
 $f=$files['photo']??null;if(!$f||($f['error']??UPLOAD_ERR_NO_FILE)===UPLOAD_ERR_NO_FILE)return null;
 if(($f['error']??-1)!==UPLOAD_ERR_OK||($f['size']??0)>524288||!is_uploaded_file($f['tmp_name']??''))throw new DomainException('Não foi possível enviar a foto. Escolha uma imagem menor.');
 $raw=file_get_contents($f['tmp_name']);if($raw===false)throw new DomainException('Foto inválida.');
 return $raw;
}
