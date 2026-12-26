<?php
declare(strict_types=1);
if(!defined('PLZ_ADMIN_CONTEXT')){http_response_code(404);exit;}
const PLZ_ADM_COUNT_SQL = "SELECT COUNT(*) AS total FROM ls_accounts WHERE lower(email) LIKE ? OR lower(name) LIKE ?";
const PLZ_ADM_LIST_SQL = "SELECT google_sub,email,name,created_at FROM ls_accounts WHERE lower(email) LIKE ? OR lower(name) LIKE ? ORDER BY created_at DESC LIMIT ? OFFSET ?";
const PLZ_ADM_EMAIL_SQL = "SELECT google_sub,email,name,created_at FROM ls_accounts WHERE lower(email)=? LIMIT 2";
function plzAdmEsc(mixed $v):string {return htmlspecialchars((string)$v,ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8');}
function plzAdmLoginGate(?array $user,string $next):void {
    if(plzVipAdmin($user)&&plzVipSubject($user['sub']??null)!==null)return;
    http_response_code(403);
    echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Acesso administrativo · Portal LivreSom</title><style>body{margin:0;background:#eff4f8;color:#15304b;font:16px system-ui,sans-serif}header{padding:22px;background:#102e4e;color:#fff;font-weight:800}main{max-width:460px;margin:32px auto;background:#fff;padding:24px;border:1px solid #d4e0eb;border-radius:18px;box-sizing:border-box;width:calc(100% - 30px)}h1{font-size:24px;margin-top:0}.btn{display:block;text-align:center;text-decoration:none;background:#b10b19;color:#fff;padding:14px;border-radius:12px;font-weight:750;margin:16px 0 8px;border:0;font-size:16px;width:100%;box-sizing:border-box}.back{display:block;text-align:center;color:#173f62;padding:12px}</style><header>Portal LivreSom · Control Center</header><main><h1>Acesso administrativo</h1>';
    if(!is_array($user)||plzVipSubject($user['sub']??null)===null)echo '<p>Entre com sua conta Google de administrador.</p><a class="btn" href="/conta.php?action=login&amp;next='.rawurlencode($next).'">Entrar com Google</a>';
    else echo '<p>Esta conta não tem permissão administrativa.</p><form method="post" action="/conta.php?action=logout"><input type="hidden" name="csrf" value="'.plzAdmEsc($_SESSION['csrf']??'').'"><button class="btn">Sair e trocar de conta</button></form>';
    echo '<a class="back" href="/conta.php">Voltar ao meu perfil</a></main></html>';exit;
}
function plzAdmRows(mixed $r):array {
    if(!is_array($r))throw new RuntimeException('Resposta da base indisponível.');
    if(array_key_exists('success',$r)&&$r['success']!==true)throw new RuntimeException('Resposta da base indisponível.');
    if(isset($r['result'][0]['results']))return $r['result'][0]['results'];
    if(isset($r['results'])&&is_array($r['results']))return $r['results'];
    if(isset($r[0]['results'])&&is_array($r[0]['results']))return $r[0]['results'];
    if(array_is_list($r))return $r;
    throw new RuntimeException('Formato da base indisponível.');
}
function plzAdmReadQuery(mixed $cfg,object $accounts,string $sql,array $params):array {
    $allowed=[PLZ_ADM_COUNT_SQL=>2,PLZ_ADM_LIST_SQL=>4,PLZ_ADM_EMAIL_SQL=>1];
    if(!isset($allowed[$sql])||count($params)!==$allowed[$sql])throw new DomainException('Consulta não autorizada.');
    $a=ls_config($cfg);$d=$a['d1']??[];
    // Mesmo acesso D1 da área de estatísticas, quando configurado.
    if(is_array($d)&&!empty($d['token'])&&preg_match('/^[a-f0-9-]{36}$/iD',(string)($d['database_id']??''))&&preg_match('/^[a-f0-9]{32}$/iD',(string)($d['account_id']??''))&&!preg_match('/[\r\n]/',$d['token'])){
        try{$r=ls_http('https://api.cloudflare.com/client/v4/accounts/'.$d['account_id'].'/d1/database/'.$d['database_id'].'/query','POST',['Authorization: Bearer '.$d['token'],'Content-Type: application/json'],json_encode(['sql'=>$sql,'params'=>$params],JSON_THROW_ON_ERROR));return plzAdmRows($r);}catch(Throwable $e){}
    }
    // Reutiliza a função interna de consulta de LSAccounts, sem ler chave privada,
    // credenciais ou configuração de outra área. O bridge só aceita SQL da lista fixa.
    $ref=new ReflectionClass($accounts);
    $allowedMethods=['d1','query','d1Query','bridgeQuery','bridge','d1_query','bridge_query','runQuery','executeQuery','execute'];
    foreach($allowedMethods as $m){
        if(!$ref->hasMethod($m))continue;$rm=$ref->getMethod($m);if($rm->isStatic())continue;
        $ps=$rm->getParameters();if(count($ps)<2||$rm->getNumberOfRequiredParameters()>2)continue;
        if(!in_array(strtolower($ps[0]->getName()),['sql','query','statement','stmt','q'],true)||!in_array(strtolower($ps[1]->getName()),['params','parameters','args','arguments','bindings','bind','values','p'],true))continue;
        try{return plzAdmRows($rm->invoke($accounts,$sql,$params));}catch(Throwable $e){}
    }
    // Alternativa: usa somente o endpoint e a chave RSA já configurados no armazenamento privado.
    // Sem aceitar URLs arbitrárias nem expor chaves; nenhum segredo é incluído no repositório.
    $bridge=is_array($a['bridge']??null)?$a['bridge']:[];$sources=[$bridge,is_array($d)?$d:[],$a];$url=null;$key=null;
    foreach($sources as $cfgrow){
        foreach(['url','endpoint','bridge_url','worker_url','d1_bridge_url','d1_worker_url'] as $k){
            $u=$cfgrow[$k]??null;if(!is_string($u))continue;$parts=parse_url($u);
            if(($parts['scheme']??'')==='https'&&preg_match('/^livresom-d1-bridge(?:\.[a-z0-9-]+)+\.workers\.dev$/iD',$parts['host']??'')&&in_array($parts['path']??'', ['/query',''],true)&&!isset($parts['user'],$parts['query'],$parts['fragment']))$url=rtrim($u,'/').(str_ends_with($u,'/query')?'':'/query');
        }
        foreach(['private_key','private_key_pem','private_key_path','private_key_file','key_path','key_file','bridge_private_key','bridge_key_file','bridge_private_key_file','d1_bridge_private_key','d1_bridge_key_file'] as $k){
            $v=$cfgrow[$k]??null;if(!is_string($v)||$v==='')continue;
            if(str_contains($v,'-----BEGIN PRIVATE KEY-----')||str_contains($v,'-----BEGIN RSA PRIVATE KEY-----')){$key=openssl_pkey_get_private($v);continue;}
            // Configured paths only and only confined to the existing private login folder.
            $base=realpath('/home/u919125494/domains/livresom.com/livresom-login-qa-20261216');
            $fp=realpath(str_starts_with($v,'/')?$v:($base.'/'.$v));
            if($base!==false&&$fp!==false&&str_starts_with($fp,$base.'/')&&is_file($fp)&&is_readable($fp)&&filesize($fp)<=16384)$key=openssl_pkey_get_private((string)file_get_contents($fp));
        }
    }
    if($url&&$key){
        $body=json_encode(['sql'=>$sql,'params'=>$params],JSON_THROW_ON_ERROR);$ts=(string)time();
        if(!openssl_sign($ts.'.'.$body,$sig,$key,OPENSSL_ALGO_SHA256))throw new RuntimeException('Autenticação da base indisponível.');
        $r=ls_http($url,'POST',['Content-Type: application/json','X-LS-Time: '.$ts,'X-LS-Signature: '.base64_encode($sig)],$body);return plzAdmRows($r);
    }
    throw new RuntimeException('Consulta à base de contas indisponível.');
}
function plzAdmAccounts(mixed $cfg,object $accounts,string $q,int $page=1):array {
    $page=max(1,min(2000,$page));$term='%'.mb_strtolower(mb_substr(trim($q),0,80),'UTF-8').'%';
    $total=plzAdmReadQuery($cfg,$accounts,PLZ_ADM_COUNT_SQL,[$term,$term]);
    $rows=plzAdmReadQuery($cfg,$accounts,PLZ_ADM_LIST_SQL,[$term,$term,50,($page-1)*50]);
    return ['total'=>(int)($total[0]['total']??0),'rows'=>$rows,'page'=>$page];
}
function plzAdmSelectAccount(mixed $cfg,object $accounts,string $email):array {
    $email=plzVipEmail($email);if(!$email)throw new DomainException('Informe uma conta válida.');
    $rows=plzAdmReadQuery($cfg,$accounts,PLZ_ADM_EMAIL_SQL,[$email]);
    if(count($rows)!==1||plzVipSubject($rows[0]['google_sub']??null)===null)throw new DomainException('Conta não localizada de forma única.');
    return $rows[0];
}
