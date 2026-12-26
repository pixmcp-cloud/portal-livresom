<?php
// Contexto público do Portalzinho: recupera páginas publicadas, nunca áreas privadas.
declare(strict_types=1);
if(!defined('PLZ_AUTH_CONTEXT')){http_response_code(404);exit;}
function plzPublicText(string $html):string {
    $html=preg_replace('~<(script|style|noscript|svg|iframe|template)\b[^>]*>.*?</\1>~is',' ',$html)??'';
    $html=preg_replace('~</?(?:p|div|section|article|h[1-6]|li|br|span|tr|td|th)\b[^>]*>~i',' ',$html)??'';
    return trim(preg_replace('/\s+/u',' ',html_entity_decode(strip_tags($html),ENT_QUOTES|ENT_HTML5,'UTF-8'))??'');
}
function plzPublicRead(string $name):string {
    // Só os arquivos fixos da área pública podem ser acessados.
    $files=['shows.html','agenda.html','horoscopo.html','utilidade.html','praias-mares-transito.html','tempo.html','videos.html','tv-amesc.html','colunistas.html','franco.html','pimentel.html','maikon.html','sobre.html','contato.html','anuncie.html','expediente.html','correcoes.html','privacidade.html','transparencia-ia.html','autor-maikon-cristian.html','salvetti-gaivota.html','internet-globo-on.html','cidades.html','sitemap.xml'];
    if(!in_array($name,$files,true)||!is_readable(__DIR__.'/'.$name))return '';
    return (string)file_get_contents(__DIR__.'/'.$name,false,null,0,2000000);
}
function plzPublicArticles(string $html):array {
    preg_match_all('~<article\b([^>]*)>(.*?)</article>~is',$html,$m,PREG_SET_ORDER);
    $rows=[];
    foreach($m as $a){
        $body=$a[2];preg_match('~<h[1-4]\b[^>]*>(.*?)</h[1-4]>~is',$body,$h);
        $title=plzPublicText($h[1]??'');$text=plzPublicText($body);
        if($title!==''&&$text!=='')$rows[]=['attrs'=>$a[1],'body'=>$body,'title'=>$title,'text'=>$text];
    }
    return $rows;
}
function plzPublicDate(string $str,DateTimeImmutable $anchor):?DateTimeImmutable {
    if(!preg_match('/^(\d{1,2})[\/-](\d{1,2})(?:[\/-](\d{4}))?$/D',$str,$m))return null;
    $day=(int)$m[1];$month=(int)$m[2];$year=(int)($m[3]??$anchor->format('Y'));
    $years=isset($m[3])?[$year]:[$year-1,$year,$year+1];$best=null;$distance=PHP_INT_MAX;
    foreach($years as $y){if(!checkdate($month,$day,$y))continue;$d=$anchor->setDate($y,$month,$day)->setTime(0,0);$delta=abs($d->getTimestamp()-$anchor->getTimestamp());if($delta<$distance){$distance=$delta;$best=$d;}}
    return $best;
}
function plzPublicAnchor(string $html):?DateTimeImmutable {
    $zone=new DateTimeZone('America/Sao_Paulo');
    $text=plzPublicText($html);
    if(!preg_match('/(?:Grade conferida pela redação em|Validade conferida em|atualizado em)\s*(\d{2}\/\d{2}\/\d{4})/iu',$text,$m))return null;
    return plzPublicDate($m[1],new DateTimeImmutable('now',$zone));
}
function plzPublicWantedDate(string $q,DateTimeImmutable $now):?DateTimeImmutable {
    $n=norm($q);$day=$now->setTime(0,0);
    if(preg_match('/\b(\d{1,2}\/\d{1,2}(?:\/\d{4})?)\b/',$q,$m))return plzPublicDate($m[1],$day);
    if(preg_match('/\b(amanha)\b/',$n))return $day->modify('+1 day');
    if(preg_match('/\b(hoje|hj|agora|esta noite|essa noite)\b/',$n))return $day;
    $week=['segunda'=>1,'terca'=>2,'quarta'=>3,'quinta'=>4,'sexta'=>5,'sabado'=>6,'domingo'=>7];
    foreach($week as $name=>$num)if(preg_match('/\b'.$name.'\b/',$n))return $day->modify('+'.(($num-(int)$day->format('N')+7)%7).' days');
    return null;
}
function plzPublicEventRow(array $r,DateTimeImmutable $anchor):?array {
    $month=['jan'=>1,'fev'=>2,'mar'=>3,'abr'=>4,'mai'=>5,'jun'=>6,'jul'=>7,'ago'=>8,'set'=>9,'out'=>10,'nov'=>11,'dez'=>12];
    $body=$r['body'];$attrs=$r['attrs'];
    if(!preg_match('~\bclass=["\'][^"\']*\bpl-show\b~i',$attrs))return null;
    if(!preg_match('~<div\b[^>]*class=["\'][^"\']*\bpl-date\b[^"\']*["\'][^>]*>\s*<b[^>]*>(\d{1,2})</b>\s*<span[^>]*>\s*([a-z]{3})~i',$body,$m))return null;
    $mo=$month[strtolower($m[2])]??null;if(!$mo)return null;
    $date=plzPublicDate($m[1].'/'.$mo,$anchor);if(!$date)return null;
    preg_match('~<span\b[^>]*class=["\'][^"\']*\bpl-tag\b[^"\']*["\'][^>]*>(.*?)</span>~is',$body,$city);
    $tag=plzPublicText($city[1]??'');
    preg_match('~<div\b[^>]*class=["\'][^"\']*\bpl-date\b[^"\']*["\'][^>]*>(.*?)</div>~is',$body,$dateBlock);
    $anchorId='evento-'.trim(preg_replace('/[^a-z0-9]+/','-',norm($r['title'].' '.plzPublicText($dateBlock[1]??'').' '.$tag))??'','-');
    if(preg_match('~\bid=["\'](evento-[a-z0-9-]+)["\']~i',$attrs,$id))$anchorId=$id[1];
    $blocked=preg_match('/(?:data-pl-event-status=["\'](?:CANCELADO|ADIADO|ESGOTADO)|class=["\'][^"\']*\bpl-cancel\b)/i',$attrs)
        ||preg_match('~class=["\'][^"\']*pl-(?:free|paid)[^"\']*["\'][^>]*>\s*(?:ingressos?\s+)?esgotados?[.!]?\s*</~i',$body);
    preg_match_all('~<p\b([^>]*)>(.*?)</p>~is',$body,$paras,PREG_SET_ORDER);
    $details=[];$price='';
    foreach($paras as $p){$t=plzPublicText($p[2]);if($t==='')continue;if(preg_match('/\bpl-(?:free|paid)\b/i',$p[1])){$price=$t;continue;}if(preg_match('/\bpl-fonte\b/i',$p[1]))continue;$details[]=$t;}
    return ['date'=>$date->format('Y-m-d'),'city'=>$tag,'title'=>$r['title'],'text'=>$r['text'],'details'=>mb_substr(implode(' ',$details),0,950),'price'=>mb_substr($price,0,120),'anchor'=>$anchorId,'blocked'=>(bool)$blocked];
}
function plzPublicEventContext(string $q,string $prior,DateTimeImmutable $now,?array &$eventRefs=null):string {
    $eventRefs=[];
    $wanted=plzPublicWantedDate($q,$now)??plzPublicWantedDate($prior,$now);$today=$now->format('Y-m-d');$terms=plzTerms($q.' '.$prior);
    $rows=[];$cancelled=[];$seen=[];$available=0;
    foreach(['shows.html','agenda.html'] as $file){
        $html=plzPublicRead($file);$anchor=plzPublicAnchor($html);if(!$anchor)continue;$available++;
        foreach(plzPublicArticles($html) as $r){
            if(preg_match('/\b(?:pl-cancel|cancelado-card|adiado-card)\b/i',$r['attrs'])){$cancelled[]=mb_substr($r['text'],0,620);continue;}
            $item=plzPublicEventRow($r,$anchor);if(!$item)continue;
            $key=$item['date'].'|'.norm($item['city'].' '.$item['title']);if(isset($seen[$key]))continue;$seen[$key]=true;
            $s=0;foreach($terms as $term)if(str_contains(' '.norm($item['city'].' '.$item['title'].' '.$item['text']).' ',' '.$term.' '))$s++;
            $item['score']=$s;$item['source']=$file;$rows[]=$item;
        }
    }
    if(!$available)return 'AGENDA PÚBLICA: fonte não disponível; não afirmar ausência de eventos.';
    $eligible=array_values(array_filter($rows,static fn($r)=>$wanted?$r['date']===$wanted->format('Y-m-d'):$r['date']>=$today));
    usort($eligible,static fn($a,$b)=>($b['score']<=>$a['score'])?:strcmp($a['date'],$b['date']));
    $out='AGENDA E SHOWS PUBLICADOS (data local, programação anunciada; não confirma presença, execução ou ausência fora da lista). ';
    if($wanted)$out.='Data solicitada: '.$wanted->format('d/m/Y').'. '.count($eligible).' registros publicados para essa data. ';
    foreach(array_slice($eligible,0,12) as $row){
        $tag='';
        if($row['source']==='shows.html'&&!$row['blocked']&&$row['date']>=$today&&preg_match('/^evento-[a-z0-9-]+$/D',$row['anchor'])){
            $key='E'.(count($eventRefs)+1);$eventRefs[$key]=['title'=>$row['title'],'city'=>$row['city'],'date'=>$row['date'],'details'=>$row['details'],'price'=>$row['price'],'href'=>'/shows.html?convite=1#'.$row['anchor']];$tag=' [CONVITE '.$key.']';
        }
        $out.="\n- ".$row['date'].' | '.$row['city'].' | '.$row['title'].' | '.mb_substr($row['text'],0,460).$tag;
    }
    if(!$eligible)$out.="\nNenhum evento encontrado nessa data/recorte nas fontes disponíveis. Não dizer que não há evento na região; apenas não confirmado na agenda.";
    // Cancelamentos ficam marcados separadamente, nunca como programação ativa.
    foreach(array_slice($cancelled,0,4) as $row)$out.="\n- CANCELADO/ADIADO (não listar como ativo; verificar nova data): ".$row;
    return mb_substr($out,0,4800);
}
function plzPublicHoro(string $q,string $prior,DateTimeImmutable $now):string {
    $html=plzPublicRead('horoscopo.html');$n=norm($q);$p=norm($prior);
    if(!preg_match('~class=["\']horo-date["\'][^>]*>\s*(\d{2}/\d{2}/\d{4})~i',$html,$d))return 'HORÓSCOPO: edição não disponível.';
    $anchor=plzPublicDate($d[1],$now);if(!$anchor)return 'HORÓSCOPO: data de edição ausente.';
    $wanted=plzPublicWantedDate($q,$now)??plzPublicWantedDate($prior,$now)??$now->setTime(0,0);
    if($wanted->format('Y-m-d')===$anchor->format('Y-m-d'))$day='hoje';
    elseif($wanted->format('Y-m-d')===$anchor->modify('+1 day')->format('Y-m-d'))$day='amanha';
    else return 'HORÓSCOPO: publicação atual de '.$anchor->format('d/m/Y').' e dia seguinte; data solicitada '.$wanted->format('d/m/Y').' não disponível. Não invente previsão.';
    $signs=['aries','touro','gemeos','cancer','leao','virgem','libra','escorpiao','sagitario','capricornio','aquario','peixes'];
    $target=array_values(array_filter($signs,static fn($s)=>preg_match('/\b'.$s.'\b/',$n)));
    if(!$target)$target=array_values(array_filter($signs,static fn($s)=>preg_match('/\b'.$s.'\b/',$p)));
    if(!$target)return 'HORÓSCOPO DE MADAME ASTRA: data '.$wanted->format('d/m/Y').'; doze signos publicados. Se o leitor não indicar signo, pergunte qual. Entretenimento, não uma previsão factual.';
    $out='HORÓSCOPO DE MADAME ASTRA — entretenimento — '.$wanted->format('d/m/Y').':';
    foreach(plzPublicArticles($html) as $r)foreach($target as $s)if(str_contains($r['attrs'],'signo-'.$day.'-'.$s.'"'))$out.="\n- ".mb_substr($r['text'],0,1250);
    return mb_substr($out,0,3500);
}
function plzPublicCityKeys(string $q,string $prior):array {
    $cities=['balneario arroio do silva'=>'arroio-do-silva','arroio do silva'=>'arroio-do-silva','balneario gaivota'=>'gaivota','gaivota'=>'gaivota','passo de torres'=>'passo-de-torres','santa rosa do sul'=>'santa-rosa-do-sul','sao joao do sul'=>'sao-joao-do-sul','jacinto machado'=>'jacinto-machado','morro grande'=>'morro-grande','praia grande'=>'praia-grande','timbe do sul'=>'timbe-do-sul','ararangua'=>'ararangua','criciuma'=>'criciuma','ermo'=>'ermo','maracaja'=>'maracaja','meleiro'=>'meleiro','sombrio'=>'sombrio','torres'=>'torres','turvo'=>'turvo'];
    foreach([$q,$prior] as $input){$n=' '.norm($input).' ';$keys=[];foreach($cities as $name=>$key)if(str_contains($n,' '.$name.' ')){$keys[]=$key;$n=str_replace(' '.$name.' ',' ',$n);}if($keys)return array_slice(array_values(array_unique($keys)),0,2);}
    return ['sombrio','gaivota'];
}
function plzPublicWeatherFetch(string $city,DateTimeImmutable $now):array {
    // Mesmo cache e fonte do Tempo oficial. Não cria nova origem nem contorna limites.
    $path=dirname(__DIR__,2).'/portal-tempo-cache-v2/'.$city.'.json';
    $cache=is_readable($path)?json_decode((string)file_get_contents($path),true):null;
    if(is_array($cache)&&($cache['expires']??0)>$now->getTimestamp()&&is_array($cache['data']??null)){
        $data=$cache['data'];$data['portal_retrieved_at']=gmdate('c',(int)($cache['saved']??0));$data['portal_stale']=false;return $data;
    }
    if(!function_exists('curl_init'))return [];
    $ch=curl_init('https://portal.livresom.com/tempo-api.php?city='.rawurlencode($city));
    curl_setopt_array($ch,[CURLOPT_RETURNTRANSFER=>true,CURLOPT_CONNECTTIMEOUT=>2,CURLOPT_TIMEOUT=>5,CURLOPT_FOLLOWLOCATION=>false,CURLOPT_SSL_VERIFYPEER=>true,CURLOPT_SSL_VERIFYHOST=>2]);
    $raw=curl_exec($ch);$status=(int)curl_getinfo($ch,CURLINFO_RESPONSE_CODE);curl_close($ch);
    $data=$status===200&&is_string($raw)?json_decode($raw,true):null;return is_array($data)?$data:[];
}
function plzPublicWeather(string $q,string $prior,DateTimeImmutable $now):string {
    $wanted=plzPublicWantedDate($q,$now)??plzPublicWantedDate($prior,$now);$symbols=['clearsky'=>'céu limpo','fair'=>'poucas nuvens','partlycloudy'=>'parcialmente nublado','cloudy'=>'nublado','rain'=>'chuva','lightrain'=>'chuva fraca','heavyrain'=>'chuva forte','rainshowers'=>'pancadas de chuva','lightrainshowers'=>'pancadas fracas','heavyrainshowers'=>'pancadas fortes','fog'=>'neblina'];
    $out='TEMPO DO PORTAL — MET Norway, previsão por modelo (não medição de estação). Não confunda previsão com observação.';
    foreach(plzPublicCityKeys($q,$prior) as $city){
        $data=plzPublicWeatherFetch($city,$now);$meta=$data['properties']['meta']??[];$stamp=strtotime($meta['updated_at']??'');
        $rows=$data['properties']['timeseries']??[];$n=$now->getTimestamp();
        if(!$stamp||$stamp>$n+300||$stamp<$n-86400||!is_array($rows)||!$rows){$out.="\n- ".$city.': previsão atual indisponível. Não invente temperatura.';continue;}
        $day=($wanted??$now)->format('Y-m-d');$points=[];$nearest=null;$distance=PHP_INT_MAX;
        foreach($rows as $row){$ts=strtotime($row['time']??'');$inst=$row['data']['instant']['details']??[];if(!$ts||!is_numeric($inst['air_temperature']??null))continue;
            $local=(new DateTimeImmutable('@'.$ts))->setTimezone($now->getTimezone());
            if($local->format('Y-m-d')!==$day)continue;
            if($ts<$n-3600)continue;
            $symbol=(string)($row['data']['next_1_hours']['summary']['symbol_code']??$row['data']['next_6_hours']['summary']['symbol_code']??'');
            $symbol=preg_replace('/_(?:day|night|polartwilight)$/','',$symbol)??'';
            $rain=$row['data']['next_1_hours']['details']['precipitation_amount']??null;
            $point=['t'=>$local->format('d/m H:i'),'temp'=>(float)$inst['air_temperature'],'symbol'=>$symbols[$symbol]??$symbol,'rain'=>is_numeric($rain)?(float)$rain:null];
            $points[]=$point;if(abs($ts-$n)<$distance){$distance=abs($ts-$n);$nearest=$point;}
        }
        if(!$points){$out.="\n- ".$city.': sem previsão válida para '.$day;continue;}
        $temps=array_column($points,'temp');$out.="\n- ".$city.' | '.$day.' | dados emitidos '.(new DateTimeImmutable('@'.$stamp))->setTimezone($now->getTimezone())->format('d/m H:i').($data['portal_stale']??false?' (cache, atualização indisponível)':'').' | faixa nos horários disponíveis '.min($temps).'–'.max($temps).' °C';
        if($nearest&&$day===$now->format('Y-m-d')&&$distance<=7200)$out.=' | previsão próxima de agora: '.$nearest['t'].' '.$nearest['temp'].' °C, '.$nearest['symbol'];
        foreach(array_slice($points,0,10) as $p)$out.=' | '.$p['t'].' '.$p['temp'].' °C '.$p['symbol'].($p['rain']!==null?' chuva 1h '.$p['rain'].' mm':'');
    }
    return mb_substr($out,0,4000);
}
function plzPublicOther(string $q,string $prior):string {
    $sections=['utilidade.html'=>'utilidade publica servico telefone emergencia saude hospital posto upa documentos atendimento coleta lixo agua energia iptu','praias-mares-transito.html'=>'praia mar mares mare transito balneabilidade banho guarda vidas estrada rodovia','videos.html'=>'video videos reportagem assistir tv amesc televisao','tv-amesc.html'=>'tv amesc televisao video videos','colunistas.html'=>'coluna colunista colunistas pimentel franco maikon opiniao','franco.html'=>'franco coluna comentario opiniao','pimentel.html'=>'pimentel coluna comentario opiniao','maikon.html'=>'maikon coluna opiniao','sobre.html'=>'sobre historia portal livresom maikon','contato.html'=>'contato telefone whatsapp email redacao','anuncie.html'=>'anunciar anuncio anunciante publicidade patrocinio comercial','expediente.html'=>'expediente equipe redacao responsavel editor','correcoes.html'=>'correcao corrigir noticia','privacidade.html'=>'privacidade dados pessoais lgpd historico','transparencia-ia.html'=>'transparencia inteligencia artificial muse ia','autor-maikon-cristian.html'=>'maikon cristian machado autor locutor cantor biografia','salvetti-gaivota.html'=>'salvetti','internet-globo-on.html'=>'globo on internet','cidades.html'=>'cidades municipio amesc regiao'];
    $terms=plzTerms($q.' '.$prior);$out=[];if(!$terms)return '';
    foreach($sections as $file=>$keys){$hit=0;foreach($terms as $term)if(str_contains(' '.norm($keys).' ',' '.$term.' '))$hit+=2;
        $raw=plzPublicRead($file);if(!$raw)continue;
        $rows=plzPublicArticles($raw);
        if(!$rows){preg_match('~<main\b[^>]*>(.*?)</main>~is',$raw,$m);$body=plzPublicText($m[1]??'');if($body)$rows=[['title'=>$file,'text'=>$body]];}
        foreach($rows as $row){
            $text=norm($row['title'].' '.$row['text']);$score=$hit;
            foreach($terms as $term)if(str_contains(' '.$text.' ',' '.$term.' '))$score+=str_contains(' '.norm($row['title']).' ',' '.$term.' ')?5:2;
            if($score>=4)$out[]=['score'=>$score,'text'=>$file.' | '.mb_substr($row['text'],0,650)];
        }
    }
    // Catálogo público da TV AMESC; não abrir vídeos externos nem conteúdo privado.
    $tvPath=__DIR__.'/tv-amesc.json';
    if(is_readable($tvPath)){
        $tv=json_decode((string)file_get_contents($tvPath,false,null,0,2000000),true);
        foreach(array_slice(is_array($tv['items']??null)?$tv['items']:[],0,400) as $v){
            if(!is_array($v)||($v['available']??true)===false)continue;
            $title=(string)($v['title']??'');$body=$title.' | '.($v['city']??'').' | '.($v['published']??'').' | Fonte: '.($v['source']??'');
            $score=0;foreach($terms as $term){if(in_array($term,['video','videos','televisao','tv'],true))$score+=2;elseif(str_contains(' '.norm($body).' ',' '.$term.' '))$score+=4;}
            if($score>=4)$out[]=['score'=>$score,'text'=>'TV AMESC | '.mb_substr($body,0,520)];
        }
    }
    // Colunas públicas vinculadas nas páginas oficiais; lista restrita a slugs de colunas.
    $links=[];
    foreach(['maikon.html','franco.html','pimentel.html','colunistas.html'] as $page)
        if(preg_match_all('~href=["\'](/(?:maikon|franco|pimentel)/coluna-[a-z0-9-]+\.html)["\']~i',plzPublicRead($page),$m))foreach($m[1] as $url)$links[$url]=true;
    foreach(array_slice(array_keys($links),0,40) as $url){
        $path=__DIR__.$url;if(!is_file($path))continue;
        $raw=(string)file_get_contents($path,false,null,0,160000);
        preg_match('~<main\b[^>]*>(.*?)</main>~is',$raw,$m);if(!$m)continue;
        $body=plzPublicText($m[1]);$score=0;
        foreach($terms as $term)if(str_contains(' '.norm($body).' ',' '.$term.' '))$score+=4;
        if($score>=4)$out[]=['score'=>$score,'text'=>'COLUNA — '.mb_substr($body,0,850)];
    }
    usort($out,static fn($a,$b)=>$b['score']<=>$a['score']);
    return $out?'OUTROS CONTEÚDOS PÚBLICOS (respeite as datas, não trate texto histórico como atualização de hoje):'."\n".implode("\n",array_column(array_slice($out,0,5),'text')):'';
}
function plzPublicBareSign(string $q):?string {
    $n=trim(preg_replace('/\s+/',' ',norm($q))??'');
    $signs=['aries','touro','gemeos','cancer','leao','virgem','libra','escorpiao','sagitario','capricornio','aquario','peixes'];
    if(in_array($n,$signs,true))return $n;
    if(preg_match('/^(?:hoje |hj |amanha )?('.implode('|',$signs).')(?: hoje| hj| amanha)?(?: por favor)?$/D',$n,$m))return $m[1];
    return null;
}
function plzPublicContext(string $q,array $turns,?DateTimeImmutable $now=null,?array &$eventRefs=null):string {
    $eventRefs=[];
    $now??=new DateTimeImmutable('now',new DateTimeZone('America/Sao_Paulo'));
    $prev=$turns?($turns[count($turns)-1]['question']??''):'';
    if(count($turns)>1&&mb_strlen($prev)<50)$prev.=' '.($turns[count($turns)-2]['question']??'');
    $n=norm($q);$p=norm($prev);$parts=[];$bare=plzPublicBareSign($q);$priorBare=$turns?plzPublicBareSign((string)($turns[count($turns)-1]['question']??'')):null;if(!$priorBare&&count($turns)>1&&mb_strlen((string)($turns[count($turns)-1]['question']??''))<50)$priorBare=plzPublicBareSign((string)($turns[count($turns)-2]['question']??''));
    $event='~\b(?:show\w*|agenda|eventos?|festas?|festival|musica ao vivo|baile|reveillon|carnaval|bellatorres|mailing|o que tem|pra fazer|para fazer|banda|dupla|cantor|tocar|apresentacao musical)\b~';
    $horo='~\b(?:horoscopo|signo|madame astra|sou de aries|sou de touro|sou de gemeos|sou de cancer|sou de leao|sou de virgem|sou de libra|sou de escorpiao|sou de sagitario|sou de capricornio|sou de aquario|sou de peixes)\b~';
    $weather='~\b(?:previsao do tempo|tempo hoje|tempo em|tempo para|tempo agora|tempo la|clima|temperatura|graus|chuva|chove\w*|calor|frio|vento\w*|temporal|sol|tempo amanha|como esta o tempo|como vai estar o tempo)\b~';
    $follow=mb_strlen($q)<90&&!preg_match($event.'u',$n)&&!preg_match($horo.'u',$n)&&!preg_match($weather.'u',$n);
    if(preg_match($event.'u',$n)||($follow&&preg_match($event.'u',$p)))$parts[]=plzPublicEventContext($q,$follow?$prev:'',$now,$eventRefs);
    if($bare||preg_match($horo.'u',$n)||($follow&&($priorBare||preg_match($horo.'u',$p))))$parts[]=plzPublicHoro($q,$prev,$now);
    if(preg_match($weather.'u',$n)||preg_match('/^(?:qual (?:e|eh) o |como (?:esta|ta) o )?tempo[ ?]*$/',$n)||($follow&&preg_match($weather.'u',$p)))$parts[]=plzPublicWeather($q,$follow?$prev:'',$now);
    $other=plzPublicOther($q,$follow?$prev:'');if($other!=='')$parts[]=$other;
    return mb_substr(implode("\n\n",array_filter($parts)),0,7200);
}
function plzPublicConfirmedSign(string $q,array $turns):?string {
    $signs=['aries','touro','gemeos','cancer','leao','virgem','libra','escorpiao','sagitario','capricornio','aquario','peixes'];
    $n=trim(norm($q));$prior=$turns?end($turns):[];$p=norm(($prior['question']??'').' '.($prior['answer']??''));
    $previousBare=plzPublicBareSign((string)($prior['question']??''));if(!$previousBare&&count($turns)>1&&preg_match('/^(?:sim|isso|correto|olhe de novo|olha de novo|confere|verifica|confira novamente|tenta de novo)[ ]*$/',trim(norm((string)($prior['question']??'')))))$previousBare=plzPublicBareSign((string)($turns[count($turns)-2]['question']??''));
    $topic=static fn($v)=>preg_match('/\b(?:horoscopo|signo|madame astra)\b/',$v)===1;
    $find=static fn($v)=>array_values(array_filter($signs,static fn($s)=>preg_match('/\b'.$s.'\b/',$v)));
    $explicit=$find($n);
    if(($bare=plzPublicBareSign($q))!==null)return $bare;
    if(count($explicit)===1&&($topic($n)||$topic($p)||preg_match('/\b(?:sou de|meu signo e)\b/',$n)))return $explicit[0];
    if(count($explicit)>1)return null;
    if(($topic($p)||$previousBare!==null)&&preg_match('/^(?:sim|isso|correto|amanha|e amanha|hoje|e hoje|quero ouvir|manda o audio|olhe de novo|olha de novo|confere|verifica|confira novamente|tenta de novo)[ ]*$/',$n)){
        if($previousBare)return $previousBare;$priorSigns=$find($p);if(count($priorSigns)===1)return $priorSigns[0];
    }
    return null;
}
function plzPublicHoroMedia(string $q,array $turns,?DateTimeImmutable $now=null):?array {
    $now??=new DateTimeImmutable('now',new DateTimeZone('America/Sao_Paulo'));$sign=plzPublicConfirmedSign($q,$turns);
    if(!$sign)return null;
    $prior=$turns?end($turns):[];$day=(plzPublicWantedDate($q,$now)??plzPublicWantedDate((string)($prior['question']??''),$now)??$now)->format('Y-m-d');$page=plzPublicRead('horoscopo.html');if(!preg_match('~class=["\']horo-date["\'][^>]*>\s*(\d{2}/\d{2}/\d{4})~i',$page,$m))return null;$edition=plzPublicDate($m[1],$now);if(!$edition||!in_array($day,[$edition->format('Y-m-d'),$edition->modify('+1 day')->format('Y-m-d')],true))return null;$path=__DIR__.'/horoscopo-audio.json';
    $d=is_readable($path)?json_decode((string)file_get_contents($path),true):null;if(!is_array($d))return null;
    $e=($d['edition']??null)===$day?$d:((($d['amanha']['edition']??null)===$day)?$d['amanha']:[]);
    $r=$e['signs'][$sign]??[];$src=$r['src']??null;
    if(!is_string($src)||!preg_match('~^/audios/horoscopo/'.preg_quote($day,'~').'/'.preg_quote($sign,'~').'(?:-v\d+)?\.mp3$~D',$src)||!is_file(__DIR__.$src))return null;
    $names=['aries'=>'Áries','touro'=>'Touro','gemeos'=>'Gêmeos','cancer'=>'Câncer','leao'=>'Leão','virgem'=>'Virgem','libra'=>'Libra','escorpiao'=>'Escorpião','sagitario'=>'Sagitário','capricornio'=>'Capricórnio','aquario'=>'Aquário','peixes'=>'Peixes'];
    return ['kind'=>'horoscope','title'=>'Horóscopo de '.$names[$sign].' — '.substr($day,8,2).'/'.substr($day,5,2),'src'=>$src];
}
function plzPublicNewsMedia(string $scope,string $slug,string $title,string $candidate=''):?array {
    if(!preg_match('/^[a-z0-9-]+$/D',$slug))return null;
    $dir=$scope==='Regional'?'noticias':'brasil-e-mundo';
    $file=__DIR__.'/'.$dir.'/'.$slug.'.html';
    if(!is_file($file))return null;
    // Prefira a narração canônica da própria matéria; não adivinhe caminho pelo slug.
    $html=(string)file_get_contents($file,false,null,0,200000);
    if(preg_match('~<meta\b[^>]*(?:name|property)=["\']portal:audio["\'][^>]*content=["\']([^"\']+)["\']~i',$html,$m))$candidate=html_entity_decode($m[1],ENT_QUOTES|ENT_HTML5,'UTF-8');
    elseif(preg_match('~<meta\b[^>]*content=["\']([^"\']+)["\'][^>]*(?:name|property)=["\']portal:audio["\']~i',$html,$m))$candidate=html_entity_decode($m[1],ENT_QUOTES|ENT_HTML5,'UTF-8');
    if($candidate===''){
        static $home=null;if($home===null){$p=__DIR__.'/home-audio.json';$home=is_readable($p)?json_decode((string)file_get_contents($p),true):[];}
        $candidate=(string)($home[$slug]['src']??'');
    }
    $candidate=preg_replace('~^https://portal\.livresom\.com~','',$candidate)??'';
    if(!preg_match('~^/audios/[a-zA-Z0-9_/-]+\.mp3$~D',$candidate)||!is_file(__DIR__.$candidate))return null;
    return ['kind'=>'news','title'=>mb_substr($title,0,220),'src'=>$candidate];
}

