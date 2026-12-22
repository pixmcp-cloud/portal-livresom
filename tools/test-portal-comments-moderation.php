<?php
declare(strict_types=1);
if(PHP_SAPI!=='cli'){http_response_code(404);exit;}
define('PL_COMMENTS_CONTEXT',true);require dirname(__DIR__).'/portal-comentarios-qa/core.php';
$dir=sys_get_temp_dir().'/pl-mod-'.bin2hex(random_bytes(6));mkdir($dir,0700);
register_shutdown_function(static function()use($dir){foreach(['comments.json','comments.lock'] as $file)if(is_file($dir.'/'.$file))unlink($dir.'/'.$file);rmdir($dir);});
$c=new PLComments($dir,dirname(__DIR__));$a=['sub'=>'adm-test','role'=>'admin','display'=>'ADM teste'];$u=['sub'=>'user-test','role'=>'reader','display'=>'Leitor teste'];$v=['sub'=>'other-test','role'=>'reader','display'=>'Outro'];
$q=['path'=>PLComments::PATHS[0]];$q2=['path'=>PLComments::PATHS[1]];$n=0;
function ok($x,$s){global $n;if(!$x)throw new Exception($s);$n++;echo "PASS $s\n";}
function deny($f,$code,$s){try{$f();throw new Exception('accepted: '.$s);}catch(PLCError $e){ok($e->getCode()===$code,$s);}}
function post($c,$q,$user,$op,$params=[]){return $c->route('POST',$q,['op'=>$op,'csrf'=>'test']+$params,$user,'test');}
function get($c,$q,$u){return $c->route('GET',$q,[],$u,$u?'test':'');}
ok(post($c,$q,$u,'add',['body'=>'Leitor em teste','isAdmin'=>'true'])['status']==='pending','reader first pending');
$id=get($c,$q,$a)['queue'][0]['id'];
ok(!get($c,$q,$a)['queue'][0]['isAdmin'],'admin badge cannot be forged');
deny(fn()=>post($c,$q,$u,'silence',['id'=>$id,'duration'=>'24h']),403,'reader cannot silence');
deny(fn()=>post($c,$q,$u,'delete',['id'=>$id]),403,'reader cannot delete');
deny(fn()=>$c->route('POST',$q,['op'=>'silence','id'=>$id,'duration'=>'24h','csrf'=>'bad'],$a,'test'),403,'CSRF enforced');
post($c,$q,$a,'approve',['id'=>$id]);ok(get($c,$q,null)['total']===1,'approval visible');
post($c,$q,$a,'silence',['id'=>$id,'duration'=>'24h']);$state=get($c,$q,$a);$mid=$state['muted'][0]['id'];
ok(count($state['muted'])===1&&$state['muted'][0]['name']==='Leitor teste','mute list admin');
ok(get($c,$q2,$u)['mutedUntil']>time(),'silenced across pilot articles');
ok(get($c,$q,$v)['muted']===[]&&get($c,$q,$v)['mutedUntil']===0,'mute list private');
deny(fn()=>post($c,$q2,$u,'add',['body'=>'bloqueado']),403,'silenced cannot comment');
deny(fn()=>post($c,$q2,$u,'article_vote',['vote'=>'wow']),403,'silenced cannot react');
ok(post($c,$q2,$u,'article_vote',['vote'=>''])['ok']===true,'silenced can remove reaction');
ok(get($c,$q,null)['total']===1,'silence does not remove content');
deny(fn()=>post($c,$q,$u,'unsilence',['id'=>$mid]),403,'reader cannot revoke');
post($c,$q2,$a,'unsilence',['id'=>$mid]);ok(get($c,$q2,$u)['mutedUntil']===0,'admin revocation across paths');
post($c,$q2,$u,'article_vote',['vote'=>'wow']);ok(get($c,$q2,null)['articleReactions']['wow']===['Leitor teste'],'reaction restored');
post($c,$q,$a,'add',['body'=>'Admin responde','parent'=>$id]);$queue=get($c,$q,$a)['queue'];$aid=$queue[0]['id'];
ok($queue[0]['isAdmin']&&$queue[0]['name']==='ADM teste','badge assigned by server');
deny(fn()=>post($c,$q,$a,'silence',['id'=>$aid,'duration'=>'7d']),403,'admin cannot mute self');
post($c,$q,$a,'approve',['id'=>$aid]);ok(get($c,$q,null)['total']===2,'reply published');
post($c,$q,$a,'silence',['id'=>$id,'duration'=>'7d']);$m=get($c,$q,$a)['muted'][0];ok($m['until']>=time()+604790,'7-day duration');
$raw=json_decode(file_get_contents($dir.'/comments.json'),true);$raw['silence:'.$m['id']]['until']=time()-1;file_put_contents($dir.'/comments.json',json_encode($raw));
ok(get($c,$q,$u)['mutedUntil']===0,'expired silence automatically inactive');
deny(fn()=>post($c,$q2,$a,'delete',['id'=>$id]),404,'delete cannot cross articles');
post($c,$q,$a,'delete',['id'=>$id]);ok(get($c,$q,null)['total']===0,'delete removes root and replies');
ok(get($c,$q2,null)['articleUp']===1,'other article unaffected');
$r=json_encode(get($c,$q2,null));ok(!str_contains($r,'user-test')&&!str_contains($r,'adm-test'),'no provider identifiers');
$reported=['path'=>'/noticias/sombrio-balneario-gaivota-justica-recesso-prazos-suspensos-20-janeiro-plantao.html'];
ok(get($c,$reported,null)['logged']===false,'newly enabled news is public read-only');
$column=['path'=>'/maikon/coluna-02-conta-de-luz-pedagio-de-horario-tarifa-hora-certa.html'];
ok(get($c,$column,null)['total']===0,'canonical column is eligible');
deny(fn()=>get($c,['path'=>'/noticias/no-such-article.html'],null),404,'nonexistent article rejected');
deny(fn()=>get($c,['path'=>'/index.html'],null),404,'homepage excluded');
deny(fn()=>get($c,['path'=>'/noticias/../conta.php'],null),404,'path traversal rejected');
deny(fn()=>get($c,['path'=>'/noticias/salvetti-gaivota.html'],null),404,'noncanonical duplicate rejected');
ok(get($c,['path'=>'/salvetti-gaivota.html'],null)['total']===0,'canonical report eligible');
post($c,$reported,$v,'add',['body'=>'Pendente de outra matéria']);
ok(isset(get($c,$q,$a)['globalQueue'][$reported['path']]),'admin has global pending queue');
ok(get($c,$q,null)['globalQueue']===[],'visitor has no global pending queue');
echo "$n assertions passed\n";
