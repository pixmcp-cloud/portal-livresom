<?php
declare(strict_types=1);
if(!defined('LS_PRO_CONTEXT')){http_response_code(404);exit;}
/* Recibos de patrocínio de coluna (ordem do Maikon, 18/12/2026).
   Modelo padrão aprovado: emitente Portal LivreSom / Maikon Cristian Machado,
   divisão 70% colunista / 30% Portal, vigência de 30 dias, renovação só com
   pagamento confirmado. Registros privados na mesma infraestrutura
   professional-v1 (pro_store), fora da pasta pública. */
function rec_h(mixed $v):string{return htmlspecialchars((string)$v,ENT_QUOTES,'UTF-8');}
/* Nome público do colunista: Jorge Pimentel, sem "Luis" (regra do Portal).
   A configuração privada traz o nome completo; recibo, lista, gráfico e
   pop-up mostram só o nome público. */
function rec_nome_publico(string $author,string $name):string{
 return $author==='pimentel'?'Jorge Pimentel':$name;
}
function rec_normalizar(array $r):array{
 if(isset($r['author_name']))$r['author_name']=rec_nome_publico((string)($r['author']??''),(string)$r['author_name']);
 return $r;
}
function rec_cancelado(array $r):bool{return !empty($r['cancelado']);}
/* Limpeza auditável dos recibos fantasma REC-2026-0001 e REC-2026-0002
   (18/12/2026): o Maikon só visualizou a prévia e o sistema registrou os
   dois sem ordem dele. Cancela só registros que batem exatamente com os
   fantasma conhecidos; nenhum recibo legítimo é tocado. O registro fica
   guardado com cancelado/motivo, fora de lista, gráfico e pop-up. */
function rec_limpar_fantasmas(array &$s):bool{
 $mudou=false;
 foreach($s as $id=>$r){
  if(!is_array($r)||rec_cancelado($r))continue;
  $fantasma=in_array((string)($r['numero']??''),['REC-2026-0001','REC-2026-0002'],true)
   &&($r['author']??'')==='pimentel'
   &&($r['patrocinador']??'')==='Patrola Lanches'
   &&(int)($r['valor_centavos']??0)===20000
   &&(string)($r['inicio']??'')==='2026-12-18'
   &&(string)($r['vencimento']??'')==='2027-01-17'
   &&gmdate('Y-m-d',(int)($r['emissao']??0)-10800)==='2026-12-18';
  if(!$fantasma)continue;
  $s[$id]['cancelado']=true;
  $s[$id]['cancelado_em']=time();
  $s[$id]['cancelado_motivo']='Recibo fantasma: gerado sem ordem do Maikon ao visualizar a prévia (18/12/2026). Limpeza registrada no Log Mestre.';
  $s[$id]['visto_admin']=true;
  $mudou=true;
 }
 return $mudou;
}
/* Acesso ao registro sempre passando pela limpeza dos fantasma e gravando
   se ela cancelar algo. */
function rec_store(string $base,callable $fn):mixed{
 return pro_store($base,'recibos-patrocinio',function(&$s)use($fn){
  rec_limpar_fantasmas($s);
  return $fn($s);
 },true);
}
function rec_limpeza_fantasmas(string $base):void{
 try{rec_store($base,fn($s)=>null);}catch(Throwable $e){}
}
function rec_brl(int $centavos):string{return 'R$ '.number_format($centavos/100,2,',','.');}
function rec_extenso(int $centavos):string{
 $u=['','um','dois','três','quatro','cinco','seis','sete','oito','nove','dez','onze','doze','treze','catorze','quinze','dezesseis','dezessete','dezoito','dezenove'];
 $d=['','','vinte','trinta','quarenta','cinquenta','sessenta','setenta','oitenta','noventa'];
 $c=['','cento','duzentos','trezentos','quatrocentos','quinhentos','seiscentos','setecentos','oitocentos','novecentos'];
 $grupo=function(int $n)use($u,$d,$c):string{
  if($n===100)return 'cem';
  $p=[];$cen=intdiv($n,100);$r=$n%100;
  if($cen)$p[]=$c[$cen];
  if($r){if($r<20)$p[]=$u[$r];else{$p[]=$d[intdiv($r,10)];if($r%10)$p[]=$u[$r%10];}}
  return implode(' e ',$p);
 };
 $reais=intdiv($centavos,100);$cent=$centavos%100;$partes=[];
 if($reais>0){
  $milhoes=intdiv($reais,1000000);$mil=intdiv($reais%1000000,1000);$resto=$reais%1000;
  if($milhoes)$partes[]=$grupo($milhoes).($milhoes===1?' milhão':' milhões');
  if($mil)$partes[]=($mil===1?'mil':$grupo($mil).' mil');
  if($resto)$partes[]=$grupo($resto);
  $txt=implode($resto&&$resto<100||($resto&&$resto%100===0)?' e ':', ',$partes);
  $txt.=$reais===1?' real':' reais';
 }else $txt='';
 if($cent>0){$ct=$grupo($cent).($cent===1?' centavo':' centavos');$txt=$txt===''?$ct:$txt.' e '.$ct;}
 return $txt===''?'zero reais':$txt;
}
function rec_parse_valor(string $v):int{
 $v=trim(str_replace(['R$',' '],'',$v));
 pro_need($v!==''&&preg_match('/^\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?$|^\d+(?:[.,]\d{1,2})?$/D',$v)===1,'Informe o valor do patrocínio, ex.: 200,00.');
 if(str_contains($v,',')){$v=str_replace('.','',$v);$v=str_replace(',','.',$v);}
 $centavos=(int)round(((float)$v)*100);
 pro_need($centavos>=100&&$centavos<=100000000,'Valor fora do limite permitido (R$ 1,00 a R$ 1.000.000,00).');
 return $centavos;
}
function rec_data(string $v,string $campo):string{
 $dt=DateTimeImmutable::createFromFormat('!Y-m-d',$v,new DateTimeZone('America/Sao_Paulo'));
 pro_need($dt!==false&&$dt->format('Y-m-d')===$v,'Data inválida: '.$campo.'.');
 return $v;
}
function rec_data_br(string $v):string{
 $dt=DateTimeImmutable::createFromFormat('!Y-m-d',$v,new DateTimeZone('America/Sao_Paulo'));
 return $dt===false?$v:$dt->format('d/m/Y');
}
function rec_pagina(string $v):string{
 $v=trim($v);if($v==='')return '';
 if(str_starts_with($v,'https://portal.livresom.com/'))$v=substr($v,strlen('https://portal.livresom.com'));
 pro_need(preg_match('~^/patrocinador/[a-z0-9][a-z0-9-]*\.html$~D',$v)===1,'Página do patrocinador inválida. Use o endereço da página dele no Portal, ex.: /patrocinador/nome.html.');
 return $v;
}

/* Clientes/patrocinadores ATIVOS já publicados na coluna do colunista
   (ordem do Maikon, 18/12/2026): vêm da publicidade vigente cadastrada no
   publicidade.json (patrocinador_coluna = slug do colunista, ativo e dentro
   da validade). O recibo escolhe um cliente dessa lista — sem campo manual
   de patrocinador nem de página; a página entra sozinha do cadastro. */
function rec_slug_coluna(string $author):string{return $author==='maikon-cristian'?'maikon':$author;}
function rec_clientes_ativos(string $author):array{
 $arquivo=__DIR__.'/publicidade.json';
 try{$d=json_decode((string)@file_get_contents($arquivo),true,512,JSON_THROW_ON_ERROR);}catch(Throwable $e){return [];}
 $anuncios=is_array($d['anuncios']??null)?$d['anuncios']:[];
 $slug=rec_slug_coluna($author);$agora=time();$clientes=[];
 foreach($anuncios as $a){
  if(!is_array($a)||rec_slug_coluna((string)($a['patrocinador_coluna']??''))!==$slug)continue;
  if(($a['ativo']??true)===false)continue;
  $de=isset($a['validade_de'])?strtotime((string)$a['validade_de']):false;
  $ate=isset($a['validade_ate'])?strtotime((string)$a['validade_ate']):false;
  if($de!==false&&$agora<$de)continue;
  if($ate!==false&&$agora>$ate)continue;
  $href=(string)($a['href']??'');
  $clientes[]=[
   'id'=>(string)($a['id']??''),
   'nome'=>(string)($a['titulo']??''),
   'pagina'=>preg_match('~^/patrocinador/[a-z0-9][a-z0-9-]*\.html$~D',$href)===1?$href:'',
   'validade_ate'=>$ate!==false?gmdate('Y-m-d',$ate-10800):'',
  ];
 }
 return array_values(array_filter($clientes,fn($c)=>$c['id']!==''&&$c['nome']!==''));
}
/* Composição do pagamento (ordens do Maikon, 18/12/2026): % em dinheiro e
   % em permuta somando sempre 100% (ex.: 50% dinheiro / 50% permuta), mas
   calculados FORA dos 30% do Portal — a parte do Portal é SEMPRE em
   dinheiro; a permuta sai só dos 70% do colunista. Ex.: recibo de R$ 200
   com 50% de permuta = Portal R$ 60 em dinheiro + colunista R$ 140
   divididos em R$ 70 em dinheiro e R$ 70 em permuta. */
function rec_composicao(array $in,int $valor,int $portal):array{
 /* Só o % em dinheiro é digitável (ordem do Maikon, 18/12/2026 15:53):
    a permuta é DERIVADA (100 − dinheiro) e nunca vem do formulário —
    qualquer pct_permuta enviado é ignorado aqui. */
 $pctDinheiro=$in['pct_dinheiro']??100;
 pro_need(is_numeric($pctDinheiro)&&(int)$pctDinheiro==(float)$pctDinheiro,'Percentual em dinheiro inválido.');
 $pctDinheiro=(int)$pctDinheiro;
 pro_need($pctDinheiro>=0&&$pctDinheiro<=100,'O percentual em dinheiro vai de 0% a 100%.');
 $pctPermuta=100-$pctDinheiro;
 $colunista=$valor-$portal;
 $permuta=(int)round($colunista*$pctPermuta/100);
 return ['dinheiro_centavos'=>$valor-$permuta,'permuta_centavos'=>$permuta,
  'colunista_dinheiro_centavos'=>$colunista-$permuta,'colunista_permuta_centavos'=>$permuta,
  'pct_dinheiro'=>$pctDinheiro,'pct_permuta'=>$pctPermuta];
}
function rec_comp(array $r):array{
 $valor=(int)($r['valor_centavos']??0);
 $permuta=(int)($r['permuta_centavos']??0);
 $dinheiro=isset($r['dinheiro_centavos'])?(int)$r['dinheiro_centavos']:$valor-$permuta;
 return ['dinheiro_centavos'=>$dinheiro,'permuta_centavos'=>$permuta,
  'colunista_dinheiro_centavos'=>isset($r['colunista_dinheiro_centavos'])?(int)$r['colunista_dinheiro_centavos']:(int)($r['colunista_centavos']??0)-$permuta,
  'colunista_permuta_centavos'=>$permuta,
  'pct_dinheiro'=>(int)($r['pct_dinheiro']??($permuta>0?100-(int)($r['pct_permuta']??0):100)),
  'pct_permuta'=>(int)($r['pct_permuta']??0)];
}
function rec_comp_texto(array $r):string{
 $c=rec_comp($r);
 if($c['permuta_centavos']<=0)return '';
 /* Texto do recibo do cliente: composição do pagamento SEM a descrição
    da divisão 30%/70% (ordem do Maikon, 18/12/2026 15:59 — a divisão só
    aparece na tela de preenchimento e nos controles internos). */
 return rec_brl($c['dinheiro_centavos']).' em dinheiro e '.rec_brl($c['permuta_centavos']).' em permuta';
}
/* Planos do patrocínio de coluna (padrão comercial vigente, ordem do
   Maikon, 18/12/2026 16:14): R$ 100,00 = patrocínio de rodapé + página
   simples; R$ 200,00 = patrocínio de rodapé, banner + página premium.
   No valor personalizado, quem gera escolhe o plano. A descrição muda
   automática no formulário, na prévia, no recibo, no PDF e no
   compartilhado, sem prometer o que o plano não entrega. */
