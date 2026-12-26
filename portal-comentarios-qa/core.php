<?php
declare(strict_types=1);
if (!defined('PL_COMMENTS_CONTEXT')) { http_response_code(404); exit; }

final class PLCError extends RuntimeException {}
final class PLComments {
    public const FREE_REACTIONS=['up','love','haha','wow','sad'];
    public const REACTIONS=['up','love','care','haha','wow','sad','angry'];
    public const PATHS = [
        '/noticias/torres-selo-prata-nacional-compromisso-alfabetizacao-mec.html',
        '/noticias/santa-rosa-do-sul-escolas-municipais-formatura-9-anos.html',
    ];
    private string $webRoot;
    public function __construct(private string $dir, string $root) {
        $real=realpath($dir); $web=realpath($root);
        if ($real===false || $web===false || $real===$web || str_starts_with($real, $web.'/')
            || !is_dir($real) || !is_writable($real) || (fileperms($real)&0077)!==0) {
            throw new RuntimeException('Armazenamento indisponível.');
        }
        $this->dir=$real;$this->webRoot=$web;
    }
    private static function check(bool $ok, string $text, int $status=422): void {
        if (!$ok) throw new PLCError($text,$status);
    }
    private static function string(array $a,string $k): string {
        return is_string($a[$k]??null)?$a[$k]:'';
    }
    private static function body(string $s): string {
        self::check(strlen($s)<=1600 && preg_match('//u',$s)===1,'Escreva entre 1 e 400 caracteres.');
        $s=trim(preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u','',$s)??'');
        $len=preg_match_all('/./us',$s);
        self::check($len!==false && $len>=1 && $len<=400,'Escreva entre 1 e 400 caracteres.');
        return $s;
    }
    private static function name(array $u): string {
        $s=self::string($u,'display');
        if (strlen($s)>600 || preg_match('//u',$s)!==1 || str_contains($s,'@')) return 'Leitor do Portal';
        $s=trim(preg_replace('/[\p{C}\p{Z}\s]+/u',' ',$s)??'');
        preg_match('/^.{0,60}/us',$s,$m);
        return ($m[0]??'')!=='' ? $m[0] : 'Leitor do Portal';
    }
    private static function direction(mixed $record): ?string {
        return is_array($record)?($record['direction']??null):(is_string($record)?$record:null);
    }
    private static function reactions(array $votes): array {
        $out=array_fill_keys(self::REACTIONS,[]);
        foreach($votes as $vote){
            $v=self::direction($vote);
            if(!isset($out[$v]))continue;
            $out[$v][]=is_array($vote)?self::name(['display'=>$vote['name']??'']):'Leitor do Portal';
        }
        return $out;
    }
    private static function view(array $c,string $uid,array $vipBadges=[]): array {
        $votes=$c['votes']??[];
        return array_intersect_key($c,array_flip(['id','name','body','status','created','parent']))+[
            'mine'=>$uid!==''&&$c['author']===$uid,
            'isAdmin'=>($c['authorAdmin']??false)===true,
            'isVip'=>isset($vipBadges[hash('sha256',(string)$c['author'])]),
            'isVipTrial'=>($vipBadges[hash('sha256',(string)$c['author'])]??'')==='trial',
            'canSilence'=>$uid!==''&&$c['author']!==$uid&&($c['authorAdmin']??false)!==true,
            'up'=>count(array_filter($votes,static fn($v)=>in_array(self::direction($v),self::REACTIONS,true))),
            'reactions'=>self::reactions($votes),
            'vote'=>$uid!==''?self::direction($votes[$uid]??null):null,
        ];
    }
    private static function publishedRow(array $c,array $db): bool {
        if ($c['status']!=='approved') return false;
        $parent=$c['parent']??'';
        return $parent===''||(($db[$parent]['status']??null)==='approved'&&($db[$parent]['path']??null)===$c['path']);
    }
    private function eligible(string $path): bool {
        $news=preg_match('~^/(?:noticias|brasil-e-mundo)/[a-z0-9-]+\.html$~D',$path)===1;
        $column=preg_match('~^/[a-z0-9-]+/coluna-[a-z0-9-]+\.html$~D',$path)===1;
        $special=$path==='/salvetti-gaivota.html';
        if(!$news&&!$column&&!$special)return false;
        $file=realpath($this->webRoot.$path);
        if($file!==$this->webRoot.$path||!is_file($file)||filesize($file)>2097152)return false;
        $h=file_get_contents($file);
        if($h===false||!str_contains($h,'<link rel="canonical" href="https://portal.livresom.com'.$path.'">')||
           !str_contains($h,'<meta property="og:type" content="article">'))return false;
        return ($news&&str_contains($h,'<article class="artigo">'))||
            ($column&&preg_match('~<main\b[^>]*\bdata-pl-column-audio\b~',$h)===1)||
            ($special&&str_contains($h,'<main class="report">'));
    }
    public function route(string $method,array $q,array $post,?array $user,string $csrf,array $vipBadges=[]): array {
        if($method==='GET'&&self::string($q,'view')==='counts'){
            return $this->transaction(false,static function(array &$db):array{
                $counts=[];
                foreach($db as $c) if(self::publishedRow($c,$db))$counts[$c['path']]=($counts[$c['path']]??0)+1;
                return ['counts'=>$counts];
            });
        }
        $path=self::string($q,'path');
        self::check($this->eligible($path),'Comentários indisponíveis nesta matéria.',404);
        $uid=self::string($user??[],'sub');
        $logged=$uid!=='';
        $admin=$logged && ($user['role']??'')==='admin';
        $vip=$logged&&($user['vip']??false)===true;$allowed=($vip||$admin)?self::REACTIONS:self::FREE_REACTIONS;
        $op=$method==='GET'?'list':self::string($post,'op');
        self::check(in_array($method,['POST','GET'],true),'Método indisponível.',405);
        if ($method==='POST'){
            self::check($logged,'Entre na sua conta para continuar.',401);
            self::check($csrf!=='' && hash_equals($csrf,self::string($post,'csrf')),'Sessão vencida. Reabra os comentários.',403);
            self::check(in_array($op,['add','vote','article_vote','report','approve','reject','hide','dismiss','delete','silence','unsilence'],true),'Ação inválida.');
            if(in_array($op,['approve','reject','hide','dismiss','delete','silence','unsilence'],true)) self::check($admin,'Apenas a moderação pode realizar esta ação.',403);
        }
        return $this->transaction($method==='POST',static function (array &$db) use($path,$uid,$logged,$admin,$csrf,$op,$post,$user,$vip,$allowed,$vipBadges): array {
            $now=time();
            $muted=[];$mutedUntil=0;
            foreach($db as $key=>$row){
                if(($row['kind']??'')!=='silence')continue;
                if(($row['until']??0)<=$now){if($op!=='list')unset($db[$key]);continue;}
                if($row['author']===$uid)$mutedUntil=(int)$row['until'];
                if($admin)$muted[]=['id'=>$row['id'],'name'=>self::name(['display'=>$row['name']]),'until'=>(int)$row['until']];
            }
            if($mutedUntil>$now){
                self::check($op!=='add'&&(!in_array($op,['vote','article_vote'],true)||self::string($post,'vote')===''),'Você está silenciado temporariamente. Ainda pode ler e denunciar.',403);
            }
            if($op==='unsilence'){
                $id=self::string($post,'id');$key='silence:'.$id;
                self::check(($db[$key]['kind']??'')==='silence','Silêncio não encontrado.',404);
                unset($db[$key]);return ['ok'=>true];
            }
            $articleKey='article:'.$path;
            $articleVotes=$db[$articleKey]['votes']??[];
            if($op==='article_vote'){
                $wanted=self::string($post,'vote');
                self::check(($wanted===''||in_array($wanted,$allowed,true)),'Reação exclusiva VIP.',403);
                if(!isset($articleVotes[$uid]))self::check(count($articleVotes)<1000,'Limite do piloto atingido.',429);
                if($wanted==='')unset($articleVotes[$uid]);else $articleVotes[$uid]=['direction'=>$wanted,'name'=>self::name($user??[])];
                $db[$articleKey]=['kind'=>'votes','path'=>$path,'status'=>'votes','author'=>'','created'=>0,'votes'=>$articleVotes];
                return ['ok'=>true];
            }
            if($op==='add'){
                $body=self::body(self::string($post,'body')); $status='pending'; $count=0;
                $parent=self::string($post,'parent');
                if($parent!=='') self::check(($db[$parent]['path']??null)===$path && ($db[$parent]['status']??null)==='approved' && empty($db[$parent]['parent']),'Conversa indisponível.',404);
                foreach($db as $c){
                    if(isset($c['kind'])||$c['author']!==$uid) continue;
                    if($c['created']>$now-3600) ++$count;
                    if($c['status']==='approved') $status='approved';
                    self::check($c['status']!=='pending','Seu primeiro comentário já aguarda moderação.',409);
                    self::check($c['created']<=$now-20 || $c['status']==='rejected','Aguarde alguns segundos antes de comentar novamente.',429);
                }
                self::check($count<6 && count($db)<5000,'Limite de comentários atingido. Tente mais tarde.',429);
                $id=bin2hex(random_bytes(16));
                $db[$id]=['id'=>$id,'path'=>$path,'author'=>$uid,'authorAdmin'=>$admin,'name'=>self::name($user??[]),'body'=>$body,'status'=>$status,'created'=>$now,'reports'=>[],'parent'=>$parent,'votes'=>[]];
                return ['status'=>$status];
            }
            if($op!=='list'){
                $id=self::string($post,'id');
                self::check(isset($db[$id]) && $db[$id]['path']===$path,'Comentário não encontrado.',404);
                $c=&$db[$id];
                self::check(!isset($c['kind']),'Comentário não encontrado.',404);
                if($op==='delete'){
                    // Exclusão definitiva de conteúdo e respostas; somente moderação.
                    if(empty($c['parent']))foreach($db as $childId=>$child)if(($child['parent']??'')===$id&&($child['path']??'')===$path)unset($db[$childId]);
                    unset($db[$id]);return ['ok'=>true];
                }
                if($op==='silence'){
                    self::check($c['author']!==$uid&&($c['authorAdmin']??false)!==true,'Não é possível silenciar um moderador ou a própria conta.',403);
                    $duration=self::string($post,'duration');
                    self::check(in_array($duration,['24h','7d'],true),'Prazo de silêncio inválido.');
                    $until=$now+($duration==='24h'?86400:604800);
                    foreach($db as $key=>$row)if(($row['kind']??'')==='silence'&&$row['author']===$c['author'])unset($db[$key]);
                    self::check(count($db)<5000,'Limite de moderação atingido.',429);
                    $sid=bin2hex(random_bytes(16));
                    $db['silence:'.$sid]=['kind'=>'silence','id'=>$sid,'path'=>'','status'=>'silence','author'=>$c['author'],'name'=>self::name(['display'=>$c['name']]),'created'=>$now,'until'=>$until];
                    return ['ok'=>true];
                }
                if($op==='vote'){
                    self::check(self::publishedRow($c,$db),'Comentário não encontrado.',404);
                    $wanted=self::string($post,'vote');
                    self::check(($wanted===''||in_array($wanted,$allowed,true)),'Reação exclusiva VIP.',403);
                    if(!isset($c['votes'][$uid]))self::check(count($c['votes']??[])<1000,'Limite do piloto atingido.',429);
                    if($wanted==='')unset($c['votes'][$uid]);else $c['votes'][$uid]=['direction'=>$wanted,'name'=>self::name($user??[])];
                }elseif($op==='report'){
                    self::check(self::publishedRow($c,$db) && $c['author']!==$uid,'Denúncia indisponível.',404);
                    self::check(count($c['reports'])<100 || isset($c['reports'][$uid]),'Já está na fila de moderação.',429);
                    $recent=0;
                    foreach($db as $row) if(($row['reports'][$uid]??0)>$now-3600) ++$recent;
                    self::check($recent<10 || isset($c['reports'][$uid]),'Limite de denúncias. Tente mais tarde.',429);
                    $c['reports'][$uid]??=$now;
                }elseif($op==='dismiss'){
                    self::check($c['status']==='approved' && $c['reports']!==[],'O comentário mudou. Atualize a fila.',409);
                    $c['reports']=[];
                }else{
                    $allowed=['approve'=>['pending','approved'],'reject'=>['pending','rejected'],'hide'=>['approved','hidden']];
                    self::check(in_array($c['status'],$allowed[$op],true),'O comentário mudou. Atualize a fila.',409);
                    $c['status']=['approve'=>'approved','reject'=>'rejected','hide'=>'hidden'][$op]; $c['reports']=[];
                }
                return ['ok'=>true];
            }
            $visible=[];$pending=[];$queue=[];$globalQueue=[];
            foreach(array_reverse($db,true) as $c){
                if($admin&&($c['status']==='pending'||($c['status']==='approved'&&($c['reports']??[])!==[])))
                    $globalQueue[$c['path']]=($globalQueue[$c['path']]??0)+1;
                if($c['path']!==$path) continue;
                if(self::publishedRow($c,$db)) $visible[]=self::view($c,$uid,$vipBadges)+['canReport'=>$logged && $c['author']!==$uid && !isset($c['reports'][$uid])];
                if($logged && $c['author']===$uid && $c['status']==='pending') $pending[]=self::view($c,$uid,$vipBadges);
                if($admin && ($c['status']==='pending' || ($c['status']==='approved' && $c['reports']!==[]))) $queue[]=self::view($c,$uid,$vipBadges)+['reports'=>count($c['reports'])];
            }
            return ['logged'=>$logged,'admin'=>$admin,'vip'=>$vip,'allowedReactions'=>$allowed,'csrf'=>$logged?$csrf:null,'total'=>count($visible),'articleUp'=>count(array_filter($articleVotes,static fn($v)=>in_array(self::direction($v),self::REACTIONS,true))),'articleVote'=>$logged?self::direction($articleVotes[$uid]??null):null,'articleReactions'=>self::reactions($articleVotes),
                'me'=>$logged?self::name($user??[]):null,'mutedUntil'=>$mutedUntil,'muted'=>$muted,'globalQueue'=>$globalQueue,'comments'=>array_slice($visible,0,120),'pending'=>$pending,'queue'=>array_slice($queue,0,30)];
        });
    }
    private function transaction(bool $write, callable $action): array {
        $file=$this->dir.'/comments.json';
        $lock=fopen($this->dir.'/comments.lock','c+b');
        if($lock===false) throw new RuntimeException('Falha no armazenamento.');
        try{
            if(!flock($lock,$write?LOCK_EX:LOCK_SH)) throw new RuntimeException('Falha no bloqueio.');
            $db=[];
            if(is_file($file)){
                $raw=file_get_contents($file);
                if($raw===false || strlen($raw)>8000000) throw new RuntimeException('Arquivo indisponível.');
                $db=json_decode($raw,true,64,JSON_THROW_ON_ERROR);
                if(!is_array($db)) throw new RuntimeException('Arquivo inválido.');
            }
            $out=$action($db);
            if($write){
                $raw=json_encode($db,JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE);
                if(strlen($raw)>8000000) throw new PLCError('Limite temporário do armazenamento.',429);
                $tmp=tempnam($this->dir,'plc-');
                if($tmp===false) throw new RuntimeException('Falha no armazenamento.');
                try{
                    if(file_put_contents($tmp,$raw)!==strlen($raw) || !rename($tmp,$file)) throw new RuntimeException('Gravação incompleta.');
                }finally{ if(is_file($tmp)) unlink($tmp); }
            }
            return $out;
        } finally { flock($lock,LOCK_UN); fclose($lock); }
    }
}