// A previsão diária de um signo confirmado é uma transcrição editorial publicada,
// não conteúdo gerado pelo modelo. Dispensa a chamada paga e evita omitir texto/áudio.
function plzPublicHoroDirect(string $q,array $turns,?DateTimeImmutable $now=null):?array {
    $now??=new DateTimeImmutable('now',new DateTimeZone('America/Sao_Paulo'));
    $sign=plzPublicConfirmedSign($q,$turns);if(!$sign)return null;
    $n=trim(norm($q));
    if(preg_match('/\b(?:combina|compatibilidade|nasci|nascimento|caracteristica\w*|personalidade|noticia\w*|tempo|clima|chuva|show\w*|evento\w*|praia\w*|transito|iptu|portalzinho|maikon|telemensagem|cancer de pele)\b/',$n))return null;
    $isDaily=plzPublicBareSign($q)!==null||preg_match('/\b(?:horoscopo|signo|meu signo e|sou de)\b/',$n)||preg_match('/^(?:sim|isso|correto|amanha|e amanha|hoje|e hoje|quero ouvir|manda o audio|olhe de novo|olha de novo|confere|verifica|confira novamente|tenta de novo)[ ]*$/',$n);
    if(!$isDaily)return null;
    $html=plzPublicRead('horoscopo.html');
    if(!preg_match('~class=["\']horo-date["\'][^>]*>\s*(\d{2}/\d{2}/\d{4})~i',$html,$m))return null;
    $edition=plzPublicDate($m[1],$now);if(!$edition)return null;
    $prior=$turns?end($turns):[];
    $wanted=plzPublicWantedDate($q,$now)??plzPublicWantedDate((string)($prior['question']??''),$now)??$now->setTime(0,0);
    $day=$wanted->format('Y-m-d');
    $prefix=$day===$edition->format('Y-m-d')?'hoje':($day===$edition->modify('+1 day')->format('Y-m-d')?'amanha':null);
    if(!$prefix)return null;
    foreach(plzPublicArticles($html) as $r){
        if(!str_contains($r['attrs'],'signo-'.$prefix.'-'.$sign.'"'))continue;
        $body=$r['body'];$out=['Horóscopo de '.$r['title'].' — '.$wanted->format('d/m/Y')];
        if(preg_match('~<p\b[^>]*class=["\']horo-abertura["\'][^>]*>(.*?)</p>~is',$body,$a))$out[]=plzPublicText($a[1]);
        if(preg_match_all('~<section\b[^>]*class=["\'][^"\']*horo-sec[^"\']*["\'][^>]*>\s*<h4[^>]*>(.*?)</h4>\s*<p[^>]*>(.*?)</p>~is',$body,$sets,PREG_SET_ORDER))
            foreach($sets as $set)$out[]=plzPublicText($set[1]).': '.plzPublicText($set[2]);
        if(preg_match('~<p\b[^>]*class=["\']horo-sorte["\'][^>]*>(.*?)</p>~is',$body,$luck))$out[]=plzPublicText($luck[1]);
        if(count($out)<4)return null;
        $out[]='Madame Astra · Portal LivreSom. Horóscopo é entretenimento.';
        $media=plzPublicHoroMedia($q,$turns,$now);
        if(!$media)$out[]='A narração oficial ainda não está disponível para esta edição.';
        return ['text'=>implode("\n\n",$out),'media'=>$media?[$media]:[],'source'=>'published_horoscope'];
    }
    return null;
}