function rec_planos():array{
 return [
  'simples'=>['titulo'=>'Patrocínio de rodapé + página simples'],
  'premium'=>['titulo'=>'Patrocínio de rodapé, banner + página premium'],
  'feed-simples'=>['titulo'=>'Publicidade no feed — rodapé + página simples'],
  'feed-premium'=>['titulo'=>'Publicidade no feed — banner, rodapé + página premium'],
  'bm-rodape'=>['titulo'=>'Patrocínio Brasil e Mundo — rodapé da seção'],
  'horoscopo-rodape'=>['titulo'=>'Patrocínio Horóscopo — rodapé da seção, sem página'],
  'horoscopo-simples'=>['titulo'=>'Patrocínio Horóscopo — rodapé + página simples'],
  'tempo-simples'=>['titulo'=>'Patrocínio Tempo — rodapé + página simples'],
  'topo-fixo'=>['titulo'=>'Banner fixo exclusivo do topo + página premium'],
  'topo-rotativo'=>['titulo'=>'Banner rotativo do topo + página premium'],
  'resumo-pacote'=>['titulo'=>'Pacote Resumo do Dia — rodapé nos vídeos e divulgações + página premium + banner rotativo do topo'],
  'bomdia-pacote'=>['titulo'=>'Pacote Bom Dia AMESC — rodapé nos vídeos e divulgações + página premium + banner rotativo do topo'],
  'esporte-simples'=>['titulo'=>'Patrocínio Esporte — rodapé da seção + página simples'],
  'esporte-premium'=>['titulo'=>'Patrocínio Esporte — banner na seção, rodapé + página premium'],
  'videos-premium'=>['titulo'=>'Patrocínio Vídeos/TV AMESC — rodapé nos vídeos + página premium'],
 ];
}
/* Frente da venda: 'coluna' (patrocínio da coluna do colunista, 70% dele /
   30% Portal) ou 'feed' (publicidade no feed do Portal vendida pelo
   colunista, 70% Portal / 30% de comissão dele — ordem do Maikon,
   18/12/2026 16:18). Recibo antigo sem frente é patrocínio de coluna. */
function rec_frente(array $r):string{$f=(string)($r['frente']??'coluna');return in_array($f,['feed','brasil-mundo','horoscopo','tempo','topo','resumo','bom-dia','esporte','videos'],true)?$f:'coluna';}
/* Rótulos das frentes para recibo, lista, pop-up e compartilhamento. */
function rec_frente_rotulo(string $frente):string{
 return ['coluna'=>'Coluna','feed'=>'Feed','brasil-mundo'=>'Brasil e Mundo','horoscopo'=>'Horóscopo','tempo'=>'Tempo','topo'=>'Topo','resumo'=>'Resumo do Dia','bom-dia'=>'Bom Dia AMESC','esporte'=>'Esporte','videos'=>'Vídeos/TV AMESC'][$frente]??'Coluna';
}
function rec_titulo_recibo(string $frente):string{
 return ['feed'=>'Recibo de publicidade','brasil-mundo'=>'Recibo de patrocínio Brasil e Mundo','horoscopo'=>'Recibo de patrocínio Horóscopo','tempo'=>'Recibo de patrocínio Tempo','topo'=>'Recibo de banner do topo','resumo'=>'Recibo do pacote Resumo do Dia','bom-dia'=>'Recibo do pacote Bom Dia AMESC','esporte'=>'Recibo de patrocínio Esporte','videos'=>'Recibo de patrocínio Vídeos/TV AMESC'][$frente]??'Recibo de patrocínio';
}
function rec_plano_titulo(string $plano):string{
 return rec_planos()[$plano]['titulo']??rec_planos()['premium']['titulo'];
}
/* PATROCINADOR FUNDADOR (decisão do Maikon, 18/12/2026 16:59): os preços
   atuais ficam segurados e os produtos premium escassos — Resumo do Dia,
   Bom Dia AMESC, Topo fixo exclusivo e Topo rotativo — são vendidos como
   Patrocinador Fundador: preço de entrada travado por 6 MESES contados da
   confirmação do pagamento (renovações dentro do período mantêm o valor
   de entrada) e prioridade de renovação antes de abrir a vaga para novos
   anunciantes quando os preços forem reajustados. Revisão dos preços
   premium condicionada à leitura de audiência do GA4 e ao crescimento do
   Instagram. Nenhum preço muda agora. */
function rec_fundador_plano(string $plano):bool{
 return in_array($plano,['resumo-pacote','bomdia-pacote','topo-fixo','topo-rotativo'],true);
}
function rec_fundador_texto():string{
 return ' Condição de Patrocinador Fundador: quem entra agora garante este preço '
 .'travado por 6 meses contados da confirmação do pagamento — as renovações dentro '
 .'desse período mantêm o valor de entrada — com prioridade de renovação antes da '
 .'abertura da vaga para novos anunciantes quando os preços forem reajustados.';
}
function rec_descricao_plano(string $plano,string $authorName,string $pagina):string{
 if($plano==='simples'){
  $txt='Patrocínio de rodapé na coluna do colunista '.$authorName.' no Portal LivreSom, '
  .'sinalizado como patrocínio e separado do texto de opinião: nome do patrocinador no rodapé '
  .'das páginas da coluna, clicando para a página simples do patrocinador no Portal, '
  .'com as informações do negócio e botão de contato.';
  if($pagina!=='')$txt.=' Página simples do patrocinador: portal.livresom.com'.$pagina.'.';
  return $txt;
 }
 $txt='Patrocínio de rodapé e banner na coluna do colunista '.$authorName.' no Portal LivreSom, '
 .'sinalizado como patrocínio e separado do texto de opinião: banner fixo no rodapé das páginas '
 .'da coluna, rodapé alternando, página premium exclusiva do patrocinador com botão de '
 .'pedidos/contato e áudio da propaganda.';
 if($pagina!=='')$txt.=' Página premium do patrocinador: portal.livresom.com'.$pagina.'.';
 return $txt;
}
/* Planos da publicidade no FEED vendidos pelo colunista (padrão comercial
   vigente, ordem do Maikon, 18/12/2026 16:18): R$ 200,00 = rodapé do feed
   + página simples do anunciante; R$ 400,00 = banner no feed + rodapé +
   página premium. Preço fechado, sem desconto por conta do colunista, só
   em dinheiro. O anúncio só entra no ar com pagamento confirmado pelo
   Maikon — a venda registrada não publica sozinha. */
function rec_descricao_feed(string $plano):string{
 if($plano==='feed-simples'){
  return 'Publicidade no feed do Portal LivreSom, sinalizada como publicidade e separada '
  .'do conteúdo jornalístico: nome do anunciante no rodapé do feed, clicando para a página '
  .'simples do anunciante no Portal, com as informações do negócio e botão de contato. '
  .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
 }
 return 'Publicidade no feed do Portal LivreSom, sinalizada como publicidade e separada '
 .'do conteúdo jornalístico: banner no feed e nome do anunciante no rodapé, clicando para '
 .'a página premium exclusiva do anunciante no Portal, com as informações do negócio, '
 .'botão de pedidos/contato e áudio da propaganda. '
 .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
}
/* Patrocínio BRASIL E MUNDO (produto de entrada, ordem do Maikon,
   18/12/2026 16:20): R$ 70,00 por 30 dias, SÓ rodapé da seção Brasil e
   Mundo — sem página simples/premium, sem banner, sem áudio. Colunista
   vende com a mesma comissão de 30% (R$ 21,00 dele, R$ 49,00 do Portal),
   só em dinheiro, e o anúncio só entra no ar com pagamento confirmado
   pelo Maikon. */
function rec_descricao_bm(string $linkDestino=''):string{
 $txt='Patrocínio da seção Brasil e Mundo do Portal LivreSom, sinalizado como patrocínio '
 .'e separado do conteúdo jornalístico: nome do patrocinador no rodapé da seção Brasil e '
 .'Mundo durante a vigência contratada, sem página do patrocinador no Portal — ao clicar '
 .'no rodapé, o leitor vai direto para o link escolhido pelo patrocinador';
 if($linkDestino!=='')$txt.=' ('.$linkDestino.')';
 $txt.='. A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
 return $txt;
}
/* Patrocínio HORÓSCOPO (ordem do Maikon, 18/12/2026 16:23): duas opções
   por 30 dias, colunista vende com 30% de comissão — R$ 70,00 SÓ rodapé da
   seção Horóscopo, sem página, clique direto para o link escolhido pelo
   cliente (R$ 21,00 dele, R$ 49,00 do Portal); R$ 100,00 rodapé + página
   simples do patrocinador (R$ 30,00 dele, R$ 70,00 do Portal). Só em
   dinheiro, e só entra no ar com pagamento confirmado pelo Maikon. */
function rec_descricao_horoscopo(string $plano,string $linkDestino=''):string{
 if($plano==='horoscopo-simples'){
  return 'Patrocínio da seção Horóscopo do Portal LivreSom, sinalizado como patrocínio '
  .'e separado do conteúdo editorial: nome do patrocinador no rodapé da seção Horóscopo, '
  .'que o leitor consulta todo dia, clicando para a página simples do patrocinador no '
  .'Portal, com as informações do negócio e botão de contato. '
  .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
 }
 $txt='Patrocínio da seção Horóscopo do Portal LivreSom, sinalizado como patrocínio '
 .'e separado do conteúdo editorial: nome do patrocinador no rodapé da seção Horóscopo, '
 .'que o leitor consulta todo dia, durante a vigência contratada, sem página do '
 .'patrocinador no Portal — ao clicar no rodapé, o leitor vai direto para o link '
 .'escolhido pelo patrocinador';
 if($linkDestino!=='')$txt.=' ('.$linkDestino.')';
 $txt.='. A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
 return $txt;
}
/* Patrocínio TEMPO (ordem do Maikon, 18/12/2026 16:24): opção única de
   R$ 100,00 por 30 dias — rodapé da página do Tempo + página simples do
   patrocinador. Colunista vende com 30% de comissão (R$ 30,00 dele,
   R$ 70,00 do Portal), só em dinheiro, e só entra no ar com pagamento
   confirmado pelo Maikon. Copy sem usar nome de fonte da previsão como
   endosso do anunciante. */
