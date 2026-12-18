<?php
declare(strict_types=1);
/* Gerador de recibo de patrocínio de coluna (ordem do Maikon, 18/12/2026).
   Colunista gera o recibo da própria coluna; administrador vê todos.
   Cada recibo novo de colunista gera pop-up de aviso para o Maikon
   (portal-recibos-aviso.js), visível em qualquer página, inclusive no feed. */
try{$base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';headers_private();ls_session($cfg);define('LS_PRO_CONTEXT',true);require dirname(__DIR__).'/portal-profissional-lib.php';require dirname(__DIR__).'/portal-recibos-lib.php';$user=ls_current($cfg);$authors=$store->run(fn($s)=>$s['authors']);}catch(Throwable $e){http_response_code(503);exit('Área de recibos indisponível.');}
/* CSP própria: sem script-src o navegador bloqueava todo o JS da tela
   (permuta não atualizava e o resumo ficava vazio no celular, 18/12 15:59). */
header("Content-Security-Policy: default-src 'none'; script-src 'self' 'unsafe-inline'; connect-src 'self'; style-src 'unsafe-inline'; img-src 'self' data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
header('Cache-Control: no-store');
rec_limpeza_fantasmas($base);
if(isset($_GET['compartilhado'])){
 $r=rec_by_token($base,(string)$_GET['compartilhado']);
 if($r===null){http_response_code(404);exit('Recibo não encontrado.');}
 header('Content-Type: text/html; charset=utf-8');header('X-Robots-Tag: noindex, nofollow');header('Cache-Control: no-store');
 /* Link compartilhado: quem recebe vê só este recibo, com Imprimir premium;
    Compartilhar e voltar à lista ficam só para quem está logado. */
 echo rec_render_html($r,($_GET['print']??'')==='1',null);exit;
}
if(!$user){header('Location: /conta.php?action=login&next=%2Fcontrol-center%2Frecibos.php',true,303);exit;}
$admin=pro_admin($user);$author=pro_author($user,$authors);
if(!$admin&&$author===null){http_response_code(403);header('Content-Type: text/html; charset=utf-8');echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Recibos · Portal LivreSom</title><style>body{font:16px system-ui;max-width:560px;margin:auto;padding:24px}a.btn,button{display:inline-block;background:#b10b19;color:#fff;padding:12px 18px;border:0;border-radius:8px;text-decoration:none;font-weight:700;font-size:16px;margin:6px 6px 0 0;cursor:pointer}</style><h1>Recibos são da área dos colunistas</h1><p>Você entrou como <strong>'.rec_h($user['email']??'').'</strong>, e essa conta não está vinculada a uma coluna do Portal.</p><p>Se você é colunista ou o administrador, saia e entre com a conta Google cadastrada no Portal.</p><form method="post" action="/conta.php?action=logout" style="display:inline"><input type="hidden" name="csrf" value="'.rec_h((string)$_SESSION['csrf']).'"><button type="submit">Sair e trocar de conta</button></form><a class="btn" href="/conta.php">Minha conta</a><a class="btn" href="/">Voltar ao Portal</a></html>';exit;}
$csrf=(string)$_SESSION['csrf'];$error='';
try{
 if($_SERVER['REQUEST_METHOD']==='POST'){
  pro_need(hash_equals($csrf,(string)($_POST['csrf']??'')),'Sessão inválida.');
  if(($_POST['action']??'')==='share'){
   $link=rec_share_link($base,$user,$authors,(string)($_POST['id']??''));
   header('Content-Type: application/json; charset=utf-8');header('Cache-Control: no-store');
   echo json_encode($link,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);exit;
  }
  if(($_POST['action']??'')==='preview'){
   /* Prévia (botão Visualizar ao lado do Gerar): valida e mostra o recibo
      exatamente como vai sair, sem gravar, sem número e sem pop-up. */
   $r=rec_montar($user,$authors,$_POST);
   header('Content-Type: text/html; charset=utf-8');header('Cache-Control: no-store');
   echo rec_render_html($r,false,null,array_merge($_POST,['csrf'=>$csrf]));exit;
  }
  if(($_POST['action']??'')==='delete'){
   /* Excluir recibo: só admin (rec_delete barra colunista), anula e as
      finanças atualizam na hora porque lista/gráfico ignoram anulados. */
   $excluido=rec_delete($base,$user,$authors,(string)($_POST['id']??''));
   header('Location: /control-center/recibos.php?excluido='.rawurlencode((string)($excluido['numero']??'')),true,303);exit;
  }
  if(($_POST['action']??'')==='liberar'){
   /* Só admin confirma o pagamento e libera o anúncio do feed no ar. */
   $liberado=rec_liberar_feed($base,$user,(string)($_POST['id']??''));
   header('Location: /control-center/recibos.php?liberado='.rawurlencode((string)($liberado['numero']??'')),true,303);exit;
  }
  pro_need(($_POST['action']??'')==='create','Ação inválida.');
  $r=rec_create($base,$user,$authors,$_POST);
  header('Location: /control-center/recibos.php?id='.rawurlencode($r['id']).(!empty($r['_duplicado'])?'&duplicado=1':'&novo=1'),true,303);exit;
 }
 $id=(string)($_GET['id']??'');
 if($id!==''){
  $r=rec_get($base,$user,$authors,$id);
  if($r===null){http_response_code(404);exit('Recibo não encontrado.');}
  header('Content-Type: text/html; charset=utf-8');
  $aviso=(($_GET['duplicado']??'')==='1')
   ?'⚠️ Já existe o recibo '.($r['numero']??'').' deste cliente nesta vigência — nenhum recibo novo foi gerado. Este é o recibo já existente:'
   :null;
  echo rec_render_html($r,($_GET['print']??'')==='1',(string)$_SESSION['csrf'],null,$aviso,$admin?(string)$_SESSION['csrf']:null);exit;
 }
 $rows=rec_list($base,$user,$authors);
}catch(DomainException $e){$error=$e->getMessage();$rows=rec_list($base,$user,$authors);}catch(Throwable $e){http_response_code(503);exit('Operação indisponível.');}
$autorForm=$author;
if($admin){
 $pedido=(string)($_GET['author']??'');
 if(isset($authors[$pedido]))$autorForm=$pedido;
 else{$autorForm=$author??array_key_first($authors);
  /* Admin sem escolha: abre já num colunista com cliente ativo publicado,
     para o patrocínio aparecer selecionável de cara (ex.: Patrola/Pimentel). */
  if(!rec_clientes_ativos((string)$autorForm))foreach($authors as $aid=>$a)if(rec_clientes_ativos($aid)){$autorForm=$aid;break;}}
}
$clientes=$autorForm!==null?rec_clientes_ativos($autorForm):[];
$inventarioTopo=rec_inventario_global($base);
$tz=new DateTimeZone('America/Sao_Paulo');
$hoje=(new DateTimeImmutable('now',$tz))->format('Y-m-d');
$venc=(new DateTimeImmutable('now',$tz))->modify('+30 days')->format('Y-m-d');
header('Content-Type: text/html; charset=utf-8');
echo '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Recibos de patrocínio · Portal LivreSom</title><style>'
.'body{font:16px system-ui;background:#f4f5f7;color:#16191f;margin:0}header{background:#121722;color:#fff;padding:20px}main{max-width:900px;margin:auto;padding:18px}'
.'section{background:#fff;border:1px solid #d9dce2;border-radius:12px;padding:18px;margin:12px 0}h1,h2{margin:0 0 12px}'
.'label{display:block;margin:11px 0;font-weight:600}input,select{display:block;box-sizing:border-box;width:100%;padding:11px;border:1px solid #aaa;border-radius:7px;font:inherit;margin-top:4px}'
.'button,.btn{display:inline-block;background:#b10b19;color:#fff;border:0;border-radius:7px;padding:11px 16px;font:700 15px system-ui;cursor:pointer;text-decoration:none}'
.'.btn.sec{background:#fff;color:#b10b19;border:1px solid #b10b19;padding:8px 12px;font-size:14px}'
.'table{width:100%;border-collapse:collapse}td,th{padding:9px 7px;border-bottom:1px solid #e4e6ea;text-align:left;vertical-align:top}'
.'.scroll{overflow:auto}.error{color:#9b1320;font-weight:700}.novo{background:#fff3cd;border:1px solid #e6c34a;color:#6b5200;border-radius:20px;padding:1px 9px;font-size:12px;font-weight:800}'
.'.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:0 16px}.muted{color:#555;font-size:14px}'
.'#divisao-preview{background:#faf7f2;border:1px solid #e8ddc8;border-radius:9px;padding:11px 14px;margin:12px 0;line-height:1.55}'
.'#divisao-preview .linha{display:flex;justify-content:space-between;gap:12px}'
.'#divisao-preview .total{font-weight:800;font-size:17px;border-bottom:1px solid #e8ddc8;padding-bottom:5px;margin-bottom:5px}'
.'#divisao-preview .sobra{font-weight:800;border-top:1px solid #e8ddc8;padding-top:5px;margin-top:5px}'
.'input[readonly]{background:#eef0f3;color:#555;cursor:not-allowed;border-style:dashed}'
.'.valores{display:flex;gap:10px;flex-wrap:wrap;margin:6px 0 4px}'
.'.valores label{margin:0;flex:1;min-width:130px;position:relative}'
.'.valores input{position:absolute;opacity:0;pointer-events:none;width:1px;height:1px;padding:0;margin:0}'
.'.valores span{display:block;text-align:center;padding:14px 10px;border:2px solid #c8ccd4;border-radius:12px;font-weight:800;font-size:17px;cursor:pointer;background:#fff}'
.'.valores input:checked+span{border-color:#b10b19;background:#b10b19;color:#fff;box-shadow:0 6px 16px rgba(177,11,25,.35)}'
.'.valores input:focus-visible+span{outline:3px solid #121722;outline-offset:2px}'
.'.planos span{font-size:15px;line-height:1.35;padding:13px 10px}'
.'.planos small{display:block;font-weight:600;font-size:13px;opacity:.85;margin-top:3px}'
.'#descricao-plano{background:#f7f8fa;border:1px solid #d9dce2;border-left:5px solid #b10b19;border-radius:9px;padding:11px 14px;margin:10px 0;line-height:1.55}'
.'#descricao-plano b{display:block;margin-bottom:2px}'
.'.composicao{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}'
.'.vazio{background:#f7f8fa;border:1px dashed #c8ccd4;border-radius:10px;padding:20px;text-align:center;color:#444}'
.'button:disabled{background:#9aa0aa;cursor:not-allowed}'
.'.acoes-form{display:flex;gap:12px;flex-wrap:wrap;margin-top:14px}'
.'.acoes-form button{flex:1;min-width:200px;min-height:54px;border-radius:12px;font-size:17px;font-weight:800}'
.'#btn-gerar{background:linear-gradient(180deg,#d11425,#9c0a17);box-shadow:0 6px 16px rgba(177,11,25,.35)}'
.'#btn-visualizar{background:#fff;color:#121722;border:2px solid #121722;box-shadow:0 6px 16px rgba(18,23,34,.15)}'
.'input.invalido,select.invalido{border:2px solid #d11425!important;background:#fff1f2!important;box-shadow:0 0 0 3px rgba(209,20,37,.18)}'
.'.erro-campo{display:none;color:#b10b19;font-size:13.5px;font-weight:700;margin-top:4px}'
.'.erro-campo.mostrar{display:block}'
.'@media(prefers-color-scheme:dark){body{background:#10131a;color:#eef1f6}section{background:#171b23;border-color:#2c333f}'
.'input,select{background:#1f2530;color:#eef1f6;border-color:#3a4250}.muted{color:#aab3c0}td,th{border-bottom-color:#2c333f}'
.'#divisao-preview{background:#241f16;border-color:#4a3f28}#divisao-preview .total{border-bottom-color:#4a3f28}#divisao-preview .sobra{border-top-color:#4a3f28}'
.'input[readonly]{background:#141922;color:#9aa5b5;border-color:#3a4250}.valores span{background:#1f2530;border-color:#3a4250;color:#eef1f6}'
.'.valores input:checked+span{background:#b10b19;border-color:#ff6b76;color:#fff}.vazio{background:#1f2530;border-color:#3a4250;color:#c6cdd8}'
.'input.invalido,select.invalido{background:#3a1420!important;border-color:#ff4757!important}.erro-campo{color:#ff8a94}'
.'#btn-visualizar{background:#1f2530;color:#eef1f6;border-color:#eef1f6}'
.'#descricao-plano{background:#1f2530;border-color:#3a4250;border-left-color:#ff4757}'
.'#inventario-topo,#inventario-resumo,#inventario-bom-dia,#inventario-videos{background:#241f16!important;border-color:#4a3f28!important}}'
.'@media(max-width:640px){main{padding:10px}section{padding:14px}.acoes-form{flex-direction:column}.acoes-form button{width:100%;min-width:0}'.'table.recibos thead{display:none}table.recibos,table.recibos tbody,table.recibos tr,table.recibos td{display:block;width:100%;box-sizing:border-box}'.'table.recibos tr{border:1px solid #d9dce2;border-radius:12px;padding:10px 12px;margin:0 0 12px}'.'table.recibos td{border-bottom:1px solid #e4e6ea;padding:7px 0;word-break:break-word}'.'table.recibos td:last-child{border-bottom:0}'.'table.recibos td::before{content:attr(data-label);display:block;font-size:12px;font-weight:800;text-transform:uppercase;letter-spacing:.04em;color:#777;margin-bottom:2px}'.'table.recibos td .btn{margin:4px 6px 4px 0}}'.'@media(max-width:640px) and (prefers-color-scheme:dark){table.recibos tr{border-color:#2c333f}table.recibos td{border-bottom-color:#2c333f}table.recibos td::before{color:#9aa5b5}}'
.'</style></head><body><header><h1>Recibos de patrocínio</h1>'.($admin?'Todos os recibos das colunas':'Recibos da sua coluna').'</header><main>'
.'<p><a href="/conta.php">Minha conta</a> · <a href="/control-center/colunistas.php'.($admin?'':'?view=mine').'">'.($admin?'Control Center · Colunistas':'Minha coluna e financeiro').'</a> · <a href="/control-center/editorial.php">Escrever coluna</a> · <a href="/control-center/vendas.php">VENDAS</a></p>';
if($error)echo '<p class="error">'.rec_h($error).'</p>';
if((($_GET['liberado']??'')!==''))echo '<p style="background:#e7f7ee;border:1px solid #35d07f;color:#0d5c30;border-radius:10px;padding:12px 14px;font-weight:700">✅ Pagamento confirmado e anúncio liberado para entrar no ar (recibo '.rec_h((string)$_GET['liberado']).').</p>';
if((($_GET['excluido']??'')!==''))echo '<p style="background:#e7f7ee;border:1px solid #35d07f;color:#0d5c30;border-radius:10px;padding:12px 14px;font-weight:700">🗑 Recibo '.rec_h((string)$_GET['excluido']).' excluído (anulado). Ele já saiu da lista e das finanças.</p>';
$frentePadrao=$clientes?'coluna':'feed';
echo '<section><h2>Gerar recibo novo</h2>'
 .'<p class="muted">Dez frentes de venda, no mesmo gerador: <strong>🎬 pacote Resumo do Dia</strong> e <strong>☀️ pacote Bom Dia AMESC</strong> (R$ 1.000,00 cada, exclusivos — rodapé em todos os vídeos e divulgações do programa + página premium com áudio + banner no rotativo do topo incluso), <strong>patrocínio da coluna</strong> (R$ 100,00 rodapé + página simples; R$ 200,00 rodapé, banner + página premium — 70% do colunista e 30% do Portal), <strong>publicidade no feed do Portal</strong> (R$ 200,00 rodapé do feed + página simples; R$ 400,00 banner no feed, rodapé + página premium), <strong>⚽ patrocínio Esporte / Jogos de hoje</strong> (R$ 200,00 rodapé da seção + página simples; R$ 400,00 banner na seção, rodapé + página premium), <strong>📺 patrocínio Vídeos/TV AMESC</strong> (R$ 300,00 exclusivo, rodapé nos vídeos + página premium), <strong>patrocínio Brasil e Mundo</strong> (R$ 70,00, só rodapé da seção, sem página — produto de entrada), <strong>patrocínio Horóscopo</strong> (R$ 70,00 só rodapé, sem página; R$ 100,00 rodapé + página simples), <strong>patrocínio Tempo</strong> (R$ 100,00 rodapé da página do Tempo + página simples) e <strong>banner do topo</strong> logo abaixo da matéria fixada da Alpha, nunca acima nem no lugar dela (fixo exclusivo R$ 800,00, um patrocinador por vez; rotativo R$ 600,00, até 3 patrocinadores alternando — página premium com áudio nos dois). Fora a coluna, todas pagam 30% de comissão ao colunista e 70% ao Portal, preço fechado e só em dinheiro. ⭐ <strong>Patrocinador Fundador:</strong> Resumo do Dia, Bom Dia AMESC e banners do topo (fixo e rotativo) têm o preço atual travado por <strong>6 meses</strong> contados da confirmação do pagamento, com prioridade de renovação — a condição entra automática na descrição do recibo. A descrição do recibo muda automática com a frente e o plano. Vigência de 30 dias, vencimento calculado.'.($admin?'':' Ao gerar, o Maikon recebe o aviso na hora.').' <strong>Anúncio fora da coluna só entra no ar depois que o Maikon confirmar o pagamento</strong> — registrar a venda não publica sozinho.</p>';
if($admin){
 echo '<form method="get"><label>Colunista<select name="author" onchange="this.form.submit()">';
 foreach($authors as $a)echo '<option value="'.rec_h($a['id']).'"'.($autorForm===$a['id']?' selected':'').'>'.rec_h(rec_nome_publico((string)$a['id'],(string)$a['name'])).'</option>';
 echo '</select></label></form>';
}
/* Ação padrão é a prévia, nunca gerar: Enter no teclado ou reenvio do
   formulário não cria recibo. Gerar só no clique explícito, com token
   de idempotência deste formulário. */
echo '<form method="post" id="form-recibo" novalidate><input type="hidden" name="csrf" value="'.rec_h($csrf).'"><input type="hidden" name="action" id="acao-form" value="preview"><input type="hidden" name="idem" value="'.bin2hex(random_bytes(16)).'">'
.($admin?'<input type="hidden" name="author" value="'.rec_h($autorForm).'">':'')
.'<label style="margin-bottom:2px">Frente da venda</label>'
.'<div class="valores planos" role="radiogroup" aria-label="Frente da venda">'
.'<label><input type="radio" name="frente" value="coluna"'.($frentePadrao==='coluna'?' checked':'').'><span>📰 Patrocínio da coluna<small>cliente ativo da coluna · 70% do colunista</small></span></label>'
.'<label><input type="radio" name="frente" value="feed"'.($frentePadrao==='feed'?' checked':'').'><span>📣 Publicidade no feed<small>cliente novo · 30% de comissão do colunista</small></span></label>'
.'<label><input type="radio" name="frente" value="resumo"><span>🎬 Resumo do Dia · R$ 1.000,00<small>pacote exclusivo: vídeos + divulgações + página premium + rotativo do topo · comissão de R$ 300,00</small></span></label>'
.'<label><input type="radio" name="frente" value="bom-dia"><span>☀️ Bom Dia AMESC · R$ 1.000,00<small>pacote exclusivo: vídeos + divulgações + página premium + rotativo do topo · comissão de R$ 300,00</small></span></label>'
.'<label><input type="radio" name="frente" value="esporte"><span>⚽ Esporte · R$ 200,00 ou R$ 400,00<small>Jogos de hoje: rodapé + página simples ou banner + página premium · 30% de comissão</small></span></label>'
.'<label><input type="radio" name="frente" value="videos"><span>📺 Vídeos/TV AMESC · R$ 300,00<small>exclusivo: rodapé nos vídeos + página premium · comissão de R$ 90,00</small></span></label>'
.'<label><input type="radio" name="frente" value="brasil-mundo"><span>🌎 Brasil e Mundo · R$ 70,00<small>só rodapé da seção, sem página · comissão de R$ 21,00</small></span></label>'
.'<label><input type="radio" name="frente" value="horoscopo"><span>🔮 Horóscopo · R$ 70,00 ou R$ 100,00<small>sem página ou com página simples · 30% de comissão</small></span></label>'
.'<label><input type="radio" name="frente" value="tempo"><span>🌦️ Tempo · R$ 100,00<small>rodapé da página do Tempo + página simples · comissão de R$ 30,00</small></span></label>'
.'<label><input type="radio" name="frente" value="topo"><span>🏆 Topo do Portal · R$ 800,00 ou R$ 600,00<small>banner abaixo da Alpha · 30% de comissão</small></span></label>'
.'</div>'
.'<div id="bloco-coluna"'.($frentePadrao==='feed'?' hidden':'').'>';
if(!$clientes){
 echo '<div class="vazio">Nenhum cliente ativo publicado nesta coluna ainda.<br>'
 .'O recibo de coluna só é gerado para patrocínio já publicado e ativo no Portal — quando o patrocínio entrar no ar, o cliente aparece aqui para selecionar. A venda de publicidade no feed já está liberada na outra frente.</div>';
}else{
 echo '<label>Patrocínio (cliente ativo publicado na coluna)<select name="cliente" id="cliente" required>';
 foreach($clientes as $c){
  echo '<option value="'.rec_h($c['id']).'">'.rec_h($c['nome'])
  .($c['validade_ate']!==''?' · vigente até '.rec_data_br($c['validade_ate']):'').'</option>';
 }
 echo '</select><span class="erro-campo" id="erro-cliente"></span></label>'
 .'<label style="margin-bottom:2px">Valor do patrocínio</label>'
 .'<div class="valores" role="radiogroup" aria-label="Valor do patrocínio">'
 .'<label><input type="radio" name="valor_opcao" value="100"><span>R$ 100,00</span></label>'
 .'<label><input type="radio" name="valor_opcao" value="200" checked><span>R$ 200,00</span></label>'
 .'<label><input type="radio" name="valor_opcao" value="personalizado"><span>Personalizado</span></label>'
 .'</div>'
 .'<div id="valor-personalizado" hidden><label>Valor personalizado (R$)<input name="valor" id="valor" inputmode="decimal" placeholder="Ex.: 350,00"><span class="erro-campo" id="erro-valor"></span></label>'
 .'<label style="margin-bottom:2px">Descrição do patrocínio vendido</label>'
 .'<div class="valores planos" role="radiogroup" aria-label="Descrição do patrocínio vendido">'
 .'<label><input type="radio" name="plano" value="simples"><span>Rodapé + página simples<small>nome no rodapé da coluna e página simples do patrocinador</small></span></label>'
 .'<label><input type="radio" name="plano" value="premium" checked><span>Rodapé, banner + página premium<small>banner na coluna e página premium com botão de contato e áudio</small></span></label>'
 .'</div></div>'
 .'<div class="composicao">'
 .'<label>Parte do colunista em dinheiro (%)<input name="pct_dinheiro" id="pct-dinheiro" type="number" min="0" max="100" step="1" value="100" inputmode="numeric"><span class="erro-campo" id="erro-pct-dinheiro"></span></label>'
 .'<label>Parte do colunista em permuta (%) — automático<input id="pct-permuta" type="number" value="0" readonly tabindex="-1" aria-readonly="true" title="Calculado automático: 100% menos a parte em dinheiro"></label>'
 .'</div>';
}
echo '</div>'
.'<div id="bloco-feed"'.($frentePadrao==='coluna'?' hidden':'').'>'
.'<div class="grid">'
.'<label>Nome do negócio anunciante<input name="cliente_nome" id="cliente-nome" maxlength="120" placeholder="Ex.: Pizzaria do Zé" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome"></span></label>'
.'<label>Contato do anunciante (WhatsApp ou e-mail)<input name="cliente_contato" id="cliente-contato" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato"></span></label>'
.'</div>'
.'<label style="margin-bottom:2px">Plano do feed (preço fechado, só em dinheiro)</label>'
.'<div class="valores planos" role="radiogroup" aria-label="Plano de publicidade no feed">'
.'<label><input type="radio" name="valor_feed" value="200" checked><span>R$ 200,00<small>rodapé do feed + página simples do anunciante · comissão de R$ 60,00</small></span></label>'
.'<label><input type="radio" name="valor_feed" value="400"><span>R$ 400,00<small>banner no feed, rodapé + página premium · comissão de R$ 120,00</small></span></label>'
.'</div>'
.'<p class="muted">A venda fica registrada no teu nome como vendedor e o Maikon é avisado na hora. O anúncio <strong>só entra no ar depois que ele confirmar o pagamento</strong> no painel.</p>'
.'</div>'
.'<div id="bloco-bm" hidden>'
.'<div class="grid">'
.'<label>Nome do negócio patrocinador<input name="cliente_nome_bm" id="cliente-nome-bm" maxlength="120" placeholder="Ex.: Pizzaria do Zé" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome-bm"></span></label>'
.'<label>Contato do patrocinador (WhatsApp ou e-mail)<input name="cliente_contato_bm" id="cliente-contato-bm" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato-bm"></span></label>'
.'</div>'
.'<div class="valores planos"><label><input type="radio" name="valor_bm" value="70" checked><span>R$ 70,00 — rodapé da seção Brasil e Mundo<small>30 dias · sem página, sem banner, sem áudio · tua comissão de R$ 21,00</small></span></label></div>'
.'<label>Link de destino escolhido pelo cliente (clique vai direto pra lá)<input name="cliente_link_bm" id="cliente-link-bm" maxlength="500" placeholder="Ex.: https://instagram.com/negocio" autocomplete="off" inputmode="url"><span class="erro-campo" id="erro-cliente-link-bm"></span></label>'
.'<p class="muted">Produto de entrada: só o nome do patrocinador no rodapé da seção Brasil e Mundo, sem página — ao clicar, o leitor vai direto para o link escolhido pelo cliente. A venda fica registrada no teu nome, o Maikon é avisado na hora e o patrocínio <strong>só entra no ar depois que ele confirmar o pagamento</strong>.</p>'
.'</div>'
.'<div id="bloco-horoscopo" hidden>'
.'<div class="grid">'
.'<label>Nome do negócio patrocinador<input name="cliente_nome_hor" id="cliente-nome-hor" maxlength="120" placeholder="Ex.: Floricultura da Ana" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome-hor"></span></label>'
.'<label>Contato do patrocinador (WhatsApp ou e-mail)<input name="cliente_contato_hor" id="cliente-contato-hor" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato-hor"></span></label>'
.'</div>'
.'<label style="margin-bottom:2px">Opção do Horóscopo (preço fechado, só em dinheiro)</label>'
.'<div class="valores planos" role="radiogroup" aria-label="Opção de patrocínio Horóscopo">'
.'<label><input type="radio" name="valor_horoscopo" value="70" checked><span>R$ 70,00 — só rodapé, sem página<small>30 dias · clique vai pro link do cliente · comissão de R$ 21,00</small></span></label>'
.'<label><input type="radio" name="valor_horoscopo" value="100"><span>R$ 100,00 — rodapé + página simples<small>30 dias · página simples do patrocinador · comissão de R$ 30,00</small></span></label>'
.'</div>'
.'<div id="campo-link-hor"><label>Link de destino escolhido pelo cliente (clique vai direto pra lá)<input name="cliente_link_hor" id="cliente-link-hor" maxlength="500" placeholder="Ex.: https://instagram.com/negocio" autocomplete="off" inputmode="url"><span class="erro-campo" id="erro-cliente-link-hor"></span></label></div>'
.'<p class="muted">O Horóscopo é consulta de todo dia: a marca do patrocinador aparece no rodapé da seção durante a vigência. A venda fica registrada no teu nome, o Maikon é avisado na hora e o patrocínio <strong>só entra no ar depois que ele confirmar o pagamento</strong>.</p>'
.'</div>'
.'<div id="bloco-tempo" hidden>'
.'<div class="grid">'
.'<label>Nome do negócio patrocinador<input name="cliente_nome_tempo" id="cliente-nome-tempo" maxlength="120" placeholder="Ex.: Agropecuária do Sul" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome-tempo"></span></label>'
.'<label>Contato do patrocinador (WhatsApp ou e-mail)<input name="cliente_contato_tempo" id="cliente-contato-tempo" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato-tempo"></span></label>'
.'</div>'
.'<div class="valores planos"><label><input type="radio" name="valor_tempo" value="100" checked><span>R$ 100,00 — rodapé da página do Tempo + página simples<small>30 dias · página simples do patrocinador · comissão de R$ 30,00</small></span></label></div>'
.'<p class="muted">A previsão do tempo é consulta de todo dia para se programar: a marca do patrocinador aparece no rodapé da página do Tempo, clicando para a página simples dele. A venda fica registrada no teu nome, o Maikon é avisado na hora e o patrocínio <strong>só entra no ar depois que ele confirmar o pagamento</strong>.</p>'
.'</div>';
echo '<div id="bloco-topo" hidden>'
.'<div class="grid">'
.'<label>Nome do negócio anunciante<input name="cliente_nome_topo" id="cliente-nome-topo" maxlength="120" placeholder="Ex.: Mercado Central" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome-topo"></span></label>'
.'<label>Contato do anunciante (WhatsApp ou e-mail)<input name="cliente_contato_topo" id="cliente-contato-topo" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato-topo"></span></label>'
.'</div>'
.'<label style="margin-bottom:2px">Banner do topo, logo abaixo da matéria fixada da Alpha (preço fechado, só em dinheiro)</label>'
.'<div class="valores planos" role="radiogroup" aria-label="Banner do topo do Portal">'
.'<label><input type="radio" name="valor_topo" value="800" checked><span>R$ 800,00 — fixo exclusivo<small>30 dias · um patrocinador por vez, sem alternar · página premium com áudio · comissão de R$ 240,00</small></span></label>'
.'<label><input type="radio" name="valor_topo" value="600"><span>R$ 600,00 — rotativo<small>30 dias · até 3 patrocinadores alternando · página premium com áudio · comissão de R$ 180,00</small></span></label>'
.'</div>'
.'<div id="inventario-topo" style="background:#faf7f2;border:1px solid #e8ddc8;border-radius:9px;padding:11px 14px;margin:10px 0;line-height:1.55">'
.'<strong>Vagas do topo agora:</strong> fixo exclusivo '.($inventarioTopo['topo-fixo']['livres']>0?'✅ livre':'⛔ ocupado nesta vigência').' · rotativo '.$inventarioTopo['topo-rotativo']['ocupadas'].' de 3 vagas ocupadas'.($inventarioTopo['topo-rotativo']['livres']>0?' ('.$inventarioTopo['topo-rotativo']['livres'].' livre'.($inventarioTopo['topo-rotativo']['livres']>1?'s':'').')':' — ⛔ lotado nesta vigência').'.<br>'
.'<span class="muted">A venda aguardando confirmação de pagamento segura a vaga por <strong>72 horas</strong>; sem confirmação nesse prazo, a reserva expira e a vaga libera sozinha. Banner vencido sem renovação paga sai do ar e libera a vaga. Se estiver lotado nas datas escolhidas, o sistema bloqueia e não registra a venda.</span></div>'
.'<p class="muted">O banner entra <strong>logo abaixo da matéria fixada da Telemensagem Alpha — nunca acima nem no lugar dela</strong>, sinalizado como publicidade, clicando para a página premium do patrocinador. A venda fica registrada no teu nome, o Maikon é avisado na hora e o banner <strong>só entra no ar depois que ele confirmar o pagamento</strong>.</p>'
.'</div>';
echo '<div id="bloco-resumo" hidden>'
.'<div class="grid">'
.'<label>Nome do negócio patrocinador<input name="cliente_nome_resumo" id="cliente-nome-resumo" maxlength="120" placeholder="Ex.: Mercado Central" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome-resumo"></span></label>'
.'<label>Contato do patrocinador (WhatsApp ou e-mail)<input name="cliente_contato_resumo" id="cliente-contato-resumo" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato-resumo"></span></label>'
.'</div>'
.'<div class="valores planos"><label><input type="radio" name="valor_resumo" value="1000" checked><span>R$ 1.000,00 — pacote exclusivo do Resumo do Dia<small>30 dias · rodapé em todos os vídeos e divulgações do resumo + página premium com áudio + banner no rotativo do topo · tua comissão de R$ 300,00</small></span></label></div>'
.'<div id="inventario-resumo" style="background:#faf7f2;border:1px solid #e8ddc8;border-radius:9px;padding:11px 14px;margin:10px 0;line-height:1.55">'
.'<strong>Vaga do pacote agora:</strong> '.($inventarioTopo['resumo-pacote']['livres']>0?'✅ livre (um patrocinador por vez)':'⛔ já vendido nesta vigência').' · rotativo do topo '.$inventarioTopo['topo-rotativo']['ocupadas'].' de 3 vagas ocupadas'.($inventarioTopo['topo-rotativo']['livres']>0?' ('.$inventarioTopo['topo-rotativo']['livres'].' livre'.($inventarioTopo['topo-rotativo']['livres']>1?'s':'').')':' — ⛔ lotado: o pacote não pode ser vendido prometendo essa vaga').'.<br>'
.'<span class="muted">O pacote consome uma das até 3 vagas do rotativo do topo enquanto estiver ativo e pago. A venda aguardando confirmação segura as vagas por <strong>72 horas</strong>; sem confirmação, a reserva expira e libera. Ao vencer sem renovação paga, sai dos vídeos, das divulgações e do rotativo.</span></div>'
.'<p class="muted">A venda fica registrada no teu nome como vendedor e o Maikon é avisado na hora. O pacote <strong>só entra no ar depois que ele confirmar o pagamento</strong> no painel.</p>'
.'</div>'
.'<div id="bloco-bom-dia" hidden>'
.'<div class="grid">'
.'<label>Nome do negócio patrocinador<input name="cliente_nome_bomdia" id="cliente-nome-bomdia" maxlength="120" placeholder="Ex.: Padaria do Bairro" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome-bomdia"></span></label>'
.'<label>Contato do patrocinador (WhatsApp ou e-mail)<input name="cliente_contato_bomdia" id="cliente-contato-bomdia" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato-bomdia"></span></label>'
.'</div>'
.'<div class="valores planos"><label><input type="radio" name="valor_bomdia" value="1000" checked><span>R$ 1.000,00 — pacote exclusivo do Bom Dia AMESC<small>30 dias · rodapé em todos os vídeos e divulgações do programa + página premium com áudio + banner no rotativo do topo · tua comissão de R$ 300,00</small></span></label></div>'
.'<div id="inventario-bom-dia" style="background:#faf7f2;border:1px solid #e8ddc8;border-radius:9px;padding:11px 14px;margin:10px 0;line-height:1.55">'
.'<strong>Vaga do pacote agora:</strong> '.($inventarioTopo['bomdia-pacote']['livres']>0?'✅ livre (um patrocinador por vez)':'⛔ já vendido nesta vigência').' · rotativo do topo '.$inventarioTopo['topo-rotativo']['ocupadas'].' de 3 vagas ocupadas'.($inventarioTopo['topo-rotativo']['livres']>0?' ('.$inventarioTopo['topo-rotativo']['livres'].' livre'.($inventarioTopo['topo-rotativo']['livres']>1?'s':'').')':' — ⛔ lotado: o pacote não pode ser vendido prometendo essa vaga').'.<br>'
.'<span class="muted">O pacote consome uma das até 3 vagas do rotativo do topo enquanto estiver ativo e pago. A venda aguardando confirmação segura as vagas por <strong>72 horas</strong>; sem confirmação, a reserva expira e libera. Ao vencer sem renovação paga, sai dos vídeos, das divulgações e do rotativo.</span></div>'
.'<p class="muted">A venda fica registrada no teu nome como vendedor e o Maikon é avisado na hora. O pacote <strong>só entra no ar depois que ele confirmar o pagamento</strong> no painel.</p>'
.'</div>'
.'<div id="bloco-esporte" hidden>'
.'<div class="grid">'
.'<label>Nome do negócio patrocinador<input name="cliente_nome_esporte" id="cliente-nome-esporte" maxlength="120" placeholder="Ex.: Loja de Esportes Sul" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome-esporte"></span></label>'
.'<label>Contato do patrocinador (WhatsApp ou e-mail)<input name="cliente_contato_esporte" id="cliente-contato-esporte" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato-esporte"></span></label>'
.'</div>'
.'<label style="margin-bottom:2px">Plano do Esporte / Jogos de hoje (preço fechado, só em dinheiro)</label>'
.'<div class="valores planos" role="radiogroup" aria-label="Patrocínio Esporte">'
.'<label><input type="radio" name="valor_esporte" value="200" checked><span>R$ 200,00<small>rodapé da seção Esporte + página simples · comissão de R$ 60,00</small></span></label>'
.'<label><input type="radio" name="valor_esporte" value="400"><span>R$ 400,00<small>banner na seção, rodapé + página premium com áudio · comissão de R$ 120,00</small></span></label>'
.'</div>'
.'<p class="muted">A venda fica registrada no teu nome como vendedor e o Maikon é avisado na hora. O patrocínio <strong>só entra no ar depois que ele confirmar o pagamento</strong> no painel.</p>'
.'</div>'
.'<div id="bloco-videos" hidden>'
.'<div class="grid">'
.'<label>Nome do negócio patrocinador<input name="cliente_nome_videos" id="cliente-nome-videos" maxlength="120" placeholder="Ex.: Oficina Central" autocomplete="off"><span class="erro-campo" id="erro-cliente-nome-videos"></span></label>'
.'<label>Contato do patrocinador (WhatsApp ou e-mail)<input name="cliente_contato_videos" id="cliente-contato-videos" maxlength="160" placeholder="Ex.: (48) 99999-0000" autocomplete="off"><span class="erro-campo" id="erro-cliente-contato-videos"></span></label>'
.'</div>'
.'<div class="valores planos"><label><input type="radio" name="valor_videos" value="300" checked><span>R$ 300,00 — patrocínio exclusivo Vídeos/TV AMESC<small>30 dias · rodapé nos vídeos da TV AMESC + página premium com áudio · tua comissão de R$ 90,00</small></span></label></div>'
.'<div id="inventario-videos" style="background:#faf7f2;border:1px solid #e8ddc8;border-radius:9px;padding:11px 14px;margin:10px 0;line-height:1.55">'
.'<strong>Vaga agora:</strong> '.($inventarioTopo['videos-premium']['livres']>0?'✅ livre (um patrocinador por vez)':'⛔ já vendido nesta vigência').'.<br>'
.'<span class="muted">A venda aguardando confirmação segura a vaga por <strong>72 horas</strong>; sem confirmação, a reserva expira e libera. Ao vencer sem renovação paga, sai dos vídeos e libera a vaga.</span></div>'
.'<p class="muted">A venda fica registrada no teu nome como vendedor e o Maikon é avisado na hora. O patrocínio <strong>só entra no ar depois que ele confirmar o pagamento</strong> no painel.</p>'
.'</div>';
echo '<div id="descricao-plano" aria-live="polite"></div>'
.'<div id="divisao-preview" aria-live="polite"></div>'
.'<p class="muted" id="texto-divisao" style="margin-top:0"></p>'
.'<div class="grid">'
.'<label>Início da vigência<input name="inicio" id="inicio" type="date" required value="'.$hoje.'"><span class="erro-campo" id="erro-inicio"></span></label>'
.'<label>Vencimento<input name="vencimento" id="vencimento" type="date" required value="'.$venc.'"><span class="erro-campo" id="erro-vencimento"></span></label>'
.'</div>'
.'<div class="acoes-form"><button type="button" id="btn-visualizar">👁 Visualizar</button>'
.'<button type="button" id="btn-gerar">🧾 Gerar recibo</button></div></form></section>';
echo rec_financeiro_html($rows,$admin);
echo '<section><h2>'.($admin?'Recibos gerados':'Meus recibos').'</h2>';
if(!$rows)echo '<p class="muted">Nenhum recibo gerado ainda.</p>';
else{
 echo '<div class="scroll"><table class="recibos"><thead><tr><th>Recibo</th>'.($admin?'<th>Colunista</th>':'').'<th>Patrocinador</th><th>Frente</th><th>Valor</th><th>Portal</th><th>Vencimento</th><th>Ações</th></tr></thead><tbody>';
 foreach($rows as $r){
  echo '<tr><td data-label="Recibo">'.rec_h($r['numero']??'').($admin&&empty($r['visto_admin'])?' <span class="novo">NOVO</span>':'').'<br><span class="muted">'.rec_data_br(gmdate('Y-m-d',(int)$r['emissao']-10800)).'</span></td>'
  .($admin?'<td data-label="Colunista">'.rec_h(rec_nome_publico((string)($r['author']??''),(string)$r['author_name'])).'</td>':'')
  .'<td data-label="Patrocinador">'.rec_h($r['patrocinador'])
  .($admin&&rec_frente($r)!=='coluna'&&!empty($r['cliente_contato'])?'<br><span class="muted">'.rec_h($r['cliente_contato']).'</span>':'')
  .($admin&&in_array(rec_frente($r),['brasil-mundo','horoscopo'],true)&&!empty($r['link_destino'])?'<br><span class="muted">Destino: <a href="'.rec_h($r['link_destino']).'" target="_blank" rel="noopener noreferrer">'.rec_h($r['link_destino']).'</a></span>':'')
  .'</td><td data-label="Frente">'.(['feed'=>'📣 Feed','brasil-mundo'=>'🌎 Brasil e Mundo','horoscopo'=>'🔮 Horóscopo','tempo'=>'🌦️ Tempo','topo'=>'🏆 Topo','resumo'=>'🎬 Resumo do Dia','bom-dia'=>'☀️ Bom Dia AMESC','esporte'=>'⚽ Esporte','videos'=>'📺 Vídeos/TV AMESC'][rec_frente($r)]??'📰 Coluna')
  .(rec_frente($r)!=='coluna'?'<br><span class="muted">'.(($r['status_publicacao']??'')==='liberado'?'✅ pagamento confirmado, anúncio liberado':(rec_reserva_expirada($r)?'⌛ reserva expirada (72h sem confirmação) — vaga liberada':'⏳ aguardando confirmação de pagamento'.(in_array(rec_frente($r),['topo','resumo','bom-dia','videos'],true)?' · reserva da vaga até '.(new DateTimeImmutable('@'.((int)$r['emissao']+72*3600)))->setTimezone(new DateTimeZone('America/Sao_Paulo'))->format('d/m/Y H:i'):''))).'</span>':'')
  .'</td><td data-label="Valor">'.rec_brl((int)$r['valor_centavos'])
  .(rec_comp($r)['permuta_centavos']>0?'<br><span class="muted">'.rec_h(rec_comp_texto($r)).'</span>':'').'</td><td data-label="Portal">'.rec_brl((int)$r['portal_centavos']).'</td>'
  .'<td data-label="Vencimento">'.rec_data_br((string)$r['vencimento']).'</td>'
  .'<td data-label="Ações"><a class="btn sec" href="/control-center/recibos.php?id='.rec_h($r['id']).'" target="_blank" rel="noopener">Visualizar</a> '
  .'<a class="btn sec" href="/control-center/recibos.php?id='.rec_h($r['id']).'&amp;print=1" target="_blank" rel="noopener">Imprimir</a> '
  .'<button type="button" class="btn sec rec-share-btn" data-id="'.rec_h($r['id']).'" style="background:#128c4b;color:#fff;border-color:#128c4b">↗ Compartilhar</button>'
  .($admin&&rec_frente($r)!=='coluna'&&($r['status_publicacao']??'')!=='liberado'?' <form method="post" style="display:inline" onsubmit="return confirm(\'Confirmar o pagamento e liberar o anúncio do recibo '.rec_h($r['numero']??'').' de '.rec_h($r['patrocinador']).'?\')"><input type="hidden" name="csrf" value="'.rec_h($csrf).'"><input type="hidden" name="action" value="liberar"><input type="hidden" name="id" value="'.rec_h($r['id']).'"><button type="submit" class="btn sec" style="background:#128c4b;color:#fff;border-color:#128c4b">✅ Confirmar pagamento e liberar</button></form>':'')
  .($admin?' <form method="post" style="display:inline" onsubmit="return confirm(\'Excluir (anular) o recibo '.rec_h($r['numero']??'').' de '.rec_h($r['patrocinador']).', '.rec_brl((int)$r['valor_centavos']).'? Ele sai da lista e das finanças na hora.\')"><input type="hidden" name="csrf" value="'.rec_h($csrf).'"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="'.rec_h($r['id']).'"><button type="submit" class="btn sec" style="background:#22262d;color:#fff;border-color:#22262d">🗑 Excluir</button></form>':'')
  .'</td></tr>';
 }
 echo '</tbody></table></div>';
}
echo '</section></main>'.rec_share_js($csrf)
.'<script src="/portal-recibos-form-20261218-1710.js?v=20261218-1710"></script></body></html>';
