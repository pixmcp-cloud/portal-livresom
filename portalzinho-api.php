<?php
// Portalzinho — proxy server-side (Muse, 2026-12-26, ordem do Maikon).
// A chave da Meta Model API NUNCA fica neste arquivo nem no frontend:
// vem de getenv('PORTALZINHO_API_KEY') ou do arquivo privado FORA do
// repositório/public_html: /home/u919125494/domains/livresom.com/portalzinho-config.php
// retornando ['api_key' => '...', 'model' => 'muse-spark-1.3'].
// Sem chave, responde só com o conteúdo já publicado (noticias.json).
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: private, no-store');
header('X-Content-Type-Options: nosniff');
function out(int $code, array $data): void { http_response_code($code); echo json_encode($data, JSON_UNESCAPED_UNICODE); exit; }
$method=($_SERVER['REQUEST_METHOD']??'');
$historyRequest=$method==='GET'&&($_GET['action']??'')==='history';
if(!$historyRequest&&($method!=='POST'||isset($_GET['action'])))out(405,['accepted'=>false,'text'=>'Método não permitido.']);
$origin=$_SERVER['HTTP_ORIGIN']??'';
if($origin!==''&&$origin!=='https://portal.livresom.com')out(403,['accepted'=>false,'text'=>'Origem não autorizada.']);
define('PLZ_AUTH_CONTEXT',true);
require __DIR__.'/portalzinho-auth.php';
require __DIR__.'/portalzinho-conversa.php';
$base=plzPrivateBase();
try{
    foreach(['bootstrap.php','conta.php','google-gis.php'] as $file)if(!is_readable($base.'/'.$file))throw new RuntimeException('Sessão indisponível.');
    require $base.'/bootstrap.php';require $base.'/conta.php';require $base.'/google-gis.php';
    headers_private();ls_session($cfg);
    [$sub,$csrf,$plzName,$plzLimit]=plzIdentity($cfg);
    // The session bootstrap may set headers. Explicitly preserve private JSON.
    header('Content-Type: application/json; charset=utf-8');
    header('Cache-Control: private, no-store');
    header('X-Content-Type-Options: nosniff');
    if($sub===null||$csrf===null)out(401,['accepted'=>false,'logged_in'=>false,'text'=>'Pra conversar comigo, faça o login aqui!']);
    if(!$historyRequest&&(!is_string($_SERVER['HTTP_X_LS_CSRF']??null)||!hash_equals($csrf,$_SERVER['HTTP_X_LS_CSRF'])))out(403,['accepted'=>false,'text'=>'Sessão inválida. Abra o Portalzinho novamente.']);
    $logDir=plzLogDir($base,__DIR__);
    if($historyRequest)out(200,['logged_in'=>true,'csrf'=>$csrf,'name'=>$plzName,'voice_available'=>plzVoiceReady()]+plzLogHistory($logDir,$sub,$plzLimit));
}catch(Throwable $e){out(503,['accepted'=>false,'text'=>'A conta está temporariamente indisponível.']);}
function plzAsk(string $kind,string $question,callable $answer,?string $fixedPhrase=null,array $extra=[]):void {
    global $logDir,$sub,$plzLimit;
    try{$reserved=plzReserve($logDir,$sub,$kind,$question,$plzLimit);}
    catch(Throwable $e){out(503,['accepted'=>false,'text'=>'Histórico temporariamente indisponível.']);}
    if($reserved['id']===null)out(429,['accepted'=>false,'text'=>PLZ_QUOTA_TEXT,'daily_count'=>$reserved['daily_count'],'daily_limit'=>$reserved['daily_limit']]);
    $ok=true;
    try{
        $text=(string)$answer();
    }catch(Throwable $e){$ok=false;$text='Ih, deu um probleminha por aqui. Vamos tentar de novo?';}
    try{$summary=plzFinish($logDir,$sub,$reserved['id'],$text,$plzLimit);}
    catch(Throwable $e){out(503,['accepted'=>false,'text'=>'Não foi possível salvar sua pergunta e resposta.']);}
    $promo=false;
    out($ok?200:503,['accepted'=>$ok,'text'=>$text,'daily_count'=>$summary['daily_count'],'daily_limit'=>$summary['daily_limit'],'allowPromo'=>$promo]+($ok&&$fixedPhrase!==null?['fixedPhrase'=>$fixedPhrase]:[])+($ok?$extra:[]));
}