function rec_descricao_tempo():string{
 return 'Patrocínio da página do Tempo do Portal LivreSom, sinalizado como patrocínio '
 .'e separado do conteúdo editorial: nome do patrocinador no rodapé da página do Tempo, '
 .'que o leitor consulta todo dia para se programar, clicando para a página simples do '
 .'patrocinador no Portal, com as informações do negócio e botão de contato. '
 .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
}
/* BANNERS DO TOPO (ordem do Maikon, 18/12/2026 16:30): dois espaços
   logo ABAIXO da matéria fixada da Telemensagem Alpha — nunca acima dela,
   nunca no lugar dela. Fixo exclusivo R$ 800,00 (um patrocinador por vez,
   sem alternar) e rotativo R$ 600,00 (até 3 patrocinadores alternando no
   segundo espaço), 30 dias, página premium com áudio inclusa nos dois.
   Colunista vende com 30% de comissão (fixo: R$ 240,00 dele, R$ 560,00 do
   Portal; rotativo: R$ 180,00 dele, R$ 420,00 do Portal), só em dinheiro,
   e só entra no ar com pagamento confirmado pelo Maikon. Ao vencer sem
   renovação paga confirmada, o banner sai sozinho do ar (validade no
   publicidade.json) e a vaga libera. */
function rec_descricao_topo(string $plano):string{
 if($plano==='topo-fixo'){
  return 'Banner fixo exclusivo no topo do feed do Portal LivreSom, logo abaixo da matéria '
  .'fixada, sinalizado como publicidade e separado do conteúdo jornalístico: um único '
  .'patrocinador no espaço durante toda a vigência, sem alternar com outros anunciantes, '
  .'clicando para a página premium exclusiva do patrocinador no Portal, com as informações '
  .'do negócio, botão de pedidos/contato e áudio da propaganda. '
  .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.'
  .rec_fundador_texto();
 }
 return 'Banner rotativo no topo do feed do Portal LivreSom, logo abaixo da matéria fixada, '
 .'sinalizado como publicidade e separado do conteúdo jornalístico: espaço compartilhado '
 .'com no máximo três patrocinadores alternando durante a vigência, clicando para a página '
 .'premium exclusiva do patrocinador no Portal, com as informações do negócio, botão de '
 .'pedidos/contato e áudio da propaganda. '
 .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.'
 .rec_fundador_texto();
}
/* PACOTES RESUMO DO DIA e BOM DIA AMESC (ordens do Maikon, 18/12/2026
   16:42 e 16:43): pacote único EXCLUSIVO de R$ 1.000,00 por 30 dias, um
   patrocinador por vez em cada programa — banner de rodapé em todos os
   vídeos do programa em todos os canais/setores onde ele é publicado,
   presença sinalizada como publicidade em todas as divulgações do
   programa, página premium do patrocinador com áudio e banner no
   rotativo do topo incluído (consome uma das até 3 vagas do rotativo
   enquanto o pacote estiver ativo e pago). Colunista vende com 30% de
   comissão (R$ 300,00 dele, R$ 700,00 do Portal), preço fechado, só em
   dinheiro, e só entra no ar com pagamento confirmado pelo Maikon. Ao
   vencer sem renovação paga, sai dos vídeos, das divulgações e do
   rotativo e libera as vagas. Sem patrocinador vendido, o programa
   segue limpo, sem espaço vazio nem anúncio inventado. */
function rec_descricao_pacote(string $frente):string{
 $programa=$frente==='bom-dia'?'Bom Dia AMESC':'Resumo do Dia';
 return 'Pacote exclusivo de patrocínio do '.$programa.' do Portal LivreSom, sinalizado '
 .'como publicidade e separado do conteúdo jornalístico: banner de rodapé em todos os '
 .'vídeos do '.$programa.' durante a vigência contratada, em todos os canais e setores '
 .'onde o programa é publicado, presença nas divulgações do programa, página premium '
 .'exclusiva do patrocinador no Portal, com as informações do negócio, botão de '
 .'pedidos/contato e áudio da propaganda, e banner no espaço rotativo do topo do feed, '
 .'logo abaixo da matéria fixada, compartilhado com no máximo três patrocinadores '
 .'alternando. Um único patrocinador do pacote por vez durante a vigência. '
 .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.'
 .rec_fundador_texto();
}
/* ESPORTE / Jogos de hoje (ordem do Maikon, 18/12/2026 16:44): R$ 200,00
   rodapé da seção + página simples (comissão de R$ 60,00, Portal
   R$ 140,00) e R$ 400,00 banner na seção, rodapé + página premium com
   áudio (comissão de R$ 120,00, Portal R$ 280,00), 30 dias, só em
   dinheiro, e só entra no ar com pagamento confirmado pelo Maikon. */
function rec_descricao_esporte(string $plano):string{
 if($plano==='esporte-simples'){
  return 'Patrocínio da seção Esporte do Portal LivreSom, sinalizado como patrocínio '
  .'e separado do conteúdo jornalístico: nome do patrocinador no rodapé da seção '
  .'Esporte, junto aos jogos do dia, clicando para a página simples do patrocinador '
  .'no Portal, com as informações do negócio e botão de contato. '
  .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
 }
 return 'Patrocínio da seção Esporte do Portal LivreSom, sinalizado como patrocínio '
 .'e separado do conteúdo jornalístico: banner na seção Esporte, junto aos jogos do '
 .'dia, e nome do patrocinador no rodapé da seção, clicando para a página premium '
 .'exclusiva do patrocinador no Portal, com as informações do negócio, botão de '
 .'pedidos/contato e áudio da propaganda. '
 .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
}
/* VÍDEOS / TV AMESC (ordem do Maikon, 18/12/2026 16:44, valor corrigido
   no mesmo dia): R$ 300,00 EXCLUSIVO por 30 dias, um patrocinador por
   vez — rodapé nos vídeos da seção TV AMESC + página premium com áudio.
   Comissão de 30% do colunista (R$ 90,00 dele, R$ 210,00 do Portal), só
   em dinheiro, e só entra no ar com pagamento confirmado pelo Maikon. */
function rec_descricao_videos():string{
 return 'Patrocínio exclusivo da seção Vídeos/TV AMESC do Portal LivreSom, sinalizado '
 .'como publicidade e separado do conteúdo jornalístico: banner de rodapé nos vídeos '
 .'da TV AMESC durante a vigência contratada e página premium exclusiva do '
 .'patrocinador no Portal, com as informações do negócio, botão de pedidos/contato e '
 .'áudio da propaganda. Um único patrocinador por vez durante a vigência. '
 .'A veiculação começa após a confirmação do pagamento pelo Portal LivreSom.';
}
/* Inventário do topo com trava real: fixo = 1 vaga, rotativo = 3 vagas,
   contando só vendas com vigência sobreposta que ocupam vaga de verdade —
   pagamento confirmado (liberado) ou aguardando confirmação dentro da
   reserva de 72 horas da emissão. Reserva vencida sem confirmação NÃO
   bloqueia o inventário: a vaga libera sozinha e o Maikon vê "reserva
   expirada" no painel; confirmar depois só libera se ainda houver vaga. */
/* Capacidade por plano com vaga real: topo fixo 1, topo rotativo 3,
   pacote Resumo do Dia 1 (exclusivo), pacote Bom Dia AMESC 1
   (exclusivo) e Vídeos/TV AMESC 1 (exclusivo). Os pacotes Resumo e Bom
   Dia consomem uma vaga do rotativo do topo enquanto ativos/pagos (ou
   reservados), então a contagem do rotativo inclui os pacotes — e a
   venda de um pacote exige vaga livre no rotativo. */
function rec_capacidade_plano(string $plano):int{
 return ['topo-fixo'=>1,'topo-rotativo'=>3,'resumo-pacote'=>1,'bomdia-pacote'=>1,'videos-premium'=>1][$plano]??0;
}
function rec_topo_capacidade(string $plano):int{return rec_capacidade_plano($plano);}
/* Reserva de 72h vale para toda frente com vaga exclusiva/limitada:
   topo, Resumo, Bom Dia AMESC e Vídeos/TV AMESC. */
function rec_reserva_expirada(array $r):bool{
 return in_array(rec_frente($r),['topo','resumo','bom-dia','videos'],true)
  &&($r['status_publicacao']??'')!=='liberado'
  &&time()>(int)($r['emissao']??0)+72*3600;
}
function rec_topo_reserva_expirada(array $r):bool{return rec_reserva_expirada($r);}
function rec_ocupadas(array $s,string $plano,string $inicio,string $vencimento,?string $excetoId=null):int{
 $n=0;
 foreach($s as $r){
  if(!is_array($r)||rec_cancelado($r))continue;
  $planoR=(string)($r['plano']??'');
  $conta=$planoR===$plano
   ||($plano==='topo-rotativo'&&in_array($planoR,['resumo-pacote','bomdia-pacote'],true));
  if(!$conta)continue;
  if($excetoId!==null&&($r['id']??'')===$excetoId)continue;
  if(rec_reserva_expirada($r))continue;
  if((string)($r['inicio']??'')<=$vencimento&&(string)($r['vencimento']??'')>=$inicio)$n++;
 }
 return $n;
}
function rec_topo_ocupadas(array $s,string $plano,string $inicio,string $vencimento,?string $excetoId=null):int{
 return rec_ocupadas($s,$plano,$inicio,$vencimento,$excetoId);
}
/* Trava de vagas de uma venda (criação e liberação): plano exclusivo
   ocupado não vende outro na mesma vigência; pacote Resumo/Bom Dia
   também exige vaga livre no rotativo do topo (se o rotativo estiver
   lotado com 3 pagantes, o pacote não é vendido prometendo a vaga). */
function rec_checar_vagas(array $s,array $recibo,?string $excetoId=null):void{
 $plano=(string)($recibo['plano']??'');
 $cap=rec_capacidade_plano($plano);
 if($cap>0){
  $ocupadas=rec_ocupadas($s,$plano,(string)$recibo['inicio'],(string)$recibo['vencimento'],$excetoId);
  $rotulo=['topo-fixo'=>'O banner fixo exclusivo do topo já está ocupado nesta vigência. Escolha outra data ou o banner rotativo.',
   'topo-rotativo'=>'O banner rotativo do topo está lotado nesta vigência (3 patrocinadores, contando os pacotes Resumo do Dia e Bom Dia AMESC). Escolha outra data.',
   'resumo-pacote'=>'O pacote Resumo do Dia é exclusivo e já está vendido nesta vigência. Escolha outra data.',
   'bomdia-pacote'=>'O pacote Bom Dia AMESC é exclusivo e já está vendido nesta vigência. Escolha outra data.',
   'videos-premium'=>'O patrocínio Vídeos/TV AMESC é exclusivo e já está vendido nesta vigência. Escolha outra data.'][$plano]
   ??'Sem vaga nesta vigência. Escolha outra data.';
  pro_need($ocupadas<$cap,$rotulo);
 }
 if(in_array(rec_frente($recibo),['resumo','bom-dia'],true)){
  $ocupadasRot=rec_ocupadas($s,'topo-rotativo',(string)$recibo['inicio'],(string)$recibo['vencimento'],$excetoId);
  pro_need($ocupadasRot<3,'O banner rotativo do topo incluído no pacote está lotado nesta vigência (3 patrocinadores). O pacote não pode ser vendido prometendo essa vaga — escolha outra data.');
 }
}
function rec_inventario(array $rows):array{
 $hoje=(new DateTimeImmutable('now',new DateTimeZone('America/Sao_Paulo')))->format('Y-m-d');
 $fim=(new DateTimeImmutable('now',new DateTimeZone('America/Sao_Paulo')))->modify('+30 days')->format('Y-m-d');
 $out=[];
 foreach(['topo-fixo','topo-rotativo','resumo-pacote','bomdia-pacote','videos-premium'] as $plano){
  $ocupadas=rec_ocupadas($rows,$plano,$hoje,$fim);
  $cap=rec_capacidade_plano($plano);
  $out[$plano]=['capacidade'=>$cap,'ocupadas'=>$ocupadas,'livres'=>max(0,$cap-$ocupadas)];
 }
 return $out;
}
function rec_topo_inventario(array $rows):array{return rec_inventario($rows);}
function rec_inventario_global(string $base):array{
 $rows=rec_store($base,fn($s)=>array_values(array_filter($s,fn($r)=>is_array($r)&&!rec_cancelado($r))));
 return rec_inventario($rows);
}
function rec_topo_inventario_global(string $base):array{return rec_inventario_global($base);}
/* Patrocinador ativo e pago de uma frente exclusiva (Resumo, Bom Dia
   AMESC, Vídeos/TV AMESC) na data pedida: é quem entra nos vídeos e
   nas divulgações. Sem venda liberada e vigente, devolve null e o
   programa segue limpo, sem espaço vazio nem anúncio inventado. */
