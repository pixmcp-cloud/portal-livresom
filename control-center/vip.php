<?php
declare(strict_types=1);
try{
    $base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';
    require $base.'/bootstrap.php';require $base.'/conta.php';headers_private();ls_session($cfg);$user=ls_current($cfg);
    define('PLZ_VIP_CONTEXT',true);require dirname(__DIR__).'/portalzinho-vip-lib.php';
}catch(Throwable $e){http_response_code(503);exit('Área VIP indisponível.');}
header('Cache-Control: private, no-store');header('Content-Type: text/html; charset=utf-8');
if(!plzVipAdmin($user)||plzVipSubject($user['sub']??null)===null){
    http_response_code(403);$isGuest=!is_array($user)||plzVipSubject($user['sub']??null)===null;
    $csrfSwitch=htmlspecialchars((string)($_SESSION['csrf']??''),ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8');
    echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Acesso administrativo · Portal LivreSom</title><style>body{margin:0;background:#eff4f8;color:#15304b;font:16px system-ui,sans-serif}header{padding:22px;background:#102e4e;color:#fff;font-weight:800}main{max-width:460px;margin:32px auto;background:#fff;padding:24px;border:1px solid #d4e0eb;border-radius:18px;box-sizing:border-box;width:calc(100% - 30px)}h1{font-size:24px;margin-top:0}.btn{display:block;text-align:center;text-decoration:none;background:#b10b19;color:#fff;padding:14px;border-radius:12px;font-weight:750;margin:16px 0 8px;border:0;font-size:16px;width:100%;box-sizing:border-box}.back{display:block;text-align:center;color:#173f62;padding:12px}</style><header>Portal LivreSom · Control Center</header><main><h1>Acesso administrativo</h1>';
    if($isGuest)echo '<p>Entre com sua conta Google de administrador para gerenciar a categoria VIP.</p><a class="btn" href="/conta.php?action=login&amp;next=%2Fcontrol-center%2Fvip.php">Entrar com Google</a>';
    else echo '<p>Esta conta não tem permissão de administrador. Troque de conta para continuar.</p><form method="post" action="/conta.php?action=logout"><input type="hidden" name="csrf" value="'.$csrfSwitch.'"><button class="btn" type="submit">Sair e trocar de conta</button></form>';
    echo '<a class="back" href="/conta.php">Voltar ao meu perfil</a></main></html>';exit;
}
$csrf=(string)($_SESSION['csrf']??'');if(session_status()===PHP_SESSION_ACTIVE)session_write_close();
function vipEsc(mixed $s):string{return htmlspecialchars((string)$s,ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8');}
$error='';$message='';
if(($_SERVER['REQUEST_METHOD']??'GET')==='POST'){
    try{
        if($csrf===''||!is_string($_POST['csrf']??null)||!hash_equals($csrf,$_POST['csrf'])){http_response_code(403);throw new DomainException('Sessão vencida. Reabra a página.');}
        $op=$_POST['op']??null;$email=$_POST['email']??null;$period=$_POST['period']??null;
        if(!is_string($email)||!in_array($op,['grant','revoke'],true))throw new DomainException('Ação inválida.');
        $changed=plzVipSet($base,$user,$email,$op==='grant',is_string($period)?$period:null);
        $message=$changed?($op==='grant'?'VIP concedido ou renovado a partir de agora.':'VIP retirado.'):'O cadastro já estava nesse estado.';
    }catch(DomainException $e){$error=$e->getMessage();}
    catch(Throwable $e){$error='Não foi possível atualizar a categoria VIP.';}
}
try{$rows=plzVipList($base,$user);}catch(Throwable $e){$rows=[];$error='Não foi possível carregar os VIPs.';}
?>
<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>VIP · Control Center LivreSom</title>
<style>body{margin:0;background:#f4f6f9;color:#15304b;font:16px system-ui,sans-serif}header{background:#102e4e;color:#fff;padding:22px}header a{color:#e7f2ff}main{max-width:820px;margin:auto;padding:20px}section{background:#fff;border:1px solid #d4e0eb;border-radius:16px;padding:18px;margin:0 0 14px}h1,h2{margin:0 0 10px}.muted{color:#586f83}.badge{display:inline-flex;background:#f8deb0;color:#674209;border:1px solid #ba8b25;padding:3px 9px;border-radius:999px;font-size:12px;font-weight:900;letter-spacing:.04em}label{display:block;font-weight:700}select{font:16px system-ui;padding:9px;border:1px solid #a9bfd0;border-radius:8px;margin:8px 6px 12px 0}input[type=email]{display:block;box-sizing:border-box;width:100%;max-width:470px;padding:12px;font:16px system-ui;border:1px solid #a9c0d4;border-radius:10px;margin:8px 0 12px}button{background:#123d62;color:#fff;border:0;border-radius:10px;padding:11px 15px;font-weight:750;cursor:pointer}button.revoke{background:#a42735}.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;border-top:1px solid #dae4ec;padding:12px 0}.email{overflow-wrap:anywhere}.ok,.err{padding:12px;border-radius:10px}.ok{background:#d9f4e7;color:#145c3c}.err{background:#ffe5e8;color:#8c192b}</style>
<header><a href="/control-center/colunistas.php">← Control Center</a><h1>Gestão VIP <span class="badge">VIP</span></h1></header><main>
<section><h2>Categoria de futuros assinantes</h2><p>VIP recebe 100 perguntas por dia no Portalzinho e um selo ao lado do nome. Concessão manual gratuita, identificada pelo e-mail da conta Google. Nenhuma cobrança ou assinatura automática.</p><p class="muted">A categoria VIP não concede acesso editorial ou administrativo, e o limite ADM de 1.000 permanece intacto.</p></section>
<?php if($message!==''):?><p class="ok" role="status"><?=vipEsc($message)?></p><?php endif;if($error!==''):?><p class="err" role="alert"><?=vipEsc($error)?></p><?php endif;?>
<section><h2>Conceder VIP</h2><form method="post"><input type="hidden" name="csrf" value="<?=vipEsc($csrf)?>"><input type="hidden" name="op" value="grant"><label for="vipemail">E-mail exato da conta Google</label><input id="vipemail" name="email" type="email" maxlength="254" required autocomplete="off" placeholder="nome@gmail.com"><label for="vipperiod">Período</label><select id="vipperiod" name="period" required><?=plzVipOptions()?></select><button type="submit">Conceder VIP</button></form><p class="muted">O benefício é aplicado à conta autenticada correspondente; na primeira utilização, vincula-se ao identificador estável da conta.</p></section>
<section><h2>Contas VIP</h2><?php if(!$rows):?><p>Nenhum VIP concedido pelo painel.</p><?php endif;foreach($rows as $row):?><div class="row"><div class="email"><?=vipEsc($row['email'])?> <?php if($row['effective_active']):?><span class="badge"><?=($row['period']??'')==='24h'?'VIP TESTE':'VIP'?></span> <span class="muted">até <?=vipEsc(plzVipDate($row['expires_at']??null))?></span><?php else:?><span class="muted"><?=$row['expired']?'Vencido':'Revogado'?></span><?php endif;?></div><form method="post"><input type="hidden" name="csrf" value="<?=vipEsc($csrf)?>"><input type="hidden" name="email" value="<?=vipEsc($row['email'])?>"><select name="period" aria-label="Novo período VIP"><?=plzVipOptions()?></select> <button name="op" value="grant">Redefinir VIP</button><?php if($row['effective_active']):?> <button name="op" value="revoke" class="revoke">Retirar VIP</button><?php endif;?></form></div><?php endforeach;?></section>
</main></html>