function plzCleanKey(string $k): string {
    // Colagem manual pode trazer espaco, quebra de linha ou aspas em volta.
    $k = trim($k);
    $k = trim($k, "\"' \t\r\n");
    if ($k === 'COLE_A_CHAVE_AQUI') return '';
    return $k;
}
function cfg(): array {
    // Doc oficial (dev.meta.ai/docs/authentication): chave comeca com LLM_
    // e vai em Authorization: Bearer. Env invalida nao bloqueia o arquivo.
    $key = plzCleanKey(getenv('PORTALZINHO_API_KEY') ?: '');
    if (!str_starts_with($key, 'LLM_')) $key = '';
    $model = getenv('PORTALZINHO_MODEL') ?: 'muse-spark-1.3';
    $priv = '/home/u919125494/domains/livresom.com/portalzinho-config.php';
    if ($key === '' && is_file($priv)) {
        $c = include $priv;
        if (is_array($c)) { $key = plzCleanKey((string) ($c['api_key'] ?? '')); if (!empty($c['model'])) $model = (string) $c['model']; }
    }
    return [$key, $model];
}
function norm(string $s): string {
    $s = mb_strtolower($s, 'UTF-8');
    $s = strtr($s, ['á'=>'a','à'=>'a','â'=>'a','ã'=>'a','é'=>'e','ê'=>'e','í'=>'i','ó'=>'o','ô'=>'o','õ'=>'o','ú'=>'u','ç'=>'c']);
    return preg_replace('/[^a-z0-9 ]/', ' ', $s);
}
// Pergunta específica (cidade/assunto) = resposta só daquela cidade/assunto,
// com o dado mais recente publicado (correção do Maikon, 2026-12-26 14:09).
// Bordões só para perguntas explicitamente comparativas sobre o próprio portal.
// Notícias/empresas concorrentes continuam no fluxo editorial normal.
function newsList(): array {
    $raw = @file_get_contents(__DIR__ . '/noticias.json');
    $list = $raw ? json_decode($raw, true) : [];
    return is_array($list) ? $list : [];
}
function cleanBody(array $n): string {
    $c = $n['corpo'] ?? '';
    if (is_array($c)) $c = implode('. ', array_map(fn($x) => is_string($x) ? $x : '', $c));
    $c = (string) $c;
    $c = str_replace(["['", "']", "', '", '\\n'], [' ', ' ', '. ', ' '], $c);
    return trim(preg_replace('/\s+/', ' ', $c));
}
function recentHeadlines(int $limit = 5): array {
    $now = time(); $rows = [];
    foreach (newsList() as $n) {
        if (!is_array($n) || empty($n['titulo'])) continue;
        $slug = (string) ($n['slug'] ?? '');
        if (preg_match('/^(bom-dia|resumo|telemensagem-alpha)/', $slug)) continue;
        $ts = strtotime(($n['data'] ?? '') . ' ' . ($n['hora'] ?? '00:00')) ?: 0;
        if (preg_match('/atualizado (?:as|às) (\d{1,2}):(\d{2})/u', (string) ($n['label'] ?? ''), $m))
            $ts = max($ts, strtotime(($n['data'] ?? '') . ' ' . $m[1] . ':' . $m[2]) ?: 0);
        if ($ts <= 0 || $ts < $now - 3 * 86400) continue;
        $rows[] = [$ts, $n];
    }
    usort($rows, fn($a, $b) => $b[0] <=> $a[0]);
    return array_map(fn($x) => $x[1], array_slice($rows, 0, $limit));
}
function plzApiLog(array $row): void {
    global $logDir;
    if (!is_string($logDir ?? null) || $logDir === '') return;
    $row = ['ts' => date('c')] + $row;
    @file_put_contents($logDir . '/api-diagnostico.log', json_encode($row, JSON_UNESCAPED_UNICODE) . "\n", FILE_APPEND | LOCK_EX);
}
function metaChat(string $key, string $model, array $messages, int $attempt = 1): ?string {
    // Muse Spark e modelo de raciocinio (padrao "high"): com teto de 220
    // tokens o raciocinio consumia tudo e o conteudo voltava vazio
    // (finish_reason=length), caindo no fallback local sem ninguem ver.
    // Correcao 2026-12-26: reasoning_effort medium (ordem do Maikon 17:12,
    // "ela tem q ser mais inteligente") + teto folgado; a resposta
    // curta e garantida pelo prompt, nao pelo corte de tokens.
    $body = json_encode(['model' => $model, 'messages' => $messages,
        'max_completion_tokens' => 1400, 'reasoning_effort' => 'medium']);
    $ch = curl_init('https://api.meta.ai/v1/chat/completions');
    curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 30,
        CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'Authorization: Bearer ' . $key],
        CURLOPT_POSTFIELDS => $body]);
    $t0 = microtime(true);
    $resp = curl_exec($ch);
    $code = curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
    $err = curl_error($ch);
    curl_close($ch);
    $ms = (int) round((microtime(true) - $t0) * 1000);
    $d = is_string($resp) ? json_decode($resp, true) : null;
    $text = is_array($d) ? ($d['choices'][0]['message']['content'] ?? null) : null;
    $ok = $code === 200 && is_string($text) && trim($text) !== '';
    plzApiLog(['model' => $model, 'attempt' => $attempt, 'http' => $code, 'ms' => $ms, 'ok' => $ok,
        'key_llm' => str_starts_with($key, 'LLM_'), 'key_len' => strlen($key),
        'finish' => is_array($d) ? ($d['choices'][0]['finish_reason'] ?? null) : null,
        'usage' => is_array($d) ? ($d['usage'] ?? null) : null,
        'error' => $ok ? null : mb_substr((string) (is_array($d) ? ($d['error']['message'] ?? $d['error']['code'] ?? '') : $err), 0, 300)]);
    return $ok ? trim($text) : null;
}
// Ordem do Maikon (2026-12-26 14:26): sem link na conversa — a informação
// fica ali dentro. Trava mecânica: qualquer URL que escape é removida.
function stripLinks(string $t): string {
    // Frase de processo nunca vira balao (correcao do Maikon, 2026-12-26 17:11).
    $t = preg_replace('/\b(?:Escrevi sua resposta aqui embaixo|Respondi você\. Está aqui embaixo|Já te respondi aqui embaixo|Pode conferir, escrevi tudo aqui|Prontinho, deixei a resposta aqui|Deixei tudinho por escrito aqui|Olha só, a resposta está logo aqui|A resposta é essa aí|Tá aí a sua resposta|Aqui está o que eu sei sobre isso|Claro, respondido)!?\.?\s*/iu', '', $t);
    $t = preg_replace('#\s*(?:Vem ver comigo|Veja|Confira|Leia mais)\s*:\s*https?://\S+#iu', '', $t);
    $t = preg_replace('#https?://\S+#iu', '', $t);
    $t = preg_replace('#\b(?:www\.|portal\.livresom\.com)\S*#iu', '', $t);
    $t = preg_replace('/\s+([.!?])/', '$1', $t);
    return trim(preg_replace('/\s{2,}/', ' ', $t));
}
// Ordem direta do Maikon (2026-12-26 17:26): parar de programar camadas
// deterministicas em volta — deixar a API inteligente conversar. Toda
// pergunta vai direto pra API com identidade curta, conversa anterior e
// o conteudo publicado recente da regiao. Sem classificador de intencao,
// sem fato forcado, sem fallback com manchete. Mantem so: login, limite
// diario, sem link na resposta, chave no servidor.
function answerText(string $q, ?array $ctx = null): string {
    [$key, $model] = cfg();
    if ($key === '') {
        plzApiLog(['model' => $model, 'http' => 0, 'ok' => false, 'error' => 'sem chave no servidor (arquivo privado/ambiente)']);
        return 'Ih, tropecei aqui 👀 Pergunta de novo que eu conto.';
    }
    $facts = '';
    foreach (recentHeadlines(12) as $n) {
        $facts .= '- ' . $n['titulo'] . ' (' . ($n['cidade'] ?? '') . ', ' . ($n['data'] ?? '') . ' ' . ($n['hora'] ?? '') . '): '
            . mb_substr(trim((string) ($n['resumo'] ?? '') . ' ' . cleanBody($n)), 0, 500) . "\n";
    }
    // Regra unica do Maikon (2026-12-26 17:30): ser autentico e informar
    // noticias apenas do site, sem se deter em nada fora do site — a menos
    // que seja pra apurar uma noticia. Conversa livre, sem camada programada.
    $sys = 'Você é o Portalzinho, mascote interativo do Portal LivreSom, jornal do sul de Santa Catarina. Converse livre, autêntico, direto e natural, curto, em primeira pessoa. Sua única regra: informar notícias apenas do site, pelo conteúdo publicado abaixo, sem se deter em nada fora do site — a menos que seja pra apurar uma notícia. Sem link.';
    $messages = [['role' => 'developer', 'content' => $sys]];
    if (is_array($ctx) && is_string($ctx['question'] ?? null) && $ctx['question'] !== '') {
        $messages[] = ['role' => 'user', 'content' => mb_substr($ctx['question'], 0, 300)];
        if (is_string($ctx['answer'] ?? null) && $ctx['answer'] !== '')
            $messages[] = ['role' => 'assistant', 'content' => mb_substr($ctx['answer'], 0, 400)];
    }
    $messages[] = ['role' => 'user', 'content' => "Conteúdo publicado recente da região:\n$facts\nPergunta: $q"];
    $r = metaChat($key, $model, $messages, 1);
    if ($r === null) $r = metaChat($key, $model, $messages, 2);
    if ($r !== null) return $r;
    plzApiLog(['event' => 'fallback_api_fora']);
    return 'Ih, tropecei aqui 👀 Pergunta de novo que eu conto.';
}