function rec_patrocinador_ativo(string $base,string $frente,?string $data=null):?array{
 $data=$data??(new DateTimeImmutable('now',new DateTimeZone('America/Sao_Paulo')))->format('Y-m-d');
 $rows=rec_store($base,fn($s)=>array_values(array_filter($s,fn($r)=>is_array($r)&&!rec_cancelado($r))));
 foreach($rows as $r){
  if(rec_frente($r)!==$frente)continue;
  if(($r['status_publicacao']??'')!=='liberado')continue;
  if((string)($r['inicio']??'')<=$data&&(string)($r['vencimento']??'')>=$data)return rec_normalizar($r);
 }
 return null;
}
/* Link de destino do cliente (Brasil e Mundo e Horóscopo sem página, ordem do Maikon 18/12/2026
   16:21): sem página do patrocinador, o clique no rodapé vai direto para
   o link escolhido pelo cliente (site, Instagram, WhatsApp ou outro).
   Publicidade paga sinalizada pode apontar para fora, diferente de link
   de fonte jornalística. Segurança: só http/https, sem javascript:. */
function rec_link_destino(string $v):string{
 $v=trim($v);
 pro_need($v!==''&&mb_strlen($v)<=500,'Informe o link de destino escolhido pelo cliente (site, Instagram, WhatsApp…).');
 pro_need(preg_match('~^https?://[^\s/$.?#].[^\s]*$~iD',$v)===1,'Link de destino inválido. Use um endereço completo começando com https://, ex.: https://instagram.com/negocio.');
 $host=(string)parse_url($v,PHP_URL_HOST);
 pro_need($host!==''&&str_contains($host,'.'),'Link de destino inválido. Confira o endereço escolhido pelo cliente.');
 return $v;
}
/* Descrição gravada no recibo; recibo antigo sem plano cai na descrição
   premium que já era a vigente, sem mudar o que foi vendido. */
function rec_descricao(array $r):string{
 if(!empty($r['descricao']))return (string)$r['descricao'];
 return rec_descricao_plano((string)($r['plano']??'premium'),
  (string)($r['author_name']??''),(string)($r['pagina']??''));
}
/* Monta o recibo a partir do formulário, validando tudo, SEM gravar nada.
   Usado pela prévia (botão Visualizar ao lado do Gerar, ordem do Maikon
   18/12/2026 15:47) e pelo gerar de verdade — a prévia sai exatamente como
   o recibo vai sair, mas sem número definitivo e sem pop-up ao admin. */
function rec_montar(array $u,array $authors,array $in):array{
 $admin=pro_admin($u);
 $author=pro_author($u,$authors);
 if($admin&&isset($in['author'])&&(string)$in['author']!==''){
  $escolhido=(string)$in['author'];
  pro_need(isset($authors[$escolhido]),'Colunista inválido.');
  $author=$escolhido;
 }
 pro_need($author!==null,'Conta sem coluna vinculada. Só colunista gera recibo da própria coluna.');
 $frente=(string)($in['frente']??'coluna');
 pro_need(in_array($frente,['coluna','feed','brasil-mundo','horoscopo','tempo','topo','resumo','bom-dia','esporte','videos'],true),'Escolha a frente da venda: patrocínio da coluna, publicidade no feed, patrocínio Brasil e Mundo, patrocínio Horóscopo, patrocínio Tempo, banner do topo, pacote Resumo do Dia, pacote Bom Dia AMESC, patrocínio Esporte ou patrocínio Vídeos/TV AMESC.');
 $contato='';$linkDestino='';
 if($frente!=='coluna'){
  /* Publicidade no feed: o colunista registra a venda com o cliente novo
     (nome do negócio + contato), vinculada a ele como vendedor. Planos
     fechados R$ 200/R$ 400, só em dinheiro, sem desconto por conta dele.
     Divisão invertida: 70% Portal / 30% de comissão do colunista. */
  $sufixo=['brasil-mundo'=>'_bm','horoscopo'=>'_hor','tempo'=>'_tempo','topo'=>'_topo','resumo'=>'_resumo','bom-dia'=>'_bomdia','esporte'=>'_esporte','videos'=>'_videos'][$frente]??'';
  $patrocinador=trim(preg_replace('/\s+/',' ',(string)($in['cliente_nome'.$sufixo]??'')));
  pro_need(mb_strlen($patrocinador)>=2&&mb_strlen($patrocinador)<=120,'Informe o nome do negócio anunciante.');
  $contato=trim((string)($in['cliente_contato'.$sufixo]??''));
  pro_need(mb_strlen($contato)>=8&&mb_strlen($contato)<=160&&!preg_match('/[\x00-\x1F\x7F]/',$contato),'Informe o contato do anunciante (WhatsApp ou e-mail) para o Portal confirmar o pagamento e montar o anúncio.');
  if($frente==='brasil-mundo'){
   $opcao='70';$valor=7000;$plano='bm-rodape';
   $linkDestino=rec_link_destino((string)($in['cliente_link_bm']??''));
  }elseif($frente==='horoscopo'){
   $opcao=(string)($in['valor_horoscopo']??'');
   pro_need(in_array($opcao,['70','100'],true),'Escolha a opção do Horóscopo: R$ 70,00 sem página ou R$ 100,00 com página simples.');
   $valor=$opcao==='70'?7000:10000;
   $plano=$opcao==='70'?'horoscopo-rodape':'horoscopo-simples';
   if($opcao==='70')$linkDestino=rec_link_destino((string)($in['cliente_link_hor']??''));
  }elseif($frente==='tempo'){
   $opcao='100';$valor=10000;$plano='tempo-simples';
  }elseif($frente==='topo'){
   $opcao=(string)($in['valor_topo']??'');
   pro_need(in_array($opcao,['800','600'],true),'Escolha o banner do topo: fixo exclusivo R$ 800,00 ou rotativo R$ 600,00.');
   $valor=$opcao==='800'?80000:60000;
   $plano=$opcao==='800'?'topo-fixo':'topo-rotativo';
  }elseif($frente==='resumo'){
   $opcao='1000';$valor=100000;$plano='resumo-pacote';
  }elseif($frente==='bom-dia'){
   $opcao='1000';$valor=100000;$plano='bomdia-pacote';
  }elseif($frente==='videos'){
   $opcao='300';$valor=30000;$plano='videos-premium';
  }elseif($frente==='esporte'){
   $opcao=(string)($in['valor_esporte']??'');
   pro_need(in_array($opcao,['200','400'],true),'Escolha o plano do Esporte: R$ 200,00 ou R$ 400,00.');
   $valor=$opcao==='200'?20000:40000;
   $plano=$opcao==='200'?'esporte-simples':'esporte-premium';
  }else{
   $opcao=(string)($in['valor_feed']??'');
   pro_need(in_array($opcao,['200','400'],true),'Escolha o plano do feed: R$ 200,00 ou R$ 400,00.');
   $valor=$opcao==='200'?20000:40000;
   $plano=$opcao==='200'?'feed-simples':'feed-premium';
  }
  $portal=(int)round($valor*0.70);
  $composicao=['dinheiro_centavos'=>$valor,'permuta_centavos'=>0,
   'colunista_dinheiro_centavos'=>$valor-$portal,'colunista_permuta_centavos'=>0,
   'pct_dinheiro'=>100,'pct_permuta'=>0];
  $clienteId='';
  $pagina='';
 }else{
  $clienteId=trim((string)($in['cliente']??''));
  $cliente=null;
  foreach(rec_clientes_ativos($author) as $c)if($c['id']===$clienteId)$cliente=$c;
  pro_need($cliente!==null,'Escolha um patrocínio ativo já publicado na sua coluna. Se o cliente não aparece na lista, o patrocínio ainda não está publicado/ativo.');
  $patrocinador=$cliente['nome'];
  $opcao=(string)($in['valor_opcao']??'personalizado');
  pro_need(in_array($opcao,['100','200','personalizado'],true),'Escolha o valor: R$ 100,00, R$ 200,00 ou personalizado.');
  $valor=$opcao==='100'?10000:($opcao==='200'?20000:rec_parse_valor((string)($in['valor']??'')));
  /* Plano pela descrição vendida: 100 = rodapé + página simples;
     200 = rodapé, banner + página premium; personalizado escolhe. */
  $plano=$opcao==='100'?'simples':($opcao==='200'?'premium':(string)($in['plano']??'premium'));
  pro_need(in_array($plano,['simples','premium'],true),'Escolha a descrição do patrocínio: rodapé + página simples ou rodapé, banner + página premium.');
  $portal=(int)round($valor*0.30);
  $composicao=rec_composicao($in,$valor,$portal);
  $clienteId=$cliente['id'];
  $pagina=$cliente['pagina'];
 }
 $hoje=(new DateTimeImmutable('now',new DateTimeZone('America/Sao_Paulo')))->format('Y-m-d');
 $inicio=rec_data(trim((string)($in['inicio']??''))?:$hoje,'início da vigência');
 $vencRaw=trim((string)($in['vencimento']??''));
 if($vencRaw===''){
  $vencimento=(new DateTimeImmutable($inicio,new DateTimeZone('America/Sao_Paulo')))->modify('+30 days')->format('Y-m-d');
 }else{
  $vencimento=rec_data($vencRaw,'vencimento');
  pro_need($vencimento>=$inicio,'O vencimento não pode ser antes do início da vigência.');
  $dias=(int)(new DateTimeImmutable($inicio))->diff(new DateTimeImmutable($vencimento))->format('%a');
  pro_need($dias<=366,'Vigência longa demais. Confira as datas.');
 }
 $recibo=[
  'id'=>bin2hex(random_bytes(16)),
  'author'=>$author,
  'author_name'=>rec_nome_publico($author,(string)($authors[$author]['name']??$author)),
  'frente'=>$frente,
  'patrocinador'=>$patrocinador,
  'cliente_contato'=>$contato,
  'link_destino'=>$linkDestino,
  'cliente_id'=>$clienteId,
  'valor_opcao'=>$opcao,
  'valor_centavos'=>$valor,
  'dinheiro_centavos'=>$composicao['dinheiro_centavos'],
  'permuta_centavos'=>$composicao['permuta_centavos'],
  'colunista_dinheiro_centavos'=>$composicao['colunista_dinheiro_centavos'],
  'colunista_permuta_centavos'=>$composicao['colunista_permuta_centavos'],
  'pct_dinheiro'=>$composicao['pct_dinheiro'],
  'pct_permuta'=>$composicao['pct_permuta'],
  'portal_centavos'=>$portal,
  'colunista_centavos'=>$valor-$portal,
  'inicio'=>$inicio,
  'vencimento'=>$vencimento,
  'pagina'=>$pagina,
  'plano'=>$plano,
  'plano_titulo'=>rec_plano_titulo($plano),
  /* Patrocinador Fundador: trava de preço de 6 meses da confirmação do
     pagamento. A data de início da trava nasce na confirmação (liberação
     pelo Maikon) e fica guardada no registro para a renovação dentro do
     prazo não ser cobrada mais cara. */
  'fundador'=>rec_fundador_plano($plano),
  'fundador_meses'=>rec_fundador_plano($plano)?6:0,
  'fundador_preco_centavos'=>rec_fundador_plano($plano)?$valor:0,
  'fundador_inicio'=>null,
  'fundador_ate'=>null,
  'descricao'=>in_array($frente,['resumo','bom-dia'],true)?rec_descricao_pacote($frente):($frente==='videos'?rec_descricao_videos():($frente==='esporte'?rec_descricao_esporte($plano):($frente==='topo'?rec_descricao_topo($plano):($frente==='tempo'?rec_descricao_tempo():($frente==='horoscopo'?rec_descricao_horoscopo($plano,$linkDestino):($frente==='brasil-mundo'?rec_descricao_bm($linkDestino):($frente==='feed'?rec_descricao_feed($plano):rec_descricao_plano($plano,
   rec_nome_publico($author,(string)($authors[$author]['name']??$author)),$pagina)))))))),
  /* Venda de feed nasce aguardando o Maikon confirmar o pagamento: o
     anúncio só entra no ar depois da liberação dele no painel. */
  'status_publicacao'=>$frente==='coluna'?'publicado':'aguardando_pagamento',
  'emissao'=>time(),
  'criado_por'=>(string)($u['name']??''),
  'criado_por_admin'=>$admin,
  /* Recibo gerado pelo próprio Maikon não gera pop-up para ele mesmo. */
  /* Token de idempotência do formulário: reenvio/refresh/clique duplo com
     o mesmo token devolve o recibo já criado, nunca cria outro. */
  'idem'=>preg_match('/^[a-f0-9]{32}$/D',(string)($in['idem']??''))===1?(string)$in['idem']:'',
  'visto_admin'=>$admin,
  'visto_em'=>$admin?time():null,
 ];
 return $recibo;
}
function rec_create(string $base,array $u,array $authors,array $in):array{
 $recibo=rec_montar($u,$authors,$in);
 return rec_store($base,function(&$s)use($recibo){
  /* Idempotência: mesmo formulário reenviado (refresh, voltar, clique
     duplo) devolve o recibo já criado, sem registrar outro. */
  if($recibo['idem']!=='')foreach($s as $r){
   if(is_array($r)&&!rec_cancelado($r)&&($r['idem']??'')===$recibo['idem']){
    $r['_duplicado']=true;return rec_normalizar($r);
   }
  }
  /* Trava anti-duplicado (ordem do Maikon, 18/12/2026): não pode gerar 2x
     o mesmo recibo do mesmo cliente. Se já existe recibo ativo do mesmo
     patrocinador para o mesmo colunista com vigência sobreposta, bloqueia
     e devolve o existente para a tela mostrar o número e abrir ele.
     Renovação de período novo (sem sobreposição) continua permitida. */
  foreach($s as $r){
   if(!is_array($r)||rec_cancelado($r))continue;
   if(rec_frente($r)!==rec_frente($recibo))continue;
   if(rec_frente($recibo)!=='coluna'){
    /* Feed: mesmo cliente (nome normalizado) no mesmo plano com vigência
       sobreposta não vende 2x, nem por outro colunista — o anunciante já
       tem a publicidade registrada no período. */
    $norm=fn($v)=>mb_strtolower(trim(preg_replace('/\s+/',' ',(string)$v)));
    $mesmoCliente=$norm($r['patrocinador']??'')===$norm($recibo['patrocinador'])
     &&($r['plano']??'')===$recibo['plano'];
   }else{
    if(($r['author']??'')!==$recibo['author'])continue;
    $mesmoCliente=(($r['cliente_id']??'')!==''&&($r['cliente_id']??'')===$recibo['cliente_id'])
     ||($r['patrocinador']??'')===$recibo['patrocinador'];
   }
   if(!$mesmoCliente)continue;
   $sobrepoe=(string)($r['inicio']??'')<=$recibo['vencimento']
    &&(string)($r['vencimento']??'')>=$recibo['inicio'];
   if($sobrepoe){$r['_duplicado']=true;return rec_normalizar($r);}
  }
  /* Trava de inventário do topo: fixo ocupado não vende outro fixo na
     mesma vigência e rotativo com 3 ativos não vende o quarto. Reserva
     aguardando confirmação segura a vaga por 72h; vencida, libera. */
  rec_checar_vagas($s,$recibo);
  pro_need(count($s)<5000,'Limite de recibos registrados atingido. Fale com o Maikon.');
  $maior=0;
  foreach($s as $r)if(is_array($r)&&preg_match('/-(\d+)$/',(string)($r['numero']??''),$m))$maior=max($maior,(int)$m[1]);
  $recibo['numero']='REC-'.gmdate('Y',$recibo['emissao']-10800).'-'.str_pad((string)($maior+1),4,'0',STR_PAD_LEFT);
  $s[$recibo['id']]=$recibo;
  return $recibo;
 });
}
/* Excluir recibo (ordem do Maikon, 18/12/2026 16:09): SÓ o administrador
   exclui, para caso erre. Excluir ANULA o recibo: sai da lista, do gráfico
   de finanças, dos totais dinheiro/permuta, dos vencimentos e do pop-up, e
   não conta para a trava anti-duplicado (gerar o correto do mesmo
   cliente/período volta a ser permitido). Registro auditável de quem
   excluiu e quando fica guardado no próprio registro. Colunista comum não
   vê o botão e não tem rota para excluir, nem o próprio recibo. */
