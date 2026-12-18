<?php
declare(strict_types=1);
/* Página VENDAS do perfil do colunista (ordem do Maikon, 18/12/2026):
   kit comercial com produtos, preços e comissões aprovados, PDF para
   abrir/baixar/compartilhar e atalho para registrar a venda/gerar recibo.
   Mesma trava de acesso dos recibos: colunista vinculado ou admin. */
try{$base='/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';require $base.'/bootstrap.php';require $base.'/conta.php';headers_private();ls_session($cfg);define('LS_PRO_CONTEXT',true);require dirname(__DIR__).'/portal-profissional-lib.php';require dirname(__DIR__).'/portal-recibos-lib.php';$user=ls_current($cfg);$authors=$store->run(fn($s)=>$s['authors']);}catch(Throwable $e){http_response_code(503);exit('Área de vendas indisponível.');}
header("Content-Security-Policy: default-src 'none'; script-src 'self' 'unsafe-inline'; connect-src 'self'; style-src 'unsafe-inline'; img-src 'self' data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");
header('Cache-Control: no-store');
if(!$user){header('Location: /conta.php?action=login&next=%2Fcontrol-center%2Fvendas.php',true,303);exit;}
$admin=pro_admin($user);$author=pro_author($user,$authors);
if(!$admin&&$author===null){http_response_code(403);header('Content-Type: text/html; charset=utf-8');echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vendas · Portal LivreSom</title><style>body{font:16px system-ui;max-width:560px;margin:auto;padding:24px}a.btn,button{display:inline-block;background:#b10b19;color:#fff;padding:12px 18px;border:0;border-radius:8px;text-decoration:none;font-weight:700;font-size:16px;margin:6px 6px 0 0;cursor:pointer}</style><h1>Vendas é da área dos colunistas</h1><p>Você entrou como <strong>'.rec_h($user['email']??'').'</strong>, e essa conta não está vinculada a uma coluna do Portal.</p><p>Se você é colunista ou o administrador, saia e entre com a conta Google cadastrada no Portal.</p><form method="post" action="/conta.php?action=logout" style="display:inline"><input type="hidden" name="csrf" value="'.rec_h((string)$_SESSION['csrf']).'"><button type="submit">Sair e trocar de conta</button></form><a class="btn" href="/conta.php">Minha conta</a><a class="btn" href="/">Voltar ao Portal</a></html>';exit;}
$inventarioTopo=rec_inventario_global($base);
header('Content-Type: text/html; charset=utf-8');
echo '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vendas · Kit de Vendas — Portal LivreSom</title><style>'
.'body{font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;margin:0;background:#f5f5f5;color:#181818}'
.'main{max-width:860px;margin:auto;padding:20px 16px 48px}h1{font-size:27px;line-height:1.2;margin:6px 0 4px}'
.'.sub{opacity:.82;margin:0 0 16px}.nav{font-size:14.5px}.nav a{color:#9c1020;font-weight:700}'
.'.acoes{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}'
.'a.btn,button.btn{display:inline-flex;align-items:center;gap:8px;background:linear-gradient(180deg,#d61f30,#a30d1d);color:#fff;'
.'border:0;border-radius:12px;padding:14px 20px;font:inherit;font-weight:800;font-size:16px;text-decoration:none;cursor:pointer;'
.'box-shadow:0 6px 16px rgba(177,11,25,.28)}'
.'a.btn.sec,button.btn.sec{background:#fff;color:#9c1020;border:2px solid #b10b19;box-shadow:none}'
.'a.btn.verde{background:linear-gradient(180deg,#17a34a,#0c7a34);box-shadow:0 6px 16px rgba(12,122,52,.3)}'
.'.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:14px 0}'
.'.card{background:#fff;border:1px solid #e2e2e2;border-radius:14px;padding:16px 18px}'
.'.card.destaque{border:2px solid #b10b19}.card h2{font-size:17px;margin:0 0 6px}'
.'.preco{font-size:24px;font-weight:900;color:#9c1020}.card p{margin:6px 0}.comissao{font-weight:800;color:#0c7a34}'
.'.aviso{background:#fff7e8;border:1px solid #ecd9ae;border-radius:12px;padding:13px 16px;line-height:1.55}'
.'@media(max-width:560px){h1{font-size:23px}.acoes a.btn,.acoes button.btn{flex:1 1 100%;justify-content:center}}'
.'@media(prefers-color-scheme:dark){body{background:#0b0c0e;color:#f2f2f2}.card{background:#17181c;border-color:#333}'
.'.aviso{background:#241f16;border-color:#4a3f28}a.btn.sec,button.btn.sec{background:#17181c;color:#ff9da2}.nav a{color:#ff9da2}}'
.'</style></head><body><main>'
.'<p class="nav"><a href="/conta.php">Minha conta</a> · <a href="/control-center/recibos.php">Recibos</a> · <a href="/">Portal LivreSom</a></p>'
.'<h1>Kit de Vendas — Produtos, preços e comissões</h1>'
.'<p class="aviso">⭐ <strong>Patrocinador Fundador:</strong> Resumo do Dia, Bom Dia AMESC, Topo fixo e Topo rotativo estão com o preço atual <strong>travado por 6 meses</strong> para quem entrar agora — contados da confirmação do pagamento, renovações dentro do período mantêm o valor de entrada e o fundador tem <strong>prioridade de renovação</strong> antes de a vaga abrir para novos anunciantes quando os preços forem reajustados. Vagas escassas: confira a disponibilidade em cada card.</p>'
.'<p class="sub">Tudo que você pode vender no Portal LivreSom, com preço fechado e tua comissão. '
.'Mostre o PDF ao cliente, feche a venda e registre aqui: o recibo sai numerado, o Maikon é avisado na hora '
.'e o anúncio só entra no ar depois que ele confirmar o pagamento.</p>'
.'<div class="acoes">'
.'<a class="btn" href="/kit-de-vendas-portal-livresom.pdf" target="_blank" rel="noopener">📄 Abrir o kit em PDF</a>'
.'<a class="btn sec" href="/kit-de-vendas-portal-livresom.pdf" download="kit-de-vendas-portal-livresom.pdf">⬇️ Baixar o PDF</a>'
.'<button class="btn sec" type="button" id="compartilhar-kit">📲 Compartilhar o kit</button>'
.'<a class="btn verde" href="/control-center/recibos.php">🧾 Registrar venda / gerar recibo</a>'
.'</div>'
.'<div class="grade">'
.'<div class="card destaque"><h2>🎬 Pacote Resumo do Dia ⭐ Fundador</h2><div class="preco">R$ 1.000,00</div><p><strong>Exclusivo, um patrocinador por vez:</strong> banner de rodapé em <strong>todos os vídeos e divulgações do Resumo do Dia</strong>, em todos os canais, página premium com áudio e <strong>banner no rotativo do topo incluído</strong>.</p><p class="comissao">Tua comissão: R$ 300,00 (30%)</p><p>⭐ <strong>Patrocinador Fundador:</strong> preço travado por <strong>6 meses</strong> da confirmação do pagamento + prioridade de renovação.</p><p><strong>Vaga agora:</strong> '.($inventarioTopo['resumo-pacote']['livres']>0?'✅ livre':'⛔ vendida nesta vigência').' · rotativo do topo '.$inventarioTopo['topo-rotativo']['ocupadas'].' de 3 ocupadas.</p></div>'
.'<div class="card destaque"><h2>☀️ Pacote Bom Dia AMESC ⭐ Fundador</h2><div class="preco">R$ 1.000,00</div><p><strong>Exclusivo, um patrocinador por vez:</strong> banner de rodapé em <strong>todos os vídeos e divulgações do Bom Dia AMESC</strong>, em todos os canais, página premium com áudio e <strong>banner no rotativo do topo incluído</strong>.</p><p class="comissao">Tua comissão: R$ 300,00 (30%)</p><p>⭐ <strong>Patrocinador Fundador:</strong> preço travado por <strong>6 meses</strong> da confirmação do pagamento + prioridade de renovação.</p><p><strong>Vaga agora:</strong> '.($inventarioTopo['bomdia-pacote']['livres']>0?'✅ livre':'⛔ vendida nesta vigência').' · rotativo do topo '.$inventarioTopo['topo-rotativo']['ocupadas'].' de 3 ocupadas.</p></div>'
.'<div class="card"><h2>⚽ Esporte / Jogos de hoje</h2><div class="preco">R$ 200 / R$ 400</div><p>R$ 200 rodapé da seção + página simples · R$ 400 banner na seção, rodapé + página premium com áudio.</p><p class="comissao">Tua comissão: R$ 60 / R$ 120 (30%)</p></div>'
.'<div class="card"><h2>📺 Vídeos/TV AMESC</h2><div class="preco">R$ 300,00</div><p><strong>Exclusivo, um patrocinador por vez:</strong> banner de rodapé nos vídeos da TV AMESC + página premium com áudio.</p><p class="comissao">Tua comissão: R$ 90,00 (30%)</p><p><strong>Vaga agora:</strong> '.($inventarioTopo['videos-premium']['livres']>0?'✅ livre':'⛔ vendida nesta vigência').'</p></div>'
.'<div class="card"><h2>🌎 Brasil e Mundo</h2><div class="preco">R$ 70,00</div><p>Rodapé da seção, sem página — clique direto para o link do cliente.</p><p class="comissao">Tua comissão: R$ 21,00 (30%)</p></div>'
.'<div class="card"><h2>🔮 Horóscopo</h2><div class="preco">R$ 70 / R$ 100</div><p>R$ 70 só rodapé, sem página · R$ 100 rodapé + página simples.</p><p class="comissao">Tua comissão: R$ 21 / R$ 30 (30%)</p></div>'
.'<div class="card"><h2>🌦️ Tempo</h2><div class="preco">R$ 100,00</div><p>Rodapé da página do Tempo + página simples.</p><p class="comissao">Tua comissão: R$ 30,00 (30%)</p></div>'
.'<div class="card"><h2>📰 Patrocínio da tua coluna</h2><div class="preco">R$ 100 / R$ 200</div><p>R$ 100 rodapé + página simples · R$ 200 rodapé, banner + página premium com áudio.</p><p class="comissao">Tua parte: 70% (R$ 70 / R$ 140)</p></div>'
.'<div class="card"><h2>📣 Publicidade no feed</h2><div class="preco">R$ 200 / R$ 400</div><p>R$ 200 rodapé do feed + página simples · R$ 400 banner no feed, rodapé + página premium com áudio.</p><p class="comissao">Tua comissão: R$ 60 / R$ 120 (30%)</p></div>'
.'<div class="card destaque"><h2>🏆 Topo do Portal ⭐ Fundador</h2><div class="preco">R$ 800 / R$ 600</div>'
.'<p>Banner logo abaixo da matéria fixada da Alpha: <strong>fixo exclusivo R$ 800</strong> (um patrocinador por vez) ou '
.'<strong>rotativo R$ 600</strong> (até 3 alternando). Página premium com áudio nos dois.</p>'
.'<p class="comissao">Tua comissão: R$ 240 / R$ 180 (30%)</p>'
.'<p>⭐ <strong>Patrocinador Fundador:</strong> preço travado por <strong>6 meses</strong> da confirmação do pagamento + prioridade de renovação.</p>'
.'<p><strong>Vagas agora:</strong> fixo '.($inventarioTopo['topo-fixo']['livres']>0?'✅ livre':'⛔ ocupado').' · rotativo '
.$inventarioTopo['topo-rotativo']['ocupadas'].' de 3 ocupadas.</p></div>'
.'</div>'
.'<p class="aviso">Todos os produtos valem <strong>30 dias</strong>, preço fechado e só em dinheiro (na coluna, a permuta pode compor '
.'a tua parte de 70%). A venda aguardando confirmação de pagamento reserva a vaga (topo, Resumo do Dia, Bom Dia AMESC e Vídeos/TV AMESC) por <strong>72 horas</strong>; os pacotes Resumo e Bom Dia consomem uma das até 3 vagas do rotativo do topo enquanto ativos e pagos; '
.'vencida sem confirmação, a vaga libera. Ao vencer sem renovação paga, o anúncio sai sozinho do ar.</p>'
.'<div class="acoes"><a class="btn verde" href="/control-center/recibos.php">🧾 Registrar venda / gerar recibo</a>'
.'<a class="btn sec" href="/anuncie.html" target="_blank" rel="noopener">Ver a tabela pública no Anuncie</a></div>'
.'<script>(function(){var b=document.getElementById("compartilhar-kit");if(!b)return;'
.'var url="https://portal.livresom.com/kit-de-vendas-portal-livresom.pdf";'
.'b.addEventListener("click",function(){'
.'var texto="Kit de Vendas do Portal LivreSom — produtos e preços para anunciar: "+url;'
.'if(navigator.share){navigator.share({title:"Kit de Vendas — Portal LivreSom",text:texto,url:url}).catch(function(){});return;}'
.'window.open("https://wa.me/?text="+encodeURIComponent(texto),"_blank","noopener");});})();</script>'
.'</main></body></html>';
