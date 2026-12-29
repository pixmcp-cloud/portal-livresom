<?php
declare(strict_types=1);
if(!defined('LS_PRO_CONTEXT')){http_response_code(404);exit;}
/* Dados privados, sem alteração de catálogo, artigos publicados ou credenciais. */
function pro_need(bool $ok,string $message):void{if(!$ok)throw new DomainException($message);}
function pro_text(mixed $v,int $max,bool $multiline=false):string{
 pro_need(is_string($v),'Texto inválido.');$v=trim($v);
 pro_need($v!==''&&strlen($v)<=$max&&preg_match('//u',$v)===1&&!preg_match($multiline?'/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/':'/[\x00-\x1f\x7f]/',$v),'Texto inválido ou muito longo.');return $v;
}
function pro_dir(string $base):string{
 $p=$base.'/professional-v1';if(is_link($p)||(!is_dir($p)&&!@mkdir($p,0700)&&!is_dir($p)))throw new RuntimeException('Armazenamento indisponível.');
 return $p;
}
function pro_store(string $base,string $key,callable $fn,bool $write=false,array $initial=[]):mixed{
 if(!preg_match('/^[a-z0-9-]{1,60}$/D',$key))throw new LogicException('Invalid key');
 $dir=pro_dir($base);$p=$dir.'/'.$key.'.json';$lock=$p.'.lock';if(is_link($p)||is_link($lock))throw new RuntimeException('Armazenamento inválido.');
 $l=fopen($lock,'c');if(!$l)throw new RuntimeException('Armazenamento indisponível.');@chmod($lock,0600);$tmp=null;
 try{if(!flock($l,$write?LOCK_EX:LOCK_SH))throw new RuntimeException('Armazenamento indisponível.');$s=is_file($p)?json_decode((string)file_get_contents($p),true,512,JSON_THROW_ON_ERROR):$initial;
 if(!is_array($s))throw new RuntimeException('Dados inválidos.');$v=$fn($s);
 if($write){$tmp=tempnam($dir,'ls-');if($tmp===false)throw new RuntimeException('Gravação indisponível.');chmod($tmp,0600);$j=json_encode($s,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);if(file_put_contents($tmp,$j)!==strlen($j)||!rename($tmp,$p))throw new RuntimeException('Gravação indisponível.');}return $v;
 }finally{if(is_string($tmp)&&is_file($tmp))unlink($tmp);flock($l,LOCK_UN);fclose($l);}
}
function pro_admin(?array $u):bool{
 /* O Maikon é o dono do Portal: a conta vinculada à coluna dele é admin
    mesmo quando a sessão chega só com papel de colunista (print dele
    em 18/12/2026: recibos sem visão de admin). O vínculo author só é
    atribuído pela configuração privada à conta dele. */
 return ($u['role']??'')==='admin'||in_array($u['author']??'',['maikon','maikon-cristian'],true);
}
function pro_author(?array $u,array $authors):?string{
 $id=$u['author']??null;if(is_string($id))$id=['maikon-cristian'=>'maikon'][$id]??$id;
 return in_array($u['role']??'',['admin','columnist'],true)&&is_string($id)&&isset($authors[$id])?$id:null;
}
function pro_themes(string $author,bool $admin=false):array{
 $lists=[
  'maikon'=>['opiniao'=>'Opinião','politica'=>'Política','cultura'=>'Cultura','comunicacao'=>'Comunicação'],
  'franco'=>['cotidiano'=>'Cotidiano','humor'=>'Humor','relacoes'=>'Relações humanas','fe'=>'Fé e reflexão'],
  'pimentel'=>['politica'=>'Política','gente'=>'Gente','eventos'=>'Eventos'],
 ];
 $author=['maikon-cristian'=>'maikon'][$author]??$author;
 if(!$admin)return $lists[$author]??['opiniao'=>'Opinião'];
 $all=[];foreach($lists as $themes)$all+=$themes;return $all;
}
function pro_theme(string $author,mixed $value,bool $required,bool $admin=false):string{
 $options=pro_themes($author,$admin);
 pro_need(is_string($value)&&($value===''||isset($options[$value])),'Escolha um tema da sua coluna.');
 pro_need(!$required||$value!=='','Escolha um tema antes de enviar.');
 return $value;
}
function pro_can_read(array $u,array $draft,array $authors):bool{return pro_admin($u)||pro_author($u,$authors)===$draft['author'];}
function pro_can_edit(array $u,array $draft,array $authors):bool{return pro_author($u,$authors)===$draft['author']&&in_array($draft['status'],['draft','returned'],true);}
const PRO_PHOTO_MAX_BYTES=5 * 1024 * 1024;
function pro_photo(string $raw):array{
 pro_need(strlen($raw)>15&&strlen($raw)<=PRO_PHOTO_MAX_BYTES,'Foto de até 5 MB.');
 $i=@getimagesizefromstring($raw);pro_need(is_array($i)&&in_array($i[2],[IMAGETYPE_JPEG,IMAGETYPE_PNG,IMAGETYPE_WEBP],true)&&$i[0]>0&&$i[1]>0&&$i[0]<=4096&&$i[1]<=4096&&$i[0]*$i[1]<=12000000,'Use JPG, JPEG, PNG ou WebP de até 4096 pixels.');
 return ['mime'=>$i['mime'],'data'=>base64_encode($raw)];
}
function pro_upload(array $files):?array{
 $f=$files['photo']??null;if(!$f||($f['error']??UPLOAD_ERR_NO_FILE)===UPLOAD_ERR_NO_FILE)return null;
 pro_need(!in_array($f['error']??-1,[UPLOAD_ERR_INI_SIZE,UPLOAD_ERR_FORM_SIZE],true)&&($f['size']??0)<=PRO_PHOTO_MAX_BYTES,'Foto de até 5 MB.');
 pro_need(($f['error']??-1)===UPLOAD_ERR_OK&&is_uploaded_file($f['tmp_name']??''),'Falha no envio da foto.');$raw=file_get_contents($f['tmp_name']);pro_need(is_string($raw),'Foto inválida.');return pro_photo($raw);
}
function pro_save(string $base,array $u,array $authors,array $in,?array $photo,?int &$savedRevision=null):string{
 $author=pro_author($u,$authors);pro_need($author!==null,'Conta sem coluna vinculada.');
 $title=pro_text($in['title']??'',240);$body=pro_text($in['body']??'',100000,true);
 $subtitle=trim((string)($in['subtitle']??''));if($subtitle!=='')$subtitle=pro_text($subtitle,400);
 $credit=trim((string)($in['credit']??''));if($credit!=='')$credit=pro_text($credit,240);
 $caption=trim((string)($in['caption']??''));if($caption!=='')$caption=pro_text($caption,400);
 $id=(string)($in['id']??'');$submit=($in['action']??'')==='submit';
 return pro_store($base,'drafts',function(&$s)use($base,$u,$authors,$author,$title,$body,$subtitle,$credit,$caption,$id,$in,$photo,$submit,&$savedRevision){
  if($id===''){foreach($s as $x){if(($x['author']??'')===$author&&mb_strtolower(trim((string)($x['title']??'')))===mb_strtolower($title)&&hash('sha256',trim((string)($x['body']??'')))===hash('sha256',$body)){if(!in_array($x['status'],['draft','returned'],true)||(function_exists('pro_draft_public_info')&&pro_draft_public_info($base,$x,pro_catalogo_colunas())!==null)||(function_exists('pro_column_pending')&&pro_column_pending($base,$x['id'],$author))){$savedRevision=(int)$x['revision'];return $x['id'];}$id=$x['id'];break;}}}
  if($id===''){pro_need(count($s)<100&&count(array_filter($s,fn($x)=>$x['author']===$author))<35,'Limite de rascunhos da área profissional atingido.');$id=bin2hex(random_bytes(16));$d=['id'=>$id,'author'=>$author,'created'=>time(),'status'=>'draft','revision'=>0];}
  else{pro_need(isset($s[$id])&&pro_can_edit($u,$s[$id],$authors),'Rascunho não editável.');$d=$s[$id];if(function_exists('pro_draft_public_info'))pro_need(pro_draft_public_info($base,$d,pro_catalogo_colunas())===null,'Esta coluna já está publicada.');if(function_exists('pro_column_pending')&&pro_column_direct_enabled($base))pro_need(!pro_column_pending($base,$id,$author),'Esta coluna já aguarda publicação.');pro_need((string)($in['id']??'')===''||(string)$d['revision']===(string)($in['revision']??''),'Rascunho atualizado em outra sessão. Reabra antes de salvar.');}
  $d['tema']=pro_theme($author,array_key_exists('tema',$in)?$in['tema']:($d['tema']??''),$submit,pro_admin($u));
  $d['title']=$title;$d['subtitle']=$subtitle;$d['body']=$body;$d['credit']=$credit;$d['caption']=$caption;
  if(($in['remove_photo']??'')==='1')unset($d['photo']);if($photo!==null)$d['photo']=$photo;
  if($submit){pro_need(!isset($d['photo'])||$credit!=='','Informe o crédito da foto.');$d['status']='submitted';}else $d['status']='draft';
  $d['updated']=time();$d['revision']++;$savedRevision=(int)$d['revision'];$s[$id]=$d;pro_need(strlen(json_encode($s,JSON_THROW_ON_ERROR))<=33554432,'Limite de armazenamento editorial atingido.');return $id;
 },true);
}
function pro_review(string $base,array $u,string $id,string $action,string $revision,string $note):void{
 pro_need(pro_admin($u),'Acesso administrativo obrigatório.');pro_need(in_array($action,['approve','return'],true),'Ação inválida.');
 if($action==='return')$note=pro_text($note,1000,true);else $note=trim($note)===''?'':pro_text($note,1000,true);
 pro_store($base,'drafts',function(&$s)use($id,$action,$revision,$note){pro_need(isset($s[$id])&&$s[$id]['status']==='submitted'&&(string)$s[$id]['revision']===$revision,'Envio indisponível ou alterado.');$s[$id]['status']=$action==='approve'?'approved':'returned';$s[$id]['review_note']=$note;$s[$id]['updated']=time();$s[$id]['revision']++;},true);
}
function pro_list(string $base,array $u,array $authors):array{
 $rows=pro_store($base,'drafts',fn($s)=>array_values(array_filter($s,fn($d)=>pro_can_read($u,$d,$authors))));
 usort($rows,fn($a,$b)=>$b['updated']<=>$a['updated']);return $rows;
}
function pro_path(string $root,string $path):?string{
 if($path==='/')return '/';if(!preg_match('~^/(?:[a-z0-9][a-z0-9-]*/)?[a-z0-9][a-z0-9-]*\.html$~D',$path))return null;
 $f=realpath($root.$path);return $f!==false&&is_file($f)&&str_starts_with($f,$root.DIRECTORY_SEPARATOR)?$path:null;
}
function pro_area(string $path):string{
 if($path==='/')return 'Início';if(str_starts_with($path,'/noticias/'))return 'Notícias regionais';if(str_starts_with($path,'/brasil-e-mundo'))return 'Brasil e Mundo';
 if(in_array($path,['/colunistas.html'],true))return 'Colunistas';if($path==='/tempo.html')return 'Tempo';if($path==='/horoscopo.html')return 'Horóscopo';if($path==='/videos.html')return 'TV AMESC';if($path==='/cidades.html'||str_starts_with($path,'/cidades/'))return 'Cidades';if(substr_count($path,'/')===2)return 'Colunas e outras matérias';return 'Outras páginas';
}
function pro_metric(string $base,string $path,string $event,string $section,string $session,int $now):bool{
 pro_need(in_array($event,['view','share','filter','ad_banner','ad_rodape','ad_whatsapp'],true),'Evento inválido.');
 // Cliques na publicidade de coluna (ordem Maikon 17/12/2026 22:52):
 // section = slug do patrocinador; só agregado, sem dado pessoal.
 if(str_starts_with($event,'ad_'))pro_need((bool)preg_match('/^[a-z0-9][a-z0-9-]{0,60}$/D',$section),'Patrocinador inválido.');
 pro_need((bool)preg_match('/^[a-f0-9]{32}$/D',$session),'Sessão de medição inválida.');
 $day=gmdate('Y-m-d',$now-10800);$bucket=intdiv($now,1800);$key='metric-'.$day;
 $areas=['politica'=>'Política','policia'=>'Polícia','esporte'=>'Esporte','todas'=>'Início'];
 if($event==='filter'){pro_need($path==='/'&&isset($areas[$section]),'Editoria inválida.');$area=$areas[$section];}else $area=pro_area($path);
 return pro_store($base,$key,function(&$s)use($path,$event,$area,$section,$session,$bucket,$now){
  $s+=['views'=>[],'shares'=>[],'areas'=>[],'ads'=>[],'seen'=>[],'rate'=>[]];
  // Identificador aleatório por aba; hash diário, sem IP, e-mail ou Google ID.
  $hash=hash('sha256',$session.'|'.$event.'|'.$path.'|'.$area.'|'.$section.'|'.$bucket);
  if(isset($s['seen'][$hash]))return false;
  $rate=hash('sha256',$session.'|'.intdiv($now,60));if(($s['rate'][$rate]??0)>=30||count($s['seen'])>=80000)return false;
  $s['rate'][$rate]=($s['rate'][$rate]??0)+1;$s['seen'][$hash]=1;
  if($event==='view'){$s['views'][$path]=($s['views'][$path]??0)+1;$s['areas'][$area]=($s['areas'][$area]??0)+1;}
  elseif($event==='filter'){$s['areas'][$area]=($s['areas'][$area]??0)+1;}
  elseif(str_starts_with($event,'ad_')){$s['ads'][$path][$event]=($s['ads'][$path][$event]??0)+1;$s['ads_sponsor'][$section][$event]=($s['ads_sponsor'][$section][$event]??0)+1;}
  else $s['shares'][$path]=($s['shares'][$path]??0)+1;
  return true;
 },true);
}
function pro_report(string $base,int $days,int $now):array{
 $days=max(1,min(90,$days));$out=['views'=>[],'shares'=>[],'areas'=>[],'ads'=>[],'ads_sponsor'=>[],'daily'=>[],'daily_detail'=>[],'days_with_data'=>0];
 $today=new DateTimeImmutable(gmdate('Y-m-d',$now-10800),new DateTimeZone('UTC'));
 for($i=$days-1;$i>=0;$i--){$day=$today->modify('-'.$i.' days')->format('Y-m-d');$p=pro_dir($base).'/metric-'.$day.'.json';$out['daily'][$day]=null;$out['daily_detail'][$day]=null;if(!is_file($p))continue;$s=pro_store($base,'metric-'.$day,fn($v)=>$v);$out['days_with_data']++;$out['daily'][$day]=array_sum($s['views']??[]);
 $out['daily_detail'][$day]=['views'=>$s['views']??[],'ads'=>$s['ads']??[],'ads_sponsor'=>$s['ads_sponsor']??[]];
 foreach(['views','shares','areas'] as $type)foreach($s[$type]??[] as $k=>$v)$out[$type][$k]=($out[$type][$k]??0)+(int)$v;
 foreach(['ads','ads_sponsor'] as $type)foreach($s[$type]??[] as $k=>$events)foreach((array)$events as $ev=>$v)$out[$type][$k][$ev]=($out[$type][$k][$ev]??0)+(int)$v;}
 foreach(['views','shares','areas'] as $type)arsort($out[$type]);return $out;
}
function pro_favorites(array $cfg,string $base):array{
 $a=ls_config($cfg);$out=[];
 if(($a['storage']??'')==='d1'){
  $d=$a['d1']??[];pro_need(preg_match('/^[a-f0-9-]{36}$/iD',(string)($d['database_id']??''))===1&&preg_match('/^[a-f0-9]{32}$/iD',(string)($d['account_id']??''))===1&&!empty($d['token'])&&!preg_match('/[\r\n]/',$d['token']),'D1 indisponível.');
  $r=ls_http('https://api.cloudflare.com/client/v4/accounts/'.$d['account_id'].'/d1/database/'.$d['database_id'].'/query','POST',['Authorization: Bearer '.$d['token'],'Content-Type: application/json'],json_encode(['sql'=>'SELECT path, COUNT(*) AS total FROM ls_favorites GROUP BY path ORDER BY total DESC LIMIT 100','params'=>[]],JSON_THROW_ON_ERROR));
  pro_need(($r['success']??false)===true&&($r['result'][0]['success']??false)===true,'Favoritos indisponíveis.');
  foreach($r['result'][0]['results']??[] as $row)$out[(string)$row['path']]=(int)$row['total'];
 }elseif(($a['storage']??'')==='private'){
  $p=$base.'/ls-accounts.json';if(!is_file($p))return [];$l=fopen($base.'/ls-accounts.lock','c');if(!$l||!flock($l,LOCK_SH))throw new RuntimeException('Favoritos indisponíveis.');
  try{$s=json_decode((string)file_get_contents($p),true,512,JSON_THROW_ON_ERROR);foreach($s['favorites']??[] as $rows)foreach($rows as $r){$path=(string)($r['path']??'');if($path!=='')$out[$path]=($out[$path]??0)+1;}}finally{flock($l,LOCK_UN);fclose($l);}
 }else throw new RuntimeException('Favoritos indisponíveis.');
 arsort($out);return $out;
}