function rec_delete(string $base,array $u,array $authors,string $id):array{
 pro_need(pro_admin($u),'Só o administrador pode excluir recibo.');
 return rec_store($base,function(&$s)use($u,$id){
  pro_need(isset($s[$id])&&is_array($s[$id])&&!rec_cancelado($s[$id]),'Recibo não encontrado ou já anulado.');
  $s[$id]['cancelado']=true;
  $s[$id]['cancelado_em']=time();
  $s[$id]['cancelado_motivo']='Excluído (anulado) pelo administrador.';
  $s[$id]['excluido_por']=(string)($u['name']??$u['email']??'administrador');
  $s[$id]['excluido_em']=time();
  $s[$id]['visto_admin']=true;
  return rec_normalizar($s[$id]);
 });
}
/* Liberar publicidade de feed (ordem do Maikon, 18/12/2026): só o admin
   confirma o pagamento e libera a entrada do anúncio no ar. A venda
   registrada pelo colunista não publica sozinha. */
function rec_liberar_feed(string $base,array $u,string $id):array{
 pro_need(pro_admin($u),'Só o administrador confirma o pagamento e libera o anúncio.');
 return rec_store($base,function(&$s)use($u,$id){
  pro_need(isset($s[$id])&&is_array($s[$id])&&!rec_cancelado($s[$id])&&rec_frente($s[$id])!=='coluna','Venda aguardando liberação não encontrada.');
  try{rec_checar_vagas($s,$s[$id],$id);}
  catch(DomainException $e){pro_need(false,'Sem vaga nesta vigência: a reserva expirou e outro patrocinador ocupou o espaço. Não libere este anúncio sem falar com o cliente.');}
  $s[$id]['status_publicacao']='liberado';
  $s[$id]['pagamento_confirmado_por']=(string)($u['name']??$u['email']??'administrador');
  $s[$id]['pagamento_confirmado_em']=time();
  /* Patrocinador Fundador: a trava de 6 meses conta da confirmação do
     pagamento. Guarda início e fim da garantia de preço no registro. */
  if(!empty($s[$id]['fundador'])||rec_fundador_plano((string)($s[$id]['plano']??''))){
   $tzF=new DateTimeZone('America/Sao_Paulo');
   $iniF=new DateTimeImmutable('now',$tzF);
   $s[$id]['fundador']=true;
   $s[$id]['fundador_meses']=6;
   if(empty($s[$id]['fundador_preco_centavos']))$s[$id]['fundador_preco_centavos']=(int)($s[$id]['valor_centavos']??0);
   $s[$id]['fundador_inicio']=$iniF->format('Y-m-d');
   $s[$id]['fundador_ate']=$iniF->modify('+6 months')->format('Y-m-d');
  }
  $s[$id]['visto_admin']=true;
  return rec_normalizar($s[$id]);
 });
}
function rec_list(string $base,array $u,array $authors):array{
 $admin=pro_admin($u);$author=pro_author($u,$authors);
 pro_need($admin||$author!==null,'Acesso restrito a colunistas e ao administrador.');
 $rows=rec_store($base,fn($s)=>array_values(array_filter($s,fn($r)=>is_array($r)&&!rec_cancelado($r)&&($admin||($r['author']??'')===$author))));
 $rows=array_map('rec_normalizar',$rows);
 usort($rows,fn($a,$b)=>($b['emissao']??0)<=>($a['emissao']??0));
 return $rows;
}
function rec_get(string $base,array $u,array $authors,string $id):?array{
 foreach(rec_list($base,$u,$authors) as $r)if(($r['id']??'')===$id)return $r;
 return null;
}
function rec_unseen(string $base):array{
 $rows=rec_store($base,fn($s)=>array_values(array_filter($s,fn($r)=>is_array($r)&&!rec_cancelado($r)&&empty($r['visto_admin']))));
 $rows=array_map('rec_normalizar',$rows);
 usort($rows,fn($a,$b)=>($a['emissao']??0)<=>($b['emissao']??0));
 return $rows;
}
function rec_mark_seen(string $base,string $id):bool{
 return rec_store($base,function(&$s)use($id){
  if(!isset($s[$id]))return false;
  $s[$id]['visto_admin']=true;$s[$id]['visto_em']=time();
  return true;
 });
}
/* $previewForm: campos do formulário + csrf para a prévia (botão Visualizar
   ao lado do Gerar). Na prévia não há número, impressão nem compartilhar —
   só voltar a editar ou gerar direto com os mesmos dados. */
