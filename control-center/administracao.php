<?php
declare(strict_types=1);
try{
 $base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';headers_private();ls_session($cfg);$user=ls_current($cfg);
 define('PLZ_VIP_CONTEXT',true);require dirname(__DIR__).'/portalzinho-vip-lib.php';
 define('PLZ_ADMIN_CONTEXT',true);require dirname(__DIR__).'/portal-admin-accounts-lib.php';
}catch(Throwable $e){http_response_code(503);exit('Administração temporariamente indisponível.');}
header('Cache-Control: private, no-store');header('Content-Type: text/html; charset=utf-8');plzAdmLoginGate($user,'/control-center/administracao.php');
$csrf=(string)($_SESSION['csrf']??'');if(session_status()===PHP_SESSION_ACTIVE)session_write_close();
$e='';$msg='';$rows=[];$total=null;$page=max(1,min(2000,(int)($_GET['page']??1)));$q=is_string($_GET['q']??null)?mb_substr(trim($_GET['q']),0,80):'';
try{
 $accounts=new LSAccounts(ls_config($cfg),$base);
 if(($_SERVER['REQUEST_METHOD']??'GET')==='POST'){
    if($csrf===''||!is_string($_POST['csrf']??null)||!hash_equals($csrf,$_POST['csrf'])){http_response_code(403);throw new DomainException('Sessão vencida. Abra o painel novamente.');}
    $op=$_POST['op']??null;$email=$_POST['email']??null;$period=$_POST['period']??null;
    if(!is_string($email)||!in_array($op,['grant','revoke'],true))throw new DomainException('Ação inválida.');
    $target=plzAdmSelectAccount($cfg,$accounts,$email);
    $changed=plzVipSet($base,$user,$target['email'],$op==='grant',is_string($period)?$period:null,$target['google_sub']);
    $msg=$changed?($op==='grant'?'Período VIP atualizado a partir de agora.':'VIP retirado.'):'A conta já estava nesse estado.';
 }
 $d=plzAdmAccounts($cfg,$accounts,$q,$page);$rows=$d['rows'];$total=$d['total'];
}catch(DomainException $x){$e=$x->getMessage();}
catch(Throwable $x){$e='Não foi possível consultar as contas nesta sessão. O painel e o gerenciamento VIP por e-mail continuam disponíveis.';}
try{$members=plzVipList($base,$user);}catch(Throwable $x){$members=[];}
$memberMap=[];foreach($members as $r){$mail=plzVipEmail($r['email']??null);if($mail!==null)$memberMap[$mail]=$r;}
function admBadge(mixed $r):string{if(plzVipActive($r))return ($r['period']??'')==='24h'?'<span class="badge vip">VIP TESTE</span>':'<span class="badge vip">VIP</span>';return '<span class="badge free">🆓 FREE</span>';}
$modules=[
 ['Control Center editorial','Colunistas, catálogo e gestão editorial','/control-center/colunistas.php'],
 ['Editor e fila editorial','Rascunhos, revisão e publicação','/control-center/editorial.php'],
 ['Estatísticas','Acessos, áreas, leituras e matérias','/control-center/estatisticas.php'],
 ['Desempenho de colunistas','Indicadores por autor','/control-center/desempenho-colunistas.php'],
 ['Vendas','Controle comercial','/control-center/vendas.php'],
 ['Recibos de patrocínio','Gestão financeira e recibos','/control-center/recibos.php'],
 ['Auditoria do Portalzinho','Perguntas, respostas e contas (30 dias)','/control-center/portalzinho-auditoria.php'],
 ['Gerenciar VIP','Concessões e histórico de benefícios','/control-center/vip.php'],
 ['Meu perfil','Conta, preferências e ferramentas','/conta.php'],
 ['Ver Portal','Conferir a edição publicada','/'],
 ['Página de publicidade','Formatos comerciais públicos','/anuncie.html']
];
?>
<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Administração geral · Portal LivreSom</title>
<style>body{margin:0;background:#f0f4f8;color:#18334d;font:15px system-ui,sans-serif}header{background:#112e4c;color:white;padding:24px 20px}header a{color:#d9eafe}main{max-width:1050px;margin:auto;padding:18px}section{background:white;border:1px solid #d6e2ed;border-radius:15px;padding:18px;margin-bottom:14px}h1,h2{margin:0 0 10px}p{line-height:1.45}.muted{color:#536e86;font-size:14px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:10px}.mod{display:block;text-decoration:none;color:#18334d;border:1px solid #c8d8e7;padding:12px;border-radius:11px;background:#f8fafc}.mod b{display:block;font-size:16px}.kpi{font-weight:800;font-size:26px;display:block}.badge{display:inline-block;border-radius:6px;padding:3px 7px;font-size:11px;font-weight:900;vertical-align:middle}.vip{background:#ffe3a5;color:#63420a;border:1px solid #bd9237}.free{background:#e9eef4;color:#30516d;border:1px solid #becddd}.adm{background:#a7192b;color:white}.row{padding:14px 0;border-top:1px solid #e1ebf2;display:grid;gap:8px}.email,.name{overflow-wrap:anywhere}.name{font-weight:800}.actions{display:flex;flex-wrap:wrap;align-items:center;gap:8px}.actions select,input{font:inherit;padding:9px;border-radius:9px;border:1px solid #b2c8db;max-width:100%}button{background:#123e62;color:white;border:none;border-radius:8px;padding:10px 13px;font:700 14px system-ui;cursor:pointer}button.warn{background:#ae2334}.alert{padding:12px;border-radius:9px;background:#fff0e7;color:#8b3b17}.ok{background:#def5e6;color:#175c3b;padding:12px;border-radius:9px}.nav{display:flex;flex-wrap:wrap;gap:12px}.nav a{color:#103c61}</style>
<header><a href="/conta.php">← Meu perfil ADM</a><h1>Administração do Portal LivreSom <span class="badge adm">ADM</span></h1></header>
<main>
<section><h2>Configurações e operações</h2><div class="grid"><?php foreach($modules as $m):?><a class="mod" href="<?=plzAdmEsc($m[2])?>"><b><?=plzAdmEsc($m[0])?></b><span class="muted"><?=plzAdmEsc($m[1])?></span></a><?php endforeach;?></div></section>
<section><h2>Regras do Portalzinho</h2><div class="grid"><div class="mod"><span class="badge free">🆓 FREE</span><span class="kpi">25</span>perguntas/dia</div><div class="mod">EDITOR<span class="kpi">50</span>perguntas/dia</div><div class="mod"><span class="badge vip">VIP</span><span class="kpi">100</span>perguntas/dia</div><div class="mod"><span class="badge adm">ADM</span><span class="kpi">1.000</span>perguntas/dia</div></div><p class="muted">Cotas diárias renovadas à meia-noite. Consulta ao saldo não consome pergunta. Teto de IA preservado. VIP é a futura assinatura; concessões atuais e testes não cobram nada.</p></section>
<section id="cadastros"><h2>Contas cadastradas<?=is_int($total)?' ('.$total.')':''?></h2><form class="actions" method="get"><input name="q" value="<?=plzAdmEsc($q)?>" placeholder="Buscar por nome ou e-mail" maxlength="80" aria-label="Buscar contas"><button>Buscar</button></form>
<?php if($msg):?><p class="ok" role="status"><?=plzAdmEsc($msg)?></p><?php endif;if($e):?><p class="alert" role="alert"><?=plzAdmEsc($e)?></p><?php endif;?>
<?php foreach($rows as $r):$mail=plzVipEmail($r['email']??null);if($mail===null)continue;$v=$memberMap[$mail]??null;$sub=plzVipSubject($r['google_sub']??null);if(isset($v['subject'])&&$v['subject']!==$sub)$v=null;$same=$sub!==null&&$sub===plzVipSubject($user['sub']??null);?>
<div class="row"><div><span class="name"><?=plzAdmEsc($r['name']??'Leitor')?></span> <?=$same?'<span class="badge adm">ADM</span>':admBadge($v)?><p class="email muted"><?=plzAdmEsc($mail)?></p><span class="muted"><?php if(plzVipActive($v)):?>VIP até <?=plzAdmEsc(plzVipDate($v['expires_at']??null))?><?php elseif(($v['active']??false)===true):?>VIP vencido — <?=plzAdmEsc(plzVipDate($v['expires_at']??null))?><?php else:?>Sem VIP ativo<?php endif;?></span></div>
<form class="actions" method="post"><input type="hidden" name="csrf" value="<?=plzAdmEsc($csrf)?>"><input type="hidden" name="email" value="<?=plzAdmEsc($mail)?>"><select name="period" aria-label="Período VIP"><?=plzVipOptions()?></select><button name="op" value="grant"><?=plzVipActive($v)?'Redefinir VIP':'Conceder VIP'?></button><?php if(plzVipActive($v)):?><button class="warn" name="op" value="revoke">Retirar VIP</button><?php endif;?></form>
</div><?php endforeach;?>
<?php if($total===0):?><p>Nenhuma conta nesta busca.</p><?php endif;?>
<nav class="nav"><?php if($page>1):?><a href="?q=<?=rawurlencode($q)?>&amp;page=<?=$page-1?>#cadastros">← Anterior</a><?php endif;if(is_int($total)&&$page*50<$total):?><a href="?q=<?=rawurlencode($q)?>&amp;page=<?=$page+1?>#cadastros">Próxima →</a><?php endif;?></nav>
<p class="muted">Dados visíveis exclusivamente ao ADM. As funções editoriais permanecem independentes da categoria VIP. Para evitar pagamentos ou bloqueios indevidos, nenhuma conta é alterada sem ação explícita do administrador.</p></section>
</main></html>