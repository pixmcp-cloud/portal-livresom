<?php
declare(strict_types=1);
if(!defined('LS_PRO_CONTEXT')){http_response_code(404);exit;}
/* Recibos de patrocínio de coluna (ordem do Maikon, 18/12/2026).
   Modelo padrão aprovado: emitente Portal LivreSom / Maikon Cristian Machado,
   divisão 70% colunista / 30% Portal, vigência de 30 dias, renovação só com
   pagamento confirmado. Registros privados na mesma infraestrutura
   professional-v1 (pro_store), fora da pasta pública. */
function rec_h(mixed $v):string{return htmlspecialchars((string)$v,ENT_QUOTES,'UTF-8');}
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
function rec_create(string $base,array $u,array $authors,array $in):array{
 $admin=pro_admin($u);
 $author=pro_author($u,$authors);
 if($admin&&isset($in['author'])&&(string)$in['author']!==''){
  $escolhido=(string)$in['author'];
  pro_need(isset($authors[$escolhido]),'Colunista inválido.');
  $author=$escolhido;
 }
 pro_need($author!==null,'Conta sem coluna vinculada. Só colunista gera recibo da própria coluna.');
 $patrocinador=pro_text($in['patrocinador']??'',120);
 $valor=rec_parse_valor((string)($in['valor']??''));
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
 $pagina=rec_pagina((string)($in['pagina']??''));
 $portal=(int)round($valor*0.30);
 $recibo=[
  'id'=>bin2hex(random_bytes(16)),
  'author'=>$author,
  'author_name'=>(string)($authors[$author]['name']??$author),
  'patrocinador'=>$patrocinador,
  'valor_centavos'=>$valor,
  'portal_centavos'=>$portal,
  'colunista_centavos'=>$valor-$portal,
  'inicio'=>$inicio,
  'vencimento'=>$vencimento,
  'pagina'=>$pagina,
  'emissao'=>time(),
  'criado_por'=>(string)($u['name']??''),
  'criado_por_admin'=>$admin,
  /* Recibo gerado pelo próprio Maikon não gera pop-up para ele mesmo. */
  'visto_admin'=>$admin,
  'visto_em'=>$admin?time():null,
 ];
 return pro_store($base,'recibos-patrocinio',function(&$s)use($recibo){
  pro_need(count($s)<5000,'Limite de recibos registrados atingido. Fale com o Maikon.');
  $recibo['numero']='REC-'.gmdate('Y',$recibo['emissao']-10800).'-'.str_pad((string)(count($s)+1),4,'0',STR_PAD_LEFT);
  $s[$recibo['id']]=$recibo;
  return $recibo;
 },true);
}
function rec_list(string $base,array $u,array $authors):array{
 $admin=pro_admin($u);$author=pro_author($u,$authors);
 pro_need($admin||$author!==null,'Acesso restrito a colunistas e ao administrador.');
 $rows=pro_store($base,'recibos-patrocinio',fn($s)=>array_values(array_filter($s,fn($r)=>$admin||($r['author']??'')===$author)));
 usort($rows,fn($a,$b)=>($b['emissao']??0)<=>($a['emissao']??0));
 return $rows;
}
function rec_get(string $base,array $u,array $authors,string $id):?array{
 foreach(rec_list($base,$u,$authors) as $r)if(($r['id']??'')===$id)return $r;
 return null;
}
function rec_unseen(string $base):array{
 $rows=pro_store($base,'recibos-patrocinio',fn($s)=>array_values(array_filter($s,fn($r)=>empty($r['visto_admin']))));
 usort($rows,fn($a,$b)=>($a['emissao']??0)<=>($b['emissao']??0));
 return $rows;
}
function rec_mark_seen(string $base,string $id):bool{
 return pro_store($base,'recibos-patrocinio',function(&$s)use($id){
  if(!isset($s[$id]))return false;
  $s[$id]['visto_admin']=true;$s[$id]['visto_em']=time();
  return true;
 },true);
}
function rec_render_html(array $r,bool $print=false):string{
 $emissao=(new DateTimeImmutable('@'.(int)$r['emissao']))->setTimezone(new DateTimeZone('America/Sao_Paulo'))->format('d/m/Y');
 $pagina=($r['pagina']??'')!==''?' Página exclusiva do patrocinador: portal.livresom.com'.rec_h($r['pagina']).'.':'';
 $auto=$print?'<script>window.addEventListener("load",function(){setTimeout(function(){window.print()},300)});</script>':'';
 return '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
 .'<title>Recibo '.rec_h($r['numero']??'').' — Portal LivreSom</title><style>'
 .'body{font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;color:#16191f;background:#f4f5f7;margin:0;padding:20px}'
 .'.folha{max-width:760px;margin:auto;background:#fff;border:1px solid #d9dce2;border-radius:14px;padding:34px 38px;box-sizing:border-box}'
 .'.topo{border-bottom:3px solid #b10b19;padding-bottom:14px;margin-bottom:20px}'
 .'.marca{font-size:26px;font-weight:900;letter-spacing:.2px}.marca span{color:#b10b19}'
 .'.sub{color:#555;font-size:13px}h1{font-size:21px;margin:0 0 4px}'
 .'.valor{font-size:30px;font-weight:900;margin:14px 0 2px}.extenso{color:#444;margin:0 0 16px}'
 .'table{width:100%;border-collapse:collapse;margin:14px 0}td,th{padding:8px 6px;border-bottom:1px solid #e4e6ea;text-align:left;vertical-align:top}'
 .'th{width:210px;color:#444;font-weight:700}.divisao{background:#faf7f2;border:1px solid #e8ddc8;border-radius:10px;padding:14px 18px;margin:18px 0}'
 .'.assinatura{margin-top:44px}.linha{border-top:1px solid #333;width:300px;max-width:100%;padding-top:6px}'
 .'.acoes{max-width:760px;margin:14px auto 0;display:flex;gap:10px;flex-wrap:wrap}'
 .'.acoes a,.acoes button{display:inline-block;padding:11px 18px;border-radius:8px;border:0;background:#b10b19;color:#fff;font:700 15px system-ui;text-decoration:none;cursor:pointer}'
 .'.acoes a.sec{background:#fff;color:#b10b19;border:1px solid #b10b19}'
 .'@media(max-width:560px){body{padding:10px}.folha{padding:22px 18px}th{width:130px}.valor{font-size:25px}}'
 .'@page{size:A4;margin:16mm}@media print{body{background:#fff;padding:0}.folha{border:0;border-radius:0;max-width:none;padding:0}.acoes{display:none}}'
 .'</style></head><body><main class="folha">'
 .'<div class="topo"><div class="marca">PORTAL <span>LIVRESOM</span></div><div class="sub">portal.livresom.com · O jornal do sul de Santa Catarina — região da AMESC</div></div>'
 .'<h1>Recibo de patrocínio '.rec_h($r['numero']??'').'</h1>'
 .'<p class="valor">'.rec_brl((int)$r['valor_centavos']).'</p>'
 .'<p class="extenso">('.rec_h(rec_extenso((int)$r['valor_centavos'])).')</p>'
 .'<p>Recebemos de <strong>'.rec_h($r['patrocinador']).'</strong> a importância acima, referente ao patrocínio da coluna de <strong>'.rec_h($r['author_name']).'</strong> no Portal LivreSom.</p>'
 .'<table>'
 .'<tr><th>Emitente</th><td>Portal LivreSom — Maikon Cristian Machado, Sombrio/SC</td></tr>'
 .'<tr><th>Pagador</th><td>'.rec_h($r['patrocinador']).'</td></tr>'
 .'<tr><th>Coluna patrocinada</th><td>'.rec_h($r['author_name']).'</td></tr>'
 .'<tr><th>Vigência</th><td>'.rec_data_br((string)$r['inicio']).' a '.rec_data_br((string)$r['vencimento']).'</td></tr>'
 .'<tr><th>Data de vencimento</th><td><strong>'.rec_data_br((string)$r['vencimento']).'</strong> — renovação somente com pagamento confirmado.</td></tr>'
 .'<tr><th>Data de emissão</th><td>'.$emissao.'</td></tr>'
 .'</table>'
 .'<h2 style="font-size:17px">Descrição do patrocínio</h2>'
 .'<p>Patrocínio na coluna do colunista '.rec_h($r['author_name']).' no Portal LivreSom, sinalizado como patrocínio e separado do texto de opinião: banner fixo no rodapé das páginas da coluna, rodapé alternando, página exclusiva do patrocinador com botão de pedidos/contato e áudio da propaganda.'.$pagina.'</p>'
 .'<div class="divisao"><strong>Controle interno da divisão</strong>'
 .'<table style="margin:8px 0 0"><tr><td>Portal LivreSom (30%)</td><td style="text-align:right"><strong>'.rec_brl((int)$r['portal_centavos']).'</strong></td></tr>'
 .'<tr><td>Colunista '.rec_h($r['author_name']).' (70%)</td><td style="text-align:right"><strong>'.rec_brl((int)$r['colunista_centavos']).'</strong></td></tr></table></div>'
 .'<p>Sombrio/SC, '.$emissao.'.</p>'
 .'<div class="assinatura"><div class="linha">Maikon Cristian Machado<br><span class="sub">Portal LivreSom</span></div></div>'
 .'</main>'
 .'<div class="acoes"><button type="button" onclick="window.print()">🖨 Imprimir recibo</button>'
 .'<a class="sec" href="/control-center/recibos.php">Voltar aos recibos</a></div>'
 .$auto.'</body></html>';
}