function rec_render_html(array $r,bool $print=false,?string $shareCsrf=null,?array $previewForm=null,?string $aviso=null,?string $excluirCsrf=null):string{
 $r=rec_normalizar($r);
 $previa=$previewForm!==null;
 $emissao=(new DateTimeImmutable('@'.(int)$r['emissao']))->setTimezone(new DateTimeZone('America/Sao_Paulo'))->format('d/m/Y');
 $planoTitulo=rec_plano_titulo((string)($r['plano']??'premium'));
 $auto=$print?'<script>window.addEventListener("load",function(){setTimeout(function(){window.print()},300)});</script>':'';
 return '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
 .'<meta name="robots" content="noindex,nofollow">'
 .'<title>'.($previa?'Prévia do recibo':'Recibo '.rec_h($r['numero']??'')).' — Portal LivreSom</title><style>'
 .'body{font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;color:#16191f;background:#f4f5f7;margin:0;padding:20px}'
 .'.folha{max-width:210mm;margin:auto;background:#fff;border:1px solid #d9dce2;border-radius:14px;padding:34px 38px;box-sizing:border-box}'
 .'.topo{border-bottom:3px solid #b10b19;padding-bottom:14px;margin-bottom:20px}'
 .'.marca{font-size:26px;font-weight:900;letter-spacing:.2px}.marca span{color:#b10b19}'
 .'.sub{color:#555;font-size:13px}h1{font-size:21px;margin:0 0 4px}'
 .'.valor{font-size:30px;font-weight:900;margin:14px 0 2px}.extenso{color:#444;margin:0 0 16px}'
 .'table{width:100%;border-collapse:collapse;margin:14px 0}td,th{padding:8px 6px;border-bottom:1px solid #e4e6ea;text-align:left;vertical-align:top}'
 .'th{width:210px;color:#444;font-weight:700}.divisao{background:#faf7f2;border:1px solid #e8ddc8;border-radius:10px;padding:14px 18px;margin:18px 0}'
 .'.assinatura{margin-top:44px}.linha{border-top:1px solid #333;width:300px;max-width:100%;padding-top:6px}'
 .'.acoes{max-width:760px;margin:14px auto 0;display:flex;gap:10px;flex-wrap:wrap;position:sticky;bottom:12px;background:rgba(255,255,255,.96);border:1px solid #d9dce2;border-radius:14px;padding:12px;box-shadow:0 10px 30px rgba(0,0,0,.18);box-sizing:border-box}'
 .'.acoes a,.acoes button{flex:1;min-width:130px;white-space:nowrap;text-align:center;display:inline-block;padding:14px 12px;border-radius:11px;border:0;background:linear-gradient(180deg,#d11425,#9c0a17);color:#fff;font:800 16px system-ui;text-decoration:none;cursor:pointer;box-shadow:0 6px 16px rgba(177,11,25,.35)}'
 .'.acoes button.rec-share-btn{background:linear-gradient(180deg,#17a856,#0d7a3e)!important;box-shadow:0 6px 16px rgba(18,140,75,.35)}'
 .'.acoes a.sec{background:#fff;color:#b10b19;border:2px solid #b10b19;box-shadow:none}'
 .'.previa-aviso{max-width:760px;margin:0 auto 14px;background:#fff3cd;border:2px solid #e6c34a;color:#6b5200;border-radius:12px;padding:13px 16px;font-weight:800;text-align:center;box-sizing:border-box}'
 .'.acoes form{flex:1;display:flex;margin:0}.acoes form button{flex:1}'
 .'@media(prefers-color-scheme:dark){body{background:#10131a}.acoes{background:rgba(23,27,35,.96);border-color:#2c333f}.acoes a.sec{background:#171b23;color:#ff8a94;border-color:#ff4757}.previa-aviso{background:#3a2f10;border-color:#e6c34a;color:#ffe08a}}'
 .'@media(max-width:560px){body{padding:10px}.folha{padding:22px 18px}th{width:130px}.valor{font-size:25px}}'
 .'@page{size:A4;margin:16mm}@media print{body{background:#fff;color:#16191f;padding:0}.folha{background:#fff;color:#16191f;border:0;border-radius:0;max-width:none;padding:0}.acoes,.previa-aviso{display:none}}'
 .'</style></head><body>'
 .($aviso!==null&&$aviso!==''?'<div class="previa-aviso">'.rec_h($aviso).'</div>':'')
 .($previa?'<div class="previa-aviso">👁 Prévia — este recibo ainda NÃO foi gerado. Confira os dados: nada foi gravado e nenhum aviso foi enviado.</div>':'')
 .'<main class="folha">'
 .'<div class="topo"><div class="marca">PORTAL <span>LIVRESOM</span></div><div class="sub">portal.livresom.com · O jornal do sul de Santa Catarina — região da AMESC</div></div>'
 .'<h1>'.rec_titulo_recibo(rec_frente($r)).($previa?'':' '.rec_h($r['numero']??'')).'</h1>'
 .'<p class="valor">'.rec_brl((int)$r['valor_centavos']).'</p>'
 .'<p class="extenso">('.rec_h(rec_extenso((int)$r['valor_centavos'])).')</p>'
 .(rec_frente($r)==='coluna'
  ?'<p>Recebemos de <strong>'.rec_h($r['patrocinador']).'</strong> a importância acima, referente ao patrocínio da coluna de <strong>'.rec_h($r['author_name']).'</strong> no Portal LivreSom.</p>'
  :'<p>Recebemos de <strong>'.rec_h($r['patrocinador']).'</strong> a importância acima, referente a '.rec_h(['feed'=>'publicidade no feed','brasil-mundo'=>'patrocínio da seção Brasil e Mundo','horoscopo'=>'patrocínio da seção Horóscopo','tempo'=>'patrocínio da página do Tempo','topo'=>'banner no topo do feed, logo abaixo da matéria fixada','resumo'=>'pacote exclusivo de patrocínio do Resumo do Dia','bom-dia'=>'pacote exclusivo de patrocínio do Bom Dia AMESC','esporte'=>'patrocínio da seção Esporte','videos'=>'patrocínio exclusivo da seção Vídeos/TV AMESC'][rec_frente($r)]??'publicidade').' do Portal LivreSom.</p>')
 .'<table>'
 .'<tr><th>Emitente</th><td>Portal LivreSom — Maikon Cristian Machado, Sombrio/SC</td></tr>'
 .'<tr><th>Pagador</th><td>'.rec_h($r['patrocinador']).'</td></tr>'
 .(rec_frente($r)==='coluna'
  ?'<tr><th>Coluna patrocinada</th><td>'.rec_h($r['author_name']).'</td></tr>'
  :'<tr><th>'.(in_array(rec_frente($r),['feed','topo','videos'],true)?'Publicidade':'Patrocínio').'</th><td>'.rec_h(['feed'=>'Feed do Portal LivreSom','brasil-mundo'=>'Seção Brasil e Mundo do Portal LivreSom','horoscopo'=>'Seção Horóscopo do Portal LivreSom','tempo'=>'Página do Tempo do Portal LivreSom','topo'=>'Banner no topo do feed do Portal LivreSom, logo abaixo da matéria fixada','resumo'=>'Pacote Resumo do Dia — vídeos, divulgações, página premium e banner rotativo do topo','bom-dia'=>'Pacote Bom Dia AMESC — vídeos, divulgações, página premium e banner rotativo do topo','esporte'=>'Seção Esporte / Jogos de hoje do Portal LivreSom','videos'=>'Seção Vídeos/TV AMESC do Portal LivreSom'][rec_frente($r)]??'Portal LivreSom').'</td></tr>')
 .'<tr><th>Plano</th><td>'.rec_h($planoTitulo).'</td></tr>'
 .'<tr><th>Vigência</th><td>'.rec_data_br((string)$r['inicio']).' a '.rec_data_br((string)$r['vencimento']).'</td></tr>'
 .'<tr><th>Data de vencimento</th><td><strong>'.rec_data_br((string)$r['vencimento']).'</strong> — renovação somente com pagamento confirmado.</td></tr>'
 .((!empty($r['fundador'])||rec_fundador_plano((string)($r['plano']??'')))
  ?'<tr><th>Condição</th><td><strong>Patrocinador Fundador</strong> — preço de '.rec_brl((int)($r['fundador_preco_centavos']??$r['valor_centavos'])).' garantido por 6 meses contados da confirmação do pagamento'
   .(!empty($r['fundador_ate'])?' (garantia até '.rec_data_br((string)$r['fundador_ate']).')':'')
   .', com prioridade de renovação.</td></tr>':'')
 .(rec_comp($r)['permuta_centavos']>0?'<tr><th>Forma de pagamento</th><td>'.rec_h(rec_comp_texto($r)).'</td></tr>':'')
 .'<tr><th>Data de emissão</th><td>'.$emissao.'</td></tr>'
 .'</table>'
 .'<h2 style="font-size:17px">'.(rec_frente($r)==='coluna'?'Descrição do patrocínio':'Descrição — '.rec_frente_rotulo(rec_frente($r))).'</h2>'
 .'<p>'.rec_h(rec_descricao($r)).'</p>'
 .'<p>Sombrio/SC, '.$emissao.'.</p>'
 .'<div class="assinatura"><div class="linha">Maikon Cristian Machado<br><span class="sub">Portal LivreSom</span></div></div>'
 .'</main>'
 .($previa
  ?'<div class="acoes"><a class="sec" href="/control-center/recibos.php'.(($previewForm['author']??'')!==''?'?author='.rawurlencode((string)$previewForm['author']):'').'" onclick="if(history.length>1){history.back();return false}">✏️ Voltar a editar</a>'
   .'<form method="post" action="/control-center/recibos.php" onsubmit="var b=this.querySelector(\'button[type=submit]\');if(b){if(b.disabled)return false;b.disabled=true;b.textContent=\'Gerando…\'}">'
   .implode('',array_map(fn($k)=>'<input type="hidden" name="'.rec_h($k).'" value="'.rec_h((string)($previewForm[$k]??'')).'">',
     ['csrf','author','frente','cliente','cliente_nome','cliente_contato','cliente_nome_bm','cliente_contato_bm','cliente_link_bm','valor_bm','cliente_nome_hor','cliente_contato_hor','cliente_link_hor','valor_horoscopo','cliente_nome_tempo','cliente_contato_tempo','valor_tempo','cliente_nome_topo','cliente_contato_topo','valor_topo','cliente_nome_resumo','cliente_contato_resumo','valor_resumo','cliente_nome_bomdia','cliente_contato_bomdia','valor_bomdia','cliente_nome_esporte','cliente_contato_esporte','valor_esporte','cliente_nome_videos','cliente_contato_videos','valor_videos','valor_opcao','valor_feed','valor','plano','pct_dinheiro','pct_permuta','inicio','vencimento','idem']))
   .'<input type="hidden" name="action" value="create"><button type="submit">🧾 Gerar recibo</button></form></div>'
  :'<div class="acoes"><button type="button" onclick="window.print()">🖨 Imprimir</button>'
   .($shareCsrf!==null?'<button type="button" class="rec-share-btn" data-id="'.rec_h($r['id']).'">↗ Compartilhar</button>':'')
   .($excluirCsrf!==null?'<form method="post" action="/control-center/recibos.php" onsubmit="return confirm(\'Excluir (anular) o recibo '.rec_h($r['numero']??'').' de '.rec_h($r['patrocinador']).', '.rec_brl((int)$r['valor_centavos']).'? Ele sai da lista e das finanças na hora.\')"><input type="hidden" name="csrf" value="'.rec_h($excluirCsrf).'"><input type="hidden" name="action" value="delete"><input type="hidden" name="id" value="'.rec_h($r['id']).'"><button type="submit" style="background:linear-gradient(180deg,#3a3f47,#22262d);box-shadow:0 6px 16px rgba(0,0,0,.3)">🗑 Excluir recibo</button></form>':'')
   .'</div>'
   .($shareCsrf!==null?'<div class="acoes" style="position:static;box-shadow:none;border:0;background:transparent;padding:0"><a class="sec" href="/control-center/recibos.php">Voltar aos recibos</a></div>':''))
 .($shareCsrf!==null?rec_share_js($shareCsrf):'')
 .$auto.'</body></html>';
}

/* Gráfico de finanças do perfil (ordem do Maikon, 18/12/2026): reflete os
   recibos de patrocínio reais do registro privado — total, parte do colunista
   (70%), parte do Portal (30%), recibos por mês, patrocinadores e próximos
   vencimentos. Sem recibo, estado vazio honesto, nunca dado de exemplo. */
