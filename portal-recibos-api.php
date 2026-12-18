<?php
declare(strict_types=1);
/* Aviso de recibo novo para o administrador (Maikon): só admin lê a lista de
   recibos não vistos e marca como visto. Nenhum dado financeiro público. */
try{$base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';headers_private();ls_session($cfg);define('LS_PRO_CONTEXT',true);require __DIR__.'/portal-profissional-lib.php';require __DIR__.'/portal-recibos-lib.php';$user=ls_current($cfg);}catch(Throwable $e){http_response_code(503);header('Content-Type: application/json; charset=utf-8');echo '{"unseen":[]}';exit;}
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
rec_limpeza_fantasmas($base);
if(!$user||!pro_admin($user)){http_response_code($user?403:401);echo '{"unseen":[]}';exit;}
try{
 if($_SERVER['REQUEST_METHOD']==='POST'){
  pro_need(hash_equals((string)$_SESSION['csrf'],(string)($_POST['csrf']??'')),'Sessão inválida.');
  pro_need(($_POST['action']??'')==='seen','Ação inválida.');
  $id=(string)($_POST['id']??'');
  pro_need(preg_match('/^[a-f0-9]{32}$/D',$id)===1,'Recibo inválido.');
  echo json_encode(['seen'=>rec_mark_seen($base,$id)],JSON_THROW_ON_ERROR);exit;
 }
 $unseen=array_map(fn($r)=>[
  'id'=>$r['id'],
  'numero'=>$r['numero']??'',
  'patrocinador'=>$r['patrocinador'],
  'colunista'=>rec_nome_publico((string)($r['author']??''),(string)$r['author_name']),
  'valor'=>rec_brl((int)$r['valor_centavos']),
  'portal'=>rec_brl((int)$r['portal_centavos']),
  'comissao'=>rec_brl((int)$r['colunista_centavos']),
  'frente'=>rec_frente($r),
  'fundador'=>!empty($r['fundador'])||rec_fundador_plano((string)($r['plano']??'')),
  'status'=>rec_frente($r)!=='coluna'?(($r['status_publicacao']??'')==='liberado'?'liberado':(rec_reserva_expirada($r)?'reserva_expirada':'aguardando_pagamento')):'publicado',
  'vencimento'=>rec_data_br((string)$r['vencimento']),
  'composicao'=>rec_comp_texto($r),
 ],rec_unseen($base));
 echo json_encode(['unseen'=>$unseen,'csrf'=>(string)$_SESSION['csrf']],JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);
}catch(Throwable $e){http_response_code(503);echo '{"unseen":[]}';}