function plzVoiceReady():bool {
    if(plzAsrDailyCap()<1)return false;
    try{[$key]=cfg();return $key!=='';}catch(Throwable $e){return false;}
}
function plzWaveSeconds(string $wav):?int {
    // Aceita unicamente WAV canônico emitido pelo cliente: RIFF, PCM16 LE, mono, 16 kHz.
    $n=strlen($wav);
    if($n<46||$n>4*1024*1024||substr($wav,0,4)!=='RIFF'||substr($wav,8,8)!=='WAVEfmt '||substr($wav,36,4)!=='data')return null;
    $h=unpack('Vriff',substr($wav,4,4));$f=unpack('Vsize/vformat/vchannels/Vrate/Vbytes/valign/vbits',substr($wav,16,20));$d=unpack('Vsize',substr($wav,40,4));
    if(!$h||!$f||!$d||$h['riff']!==$n-8||$f['size']!==16||$f['format']!==1||$f['channels']!==1||$f['rate']!==16000||$f['bytes']!==32000||$f['align']!==2||$f['bits']!==16||$d['size']!==$n-44||$d['size']%2!==0||$d['size']>61*32000)return null;
    return (int)ceil($d['size']/32000);
}
function plzAsrTransport(string $key,string $wav):array {
    $boundary='plz-'.bin2hex(random_bytes(20));
    $request=json_encode(['model'=>'muse-voice-transcribe-1.0','mode'=>'PUSH_TO_TALK','audioEncoding'=>'WAV','languageBias'=>['Portuguese'],'keywords'=>['Portalzinho','Portal LivreSom','Sombrio','Balneário Gaivota','AMESC']],JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE);
    $body='--'.$boundary."\r\n".'Content-Disposition: form-data; name="request"'."\r\n".'Content-Type: application/json'."\r\n\r\n".$request."\r\n".
        '--'.$boundary."\r\n".'Content-Disposition: form-data; name="audio"; filename="pergunta.wav"'."\r\n".'Content-Type: audio/wav'."\r\n\r\n".$wav."\r\n--".$boundary."--\r\n";
    $ch=curl_init('https://api.meta.ai/v1/asr/transcribe');
    if(!$ch)return [0,null];
    try{
        curl_setopt_array($ch,[CURLOPT_POST=>true,CURLOPT_RETURNTRANSFER=>true,CURLOPT_CONNECTTIMEOUT=>10,CURLOPT_TIMEOUT=>60,
            CURLOPT_FOLLOWLOCATION=>false,CURLOPT_HTTPHEADER=>['Authorization: Bearer '.$key,'Accept: application/json','Content-Type: multipart/form-data; boundary='.$boundary],CURLOPT_POSTFIELDS=>$body]);
        $raw=curl_exec($ch);$code=(int)curl_getinfo($ch,CURLINFO_RESPONSE_CODE);
        return [$code,is_string($raw)?$raw:null];
    }finally{curl_close($ch);}
}
function plzAsrTranscript(int $code,?string $raw):?string {
    if($code!==200||!is_string($raw)||strlen($raw)>65536)return null;
    $d=json_decode($raw,true);
    if(!is_array($d)||isset($d['error'])||!is_string($d['sessionId']??null)||trim($d['sessionId'])===''||!is_int($d['audioDurationMs']??null)||$d['audioDurationMs']<1||$d['audioDurationMs']>65000||!is_array($d['turns']??null)||!is_string($d['transcript']??null))return null;
    $q=trim(preg_replace('/\s+/u',' ',$d['transcript'])??'');
    if(mb_strlen($q)<2||mb_strlen($q)>300||!preg_match('/\p{L}/u',$q))return null;
    // ASR may report silence/unclear speech as a tag, not a spoken question.
    $n=trim(preg_replace('/\s+/',' ',norm($q)));
    if(in_array($n,['inaudivel','ininteligivel','silencio','sem fala','sem audio','audio mudo','ruido','transcricao indisponivel','pergunta por voz','nao consegui entender','nao entendi','no speech','inaudible','unintelligible','silence','audio not available'],true))return null;
    if(preg_match('/^\s*[\[\(<{].*[\]\)>}]\s*$/u',$q))return null;
    return $q;
}
function plzVoiceQuotaReply(array $summary):array {
    return ['daily_count'=>$summary['daily_count'],'daily_limit'=>$summary['daily_limit']];
}
function plzVoiceReject(int $status,string $message,?string $id=null,?bool $available=null):never {
    global $logDir,$sub,$plzLimit;
    try{
        $s=$id===null?plzLogHistory($logDir,$sub,$plzLimit):plzSettleVoice($logDir,$sub,$id,null,null,$plzLimit);
        out($status,['accepted'=>false,'text'=>$message,'code'=>'voice_failed']+plzVoiceQuotaReply($s)+($available===null?[]:['voice_available'=>$available]));
    }catch(Throwable $e){
        out(503,['accepted'=>false,'text'=>'Não consegui concluir sua pergunta por voz. Confira a cota ao abrir novamente.','code'=>'voice_failed']);
    }
}
function plzVoiceAsk(string $wav,int $seconds,?array $ctx):void {
    global $logDir,$sub,$plzLimit;
    $cap=plzAsrDailyCap();
    if($cap<1)plzVoiceReject(503,'O reconhecimento de voz ainda não está disponível. Escreva sua pergunta.',null,false);
    try{[$key]=cfg();}catch(Throwable $e){plzVoiceReject(503,'O reconhecimento de voz ainda não está disponível. Escreva sua pergunta.',null,false);}
    if($key==='')plzVoiceReject(503,'O reconhecimento de voz ainda não está disponível. Escreva sua pergunta.',null,false);
    // The recording was explicitly released for processing. Finish/refund even if UI closes.
    ignore_user_abort(true);
    try{$reserved=plzReserve($logDir,$sub,'voice','Pergunta por voz',$plzLimit);}
    catch(Throwable $e){plzVoiceReject(503,'Histórico temporariamente indisponível. Tente escrever sua pergunta.');}
    $id=$reserved['id'];
    if($id===null)out(429,['accepted'=>false,'text'=>PLZ_QUOTA_TEXT]+plzVoiceQuotaReply($reserved));
    try{
        if(!plzReserveAsrSeconds($logDir,$seconds,$cap))plzVoiceReject(503,'O limite de reconhecimento de voz do Portal foi atingido. Pode escrever sua pergunta.', $id);
        [$status,$raw]=plzAsrTransport($key,$wav);
        if($status===402){plzApiLog(['event'=>'asr','http'=>402,'ok'=>false,'error'=>'billing_not_configured']);plzVoiceReject(503,'O reconhecimento de voz está temporariamente indisponível. Escreva sua pergunta.', $id,false);}
        $q=plzAsrTranscript($status,$raw);
        plzApiLog(['event'=>'asr','http'=>$status,'ok'=>$q!==null]);
    }catch(Throwable $e){plzVoiceReject(503,'Não consegui transcrever o áudio. Tente novamente ou escreva sua pergunta.', $id);}
    if($q===null)plzVoiceReject(422,'Não consegui transcrever o que você falou. Tente novamente ou escreva sua pergunta.', $id);
    try{
        $extra=[];$fixed=null;
        $text=stripLinks(answerText($q,$ctx));
        if(!is_string($text)||trim($text)==='')throw new RuntimeException('Resposta vazia.');
        $summary=plzSettleVoice($logDir,$sub,$id,$q,$text,$plzLimit);
        if($summary['settled']!==true)throw new RuntimeException('Reserva expirada.');
    }catch(Throwable $e){plzVoiceReject(503,'Não consegui concluir a resposta. Tente escrever sua pergunta.', $id);}
    $promo=false;
    out(200,['accepted'=>true,'transcript'=>$q,'text'=>$text,'allowPromo'=>$promo]+plzVoiceQuotaReply($summary)+($fixed!==null?['fixedPhrase'=>$fixed[0]]:[])+$extra);
}
// Voz: multipart com campo audio. Texto: JSON {text} ou form text.
if(isset($_FILES['audio'])){
    $f=$_FILES['audio'];
    if(!is_array($f)||($f['error']??null)!==UPLOAD_ERR_OK||!is_string($f['tmp_name']??null)||!is_uploaded_file($f['tmp_name']))out(400,['accepted'=>false,'text'=>'Áudio inválido.']);
    if(!is_int($f['size']??null)||$f['size']<46||$f['size']>4*1024*1024)out(413,['accepted'=>false,'text'=>'Áudio inválido ou muito grande. Tente de novo, curtinho.']);
    $wav=file_get_contents($f['tmp_name']);
    if(!is_string($wav)||($seconds=plzWaveSeconds($wav))===null)out(415,['accepted'=>false,'text'=>'Não consegui converter o áudio. Tente novamente ou escreva sua pergunta.','code'=>'voice_failed']);
    $ctx=json_decode(is_string($_POST['context']??null)?$_POST['context']:'',true);
    plzVoiceAsk($wav,$seconds,is_array($ctx)?$ctx:null);
}
$raw = file_get_contents('php://input') ?: '';
$json = json_decode($raw, true);
$value=$json['text']??$_POST['text']??'';
if(!is_string($value))out(400,['accepted'=>false,'text'=>'Pergunta inválida.']);
$q=trim($value);
if ($q === '') out(400, ['accepted' => false, 'text' => 'Pergunta vazia.']);
if (mb_strlen($q) > 300) $q = mb_substr($q, 0, 300);
$ctx=is_array($json['context']??null)?$json['context']:null;
plzAsk('text',$q,static fn()=>stripLinks(answerText($q,$ctx)));