function rec_financeiro_html(array $rows,bool $admin):string{
 $tz=new DateTimeZone('America/Sao_Paulo');
 $css='<style>'
 .'.rec-fin{font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:#16191f;background:#fff;border:1px solid #d9dce2;border-radius:12px;padding:18px;margin:12px 0;box-sizing:border-box}'
 .'.rec-fin h2{margin:0 0 4px;font-size:19px}.rec-fin .muted{color:#555;font-size:13.5px;margin:0 0 12px}'
 .'.rec-fin .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:12px 0}'
 .'.rec-fin .card{background:#f7f8fa;border:1px solid #e4e6ea;border-radius:10px;padding:12px 14px}'
 .'.rec-fin .card b{display:block;font-size:20px;line-height:1.2}.rec-fin .card span{color:#555;font-size:13px}'
 .'.rec-fin .card.verde b{color:#0d7a3e}.rec-fin .card.vermelho b{color:#b10b19}'
 .'.rec-fin .grafico{display:flex;align-items:flex-end;gap:8px;height:190px;border-bottom:2px solid #d9dce2;padding:26px 2px 0;margin:6px 0 0}'
 .'.rec-fin .col{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;min-width:0}'
 .'.rec-fin .barra{width:min(46px,80%);display:flex;flex-direction:column;justify-content:flex-end;border-radius:6px 6px 0 0;overflow:hidden;min-height:0}'
 .'.rec-fin .seg-portal{background:#b10b19}.rec-fin .seg-colunista{background:#12a150}'
 .'.rec-fin .valor-mes{font-size:12px;font-weight:800;white-space:nowrap;margin-bottom:4px}'
 .'.rec-fin .rotulos{display:flex;gap:8px;padding:6px 2px 0}.rec-fin .rotulos span{flex:1;text-align:center;font-size:12.5px;color:#555;min-width:0}'
 .'.rec-fin .legenda{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;margin:10px 0 2px}'
 .'.rec-fin .legenda i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px;vertical-align:-1px}'
 .'.rec-fin table{width:100%;border-collapse:collapse;margin:8px 0}.rec-fin td,.rec-fin th{padding:8px 6px;border-bottom:1px solid #e4e6ea;text-align:left;vertical-align:top}'
 .'.rec-fin .scroll{overflow:auto}.rec-fin h3{margin:18px 0 6px;font-size:16px}'
 .'.rec-fin .vazio{background:#f7f8fa;border:1px dashed #c8ccd4;border-radius:10px;padding:22px;text-align:center;color:#444}'
 .'@media(max-width:560px){.rec-fin{padding:14px}.rec-fin .grafico{height:160px;gap:4px}.rec-fin .valor-mes{font-size:10.5px}.rec-fin .card b{font-size:17px}.rec-fin table{font-size:13px}.rec-fin td,.rec-fin th{padding:7px 4px}}'
 .'@media(prefers-color-scheme:dark){.rec-fin{background:#171b23;color:#eef1f6;border-color:#2c333f}.rec-fin .muted,.rec-fin .card span,.rec-fin .rotulos span{color:#aab3c0}'
 .'.rec-fin .card{background:#1f2530;border-color:#2c333f}.rec-fin .card.verde b{color:#35d07f}.rec-fin .card.vermelho b{color:#ff6b76}'
 .'.rec-fin .grafico{border-bottom-color:#2c333f}.rec-fin td,.rec-fin th{border-bottom-color:#2c333f}.rec-fin .vazio{background:#1f2530;border-color:#3a4250;color:#c6cdd8}}'
 .'</style>';
 $titulo=$admin?'Finanças dos patrocínios · todos os colunistas':'Minhas finanças de patrocínio';
 if(!$rows){
  return $css.'<section class="rec-fin"><h2>'.$titulo.'</h2>'
  .'<p class="muted">Valores reais dos recibos gerados: patrocínio da coluna (70% do colunista / 30% do Portal), publicidade no feed, Brasil e Mundo, Horóscopo, Tempo, Topo, Resumo do Dia, Bom Dia AMESC, Esporte e Vídeos/TV AMESC vendidos pelo colunista (30% de comissão dele / 70% do Portal).</p>'
  .'<div class="vazio">Nenhuma venda registrada ainda.<br>Quando um recibo for gerado, o gráfico aparece aqui com os valores de verdade.</div></section>';
 }
 $total=0;$portal=0;$colunista=0;$dinheiro=0;$permuta=0;$meses=[];$patrocinadores=[];$porAutor=[];$frentes=[];foreach(['coluna','feed','brasil-mundo','horoscopo','tempo','topo','resumo','bom-dia','esporte','videos'] as $fk)$frentes[$fk]=['total'=>0,'colunista'=>0,'portal'=>0,'n'=>0];
 foreach($rows as $r){$r=rec_normalizar($r);
  $v=(int)($r['valor_centavos']??0);$p=(int)($r['portal_centavos']??0);$c=(int)($r['colunista_centavos']??0);
  $total+=$v;$portal+=$p;$colunista+=$c;
  $fr=rec_frente($r);$frentes[$fr]['total']+=$v;$frentes[$fr]['colunista']+=$c;$frentes[$fr]['portal']+=$p;$frentes[$fr]['n']++;
  $comp=rec_comp($r);$dinheiro+=$comp['dinheiro_centavos'];$permuta+=$comp['permuta_centavos'];
  $mes=(new DateTimeImmutable('@'.(int)($r['emissao']??0)))->setTimezone($tz)->format('Y-m');
  $meses[$mes]??=['total'=>0,'portal'=>0,'colunista'=>0,'n'=>0];
  $meses[$mes]['total']+=$v;$meses[$mes]['portal']+=$p;$meses[$mes]['colunista']+=$c;$meses[$mes]['n']++;
  $nome=(string)($r['patrocinador']??'').' · '.rec_frente_rotulo(rec_frente($r));
  $patrocinadores[$nome]??=['total'=>0,'dinheiro'=>0,'permuta'=>0,'n'=>0,'vencimento'=>''];
  $patrocinadores[$nome]['total']+=$v;$patrocinadores[$nome]['n']++;
  $patrocinadores[$nome]['dinheiro']+=$comp['dinheiro_centavos'];$patrocinadores[$nome]['permuta']+=$comp['permuta_centavos'];
  if((string)($r['vencimento']??'')>$patrocinadores[$nome]['vencimento'])$patrocinadores[$nome]['vencimento']=(string)$r['vencimento'];
  $autor=(string)($r['author_name']??$r['author']??'');
  $porAutor[$autor]??=['total'=>0,'portal'=>0,'colunista'=>0,'dinheiro'=>0,'permuta'=>0,'n'=>0,'coluna'=>0,'feed'=>0,'brasil-mundo'=>0,'horoscopo'=>0,'tempo'=>0,'topo'=>0,'resumo'=>0,'bom-dia'=>0,'esporte'=>0,'videos'=>0];
  $porAutor[$autor]['total']+=$v;$porAutor[$autor]['portal']+=$p;$porAutor[$autor]['colunista']+=$c;$porAutor[$autor]['n']++;
  $porAutor[$autor][$fr]+=$c;
  $porAutor[$autor]['dinheiro']+=$comp['dinheiro_centavos'];$porAutor[$autor]['permuta']+=$comp['permuta_centavos'];
 }
 /* Últimos 6 meses até o mês atual, incluindo meses sem recibo (barra zero honesta). */
 $serie=[];$cursor=new DateTimeImmutable('first day of this month',$tz);
 for($i=5;$i>=0;$i--){
  $m=$cursor->modify('-'.$i.' months');$chave=$m->format('Y-m');
  $serie[]=['chave'=>$chave,'rotulo'=>$m->format('m/Y'),'dados'=>$meses[$chave]??['total'=>0,'portal'=>0,'colunista'=>0,'n'=>0]];
 }
 $max=max(1,...array_map(fn($s)=>$s['dados']['total'],$serie));
 $html=$css.'<section class="rec-fin"><h2>'.$titulo.'</h2>'
 .'<p class="muted">Valores reais dos recibos gerados — patrocínio da coluna: 70% do colunista / 30% do Portal; feed, Brasil e Mundo, Horóscopo, Tempo, Topo, Resumo do Dia, Bom Dia AMESC, Esporte e Vídeos/TV AMESC: 30% de comissão do colunista / 70% do Portal. Gráfico dos últimos 6 meses, pelo mês de emissão do recibo.</p>'
 .'<div class="cards">'
 .'<div class="card"><span>Total em vendas ('.count($rows).' '.(count($rows)===1?'recibo':'recibos').')</span><b>'.rec_brl($total).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'Patrocínio de coluna — parte dos colunistas (70%)':'Patrocínio da minha coluna — minha parte (70%)').' · '.$frentes['coluna']['n'].' '.($frentes['coluna']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['coluna']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'Publicidade no feed — comissão dos colunistas (30%)':'Publicidade no feed — minha comissão (30%)').' · '.$frentes['feed']['n'].' '.($frentes['feed']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['feed']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'Brasil e Mundo — comissão dos colunistas (30%)':'Brasil e Mundo — minha comissão (30%)').' · '.$frentes['brasil-mundo']['n'].' '.($frentes['brasil-mundo']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['brasil-mundo']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'Horóscopo — comissão dos colunistas (30%)':'Horóscopo — minha comissão (30%)').' · '.$frentes['horoscopo']['n'].' '.($frentes['horoscopo']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['horoscopo']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'Tempo — comissão dos colunistas (30%)':'Tempo — minha comissão (30%)').' · '.$frentes['tempo']['n'].' '.($frentes['tempo']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['tempo']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'Topo do Portal — comissão dos colunistas (30%)':'Topo do Portal — minha comissão (30%)').' · '.$frentes['topo']['n'].' '.($frentes['topo']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['topo']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'🎬 Resumo do Dia — comissão dos colunistas (30%)':'🎬 Resumo do Dia — minha comissão (30%)').' · '.$frentes['resumo']['n'].' '.($frentes['resumo']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['resumo']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'☀️ Bom Dia AMESC — comissão dos colunistas (30%)':'☀️ Bom Dia AMESC — minha comissão (30%)').' · '.$frentes['bom-dia']['n'].' '.($frentes['bom-dia']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['bom-dia']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'⚽ Esporte — comissão dos colunistas (30%)':'⚽ Esporte — minha comissão (30%)').' · '.$frentes['esporte']['n'].' '.($frentes['esporte']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['esporte']['colunista']).'</b></div>'
 .'<div class="card verde"><span>'.($admin?'📺 Vídeos/TV AMESC — comissão dos colunistas (30%)':'📺 Vídeos/TV AMESC — minha comissão (30%)').' · '.$frentes['videos']['n'].' '.($frentes['videos']['n']===1?'recibo':'recibos').'</span><b>'.rec_brl($frentes['videos']['colunista']).'</b></div>'
 .'<div class="card vermelho"><span>Parte do Portal (coluna 30% + demais frentes 70%)</span><b>'.rec_brl($portal).'</b></div>'
 .'<div class="card"><span>Em dinheiro</span><b>'.rec_brl($dinheiro).'</b></div>'
 .'<div class="card"><span>Em permuta</span><b>'.rec_brl($permuta).'</b></div>'
 .'</div>'
 .($permuta>0?'<p class="muted">Permuta não é caixa e sai só da parte do colunista no patrocínio de coluna: a parte do Portal é sempre em dinheiro, e o valor em permuta fica separado nos totais acima. As demais frentes são só em dinheiro.</p>':'').'<div class="grafico" role="img" aria-label="Gráfico de barras dos patrocínios por mês, últimos 6 meses">';
 foreach($serie as $s){
  $d=$s['dados'];$altura=$d['total']>0?max(4,(int)round($d['total']/$max*100)):0;
  $hPortal=$d['total']>0?(int)round($d['portal']/$d['total']*100):0;
  $html.='<div class="col"><div class="valor-mes">'.($d['total']>0?rec_brl($d['total']):'').'</div>'
  .'<div class="barra" style="height:'.$altura.'%" title="'.$s['rotulo'].': '.rec_brl($d['total']).' ('.$d['n'].' '.($d['n']===1?'recibo':'recibos').')">'
  .'<div class="seg-portal" style="height:'.$hPortal.'%"></div>'
  .'<div class="seg-colunista" style="height:'.(100-$hPortal).'%"></div>'
  .'</div></div>';
 }
 $html.='</div><div class="rotulos">';
 foreach($serie as $s)$html.='<span>'.$s['rotulo'].'</span>';
 $html.='</div><div class="legenda"><span><i style="background:#12a150"></i>Colunista (70% da coluna + 30% de comissão das demais frentes)</span>'
 .'<span><i style="background:#b10b19"></i>Portal LivreSom (30% da coluna + 70% das demais frentes)</span></div>';
 if($admin&&count($porAutor)>1){
  uasort($porAutor,fn($a,$b)=>$b['total']<=>$a['total']);
  $html.='<h3>Por colunista</h3><div class="scroll"><table><tr><th>Colunista</th><th>Recibos</th><th>Total vendido</th><th>Coluna — parte dele (70%)</th><th>Feed — comissão dele (30%)</th><th>Brasil e Mundo — comissão dele (30%)</th><th>Horóscopo — comissão dele (30%)</th><th>Tempo — comissão dele (30%)</th><th>Topo — comissão dele (30%)</th><th>Resumo do Dia — comissão dele (30%)</th><th>Bom Dia AMESC — comissão dele (30%)</th><th>Esporte — comissão dele (30%)</th><th>Vídeos/TV AMESC — comissão dele (30%)</th><th>Em dinheiro</th><th>Em permuta</th><th>Portal</th></tr>';
  foreach($porAutor as $nome=>$d)$html.='<tr><td>'.rec_h($nome).'</td><td>'.$d['n'].'</td><td>'.rec_brl($d['total']).'</td><td>'.rec_brl($d['coluna']).'</td><td>'.rec_brl($d['feed']).'</td><td>'.rec_brl($d['brasil-mundo']).'</td><td>'.rec_brl($d['horoscopo']).'</td><td>'.rec_brl($d['tempo']).'</td><td>'.rec_brl($d['topo']).'</td><td>'.rec_brl($d['resumo']).'</td><td>'.rec_brl($d['bom-dia']).'</td><td>'.rec_brl($d['esporte']).'</td><td>'.rec_brl($d['videos']).'</td><td>'.rec_brl($d['dinheiro']).'</td><td>'.rec_brl($d['permuta']).'</td><td>'.rec_brl($d['portal']).'</td></tr>';
  $html.='</table></div>';
 }
 uasort($patrocinadores,fn($a,$b)=>$b['total']<=>$a['total']);
 $html.='<h3>Patrocinadores</h3><div class="scroll"><table><tr><th>Patrocinador</th><th>Recibos</th><th>Total</th><th>Em dinheiro</th><th>Em permuta</th><th>Vencimento mais recente</th></tr>';
 foreach($patrocinadores as $nome=>$d)$html.='<tr><td>'.rec_h($nome).'</td><td>'.$d['n'].'</td><td>'.rec_brl($d['total']).'</td><td>'.rec_brl($d['dinheiro']).'</td><td>'.rec_brl($d['permuta']).'</td><td>'.rec_data_br($d['vencimento']).'</td></tr>';
 $html.='</table></div>';
 $hoje=(new DateTimeImmutable('now',$tz))->format('Y-m-d');
 $proximos=array_values(array_filter($rows,fn($r)=>(string)($r['vencimento']??'')>=$hoje));
 usort($proximos,fn($a,$b)=>strcmp((string)$a['vencimento'],(string)$b['vencimento']));
 $html.='<h3>Próximos vencimentos</h3>';
 if(!$proximos)$html.='<p class="muted">Nenhuma venda vigente no momento.</p>';
 else{
  $html.='<div class="scroll"><table><tr><th>Vencimento</th><th>Patrocinador</th>'.($admin?'<th>Colunista</th>':'').'<th>Valor</th></tr>';
  foreach(array_slice($proximos,0,5) as $r){$r=rec_normalizar($r);
   $dias=(int)(new DateTimeImmutable($hoje,$tz))->diff(new DateTimeImmutable((string)$r['vencimento'],$tz))->format('%a');
   $quando=$dias===0?'hoje':($dias===1?'amanhã':'em '.$dias.' dias');
   $html.='<tr><td>'.rec_data_br((string)$r['vencimento']).' ('.$quando.')</td><td>'.rec_h($r['patrocinador']).'</td>'
   .($admin?'<td>'.rec_h($r['author_name']??'').'</td>':'').'<td>'.rec_brl((int)$r['valor_centavos'])
   .(rec_comp($r)['permuta_centavos']>0?'<br><span style="color:#555;font-size:12.5px">'.rec_h(rec_comp_texto($r)).'</span>':'').'</td></tr>';
  }
  $html.='</table></div>';
 }
 return $html.'</section>';
}

/* Compartilhar recibo (ordem do Maikon, 18/12/2026): ação explícita de quem
   está logado (colunista dono ou admin). O link compartilhado leva um token
   aleatório só daquele recibo — quem recebe vê apenas esse recibo, sem login,
   sem acesso à lista nem a outros recibos. O token nasce no primeiro clique
   em Compartilhar e fica guardado no registro privado. */
function rec_share_texto(array $r,string $url):string{
 return '🧾 '.rec_titulo_recibo(rec_frente($r)).' '.($r['numero']??'').' — Portal LivreSom'."\n"
 .'Patrocinador: '.($r['patrocinador']??'').' · Valor: '.rec_brl((int)($r['valor_centavos']??0))
 .(rec_comp($r)['permuta_centavos']>0?' ('.rec_comp_texto($r).')':'')
 .' · Vencimento: '.rec_data_br((string)($r['vencimento']??''))."\n".$url;
}
function rec_share_link(string $base,array $u,array $authors,string $id):array{
 $r=rec_get($base,$u,$authors,$id);
 pro_need($r!==null,'Recibo não encontrado.');
 if(empty($r['share_token'])){
  $token=bin2hex(random_bytes(24));
  $r=rec_store($base,function(&$s)use($id,$token){
   if(empty($s[$id]['share_token']))$s[$id]['share_token']=$token;
   return $s[$id];
  });
 }
 $url='https://portal.livresom.com/control-center/recibos.php?compartilhado='.$r['share_token'];
 return ['url'=>$url,'texto'=>rec_share_texto($r,$url),'titulo'=>rec_titulo_recibo(rec_frente($r)).' '.($r['numero']??'').' — Portal LivreSom'];
}
function rec_by_token(string $base,string $token):?array{
 if(preg_match('/^[a-f0-9]{48}$/D',$token)!==1)return null;
 $rows=rec_store($base,fn($s)=>array_values(array_filter($s,fn($r)=>is_array($r)&&!rec_cancelado($r)&&isset($r['share_token'])&&hash_equals((string)$r['share_token'],$token))));
 return isset($rows[0])?rec_normalizar($rows[0]):null;
}
/* JS do botão Compartilhar: compartilhamento nativo do aparelho quando existe;
   sem ele, opções claras de WhatsApp e copiar link. O link só é criado no
   clique, via POST autenticado com CSRF. */
function rec_share_js(string $csrf):string{
 return '<script>(function(){'
 .'var csrf='.json_encode($csrf).';'
 .'function opcoes(url,texto,btn){'
 .'var antigo=document.getElementById("rec-share-opcoes");if(antigo)antigo.remove();'
 .'var box=document.createElement("div");box.id="rec-share-opcoes";'
 .'box.style.cssText="position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:2147483000;width:min(380px,calc(100vw - 28px));box-sizing:border-box;background:#fff;color:#16191f;border:2px solid #b10b19;border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.35);padding:16px;font:15px/1.45 system-ui,sans-serif";'
 .'var titulo=document.createElement("div");titulo.textContent="Compartilhar recibo";titulo.style.cssText="font-size:17px;font-weight:900;margin-bottom:10px";box.append(titulo);'
 .'var nota=document.createElement("div");nota.textContent="Quem receber o link vê só este recibo, sem precisar de login.";nota.style.cssText="color:#444;font-size:13.5px;margin-bottom:12px";box.append(nota);'
 .'var acoes=document.createElement("div");acoes.style.cssText="display:flex;gap:8px;flex-wrap:wrap";'
 .'var wa=document.createElement("a");wa.textContent="WhatsApp";wa.href="https://wa.me/?text="+encodeURIComponent(texto);wa.target="_blank";wa.rel="noopener";'
 .'wa.style.cssText="display:inline-block;padding:11px 16px;border-radius:8px;background:#128c4b;color:#fff;font:700 15px system-ui;text-decoration:none";'
 .'var copiar=document.createElement("button");copiar.type="button";copiar.textContent="Copiar link";'
 .'copiar.style.cssText="padding:11px 16px;border-radius:8px;border:1px solid #b10b19;background:#fff;color:#b10b19;font:700 15px system-ui;cursor:pointer";'
 .'copiar.addEventListener("click",function(){'
 .'function feito(){copiar.textContent="Link copiado ✓"}'
 .'if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(url).then(feito).catch(function(){prompt("Copie o link do recibo:",url)})}'
 .'else prompt("Copie o link do recibo:",url);});'
 .'var fechar=document.createElement("button");fechar.type="button";fechar.textContent="Fechar";'
 .'fechar.style.cssText="padding:11px 16px;border-radius:8px;border:1px solid #bbb;background:#fff;color:#333;font:700 15px system-ui;cursor:pointer";'
 .'fechar.addEventListener("click",function(){box.remove()});'
 .'acoes.append(wa,copiar,fechar);box.append(acoes);document.body.append(box);}'
 .'document.querySelectorAll(".rec-share-btn").forEach(function(btn){'
 .'btn.addEventListener("click",async function(){'
 .'btn.disabled=true;var rotulo=btn.textContent;btn.textContent="Gerando link…";'
 .'try{'
 .'var resp=await fetch("/control-center/recibos.php",{method:"POST",credentials:"same-origin",cache:"no-store",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:new URLSearchParams({csrf:csrf,action:"share",id:btn.getAttribute("data-id")})});'
 .'var j=await resp.json();'
 .'if(!resp.ok||!j.url)throw new Error("falha");'
 .'if(navigator.share){try{await navigator.share({title:j.titulo,text:j.texto,url:j.url})}catch(e){if(e&&e.name!=="AbortError")opcoes(j.url,j.texto,btn)}}'
 .'else opcoes(j.url,j.texto,btn);'
 .'}catch(e){alert("Não consegui gerar o link agora. Tente de novo.")}'
 .'btn.disabled=false;btn.textContent=rotulo;'
 .'});});'
 .'})();</script>';
}
