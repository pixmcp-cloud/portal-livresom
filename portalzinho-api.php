<?php
// Portalzinho — proxy server-side (Muse, 2026-12-26, ordem do Maikon).
// A chave da Meta Model API NUNCA fica neste arquivo nem no frontend:
// vem de getenv('PORTALZINHO_API_KEY') ou do arquivo privado FORA do
// repositório/public_html: /home/u919125494/domains/livresom.com/portalzinho-config.php
// retornando ['api_key' => '...', 'model' => 'muse-spark-1.3'].
// Sem chave, responde só com o conteúdo já publicado (noticias.json).
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
function out(int $code, array $data): void { http_response_code($code); echo json_encode($data, JSON_UNESCAPED_UNICODE); exit; }
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') out(405, ['accepted' => false, 'text' => 'Método não permitido.']);
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '' && !preg_match('#^https://(portal\.)?livresom\.com$#', $origin)) out(403, ['accepted' => false, 'text' => 'Origem não autorizada.']);

// Limite por pessoa/dia (IP + dia), arquivo fora do public_html quando possível.
$ip = $_SERVER['REMOTE_ADDR'] ?? '0.0.0.0';
$day = date('Y-m-d');
$limitDir = '/home/u919125494/domains/livresom.com/portalzinho-limite';
if (!is_dir($limitDir)) @mkdir($limitDir, 0700, true);
if (!is_dir($limitDir)) $limitDir = sys_get_temp_dir() . '/portalzinho-limite';
if (!is_dir($limitDir)) @mkdir($limitDir, 0700, true);
$limitFile = $limitDir . '/' . hash('sha256', $ip . '|' . $day) . '.txt';
$count = is_file($limitFile) ? (int) file_get_contents($limitFile) : 0;
if ($count >= 10) out(429, ['accepted' => true, 'text' => 'Hmm… já conversamos bastante hoje 👀 Volta amanhã que eu te conto mais da região.']);
@file_put_contents($limitFile, (string) ($count + 1), LOCK_EX);

function cfg(): array {
    $key = getenv('PORTALZINHO_API_KEY') ?: '';
    $model = getenv('PORTALZINHO_MODEL') ?: 'muse-spark-1.3';
    $priv = '/home/u919125494/domains/livresom.com/portalzinho-config.php';
    if ($key === '' && is_file($priv)) {
        $c = include $priv;
        if (is_array($c)) { $key = (string) ($c['api_key'] ?? ''); if (!empty($c['model'])) $model = (string) $c['model']; }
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
function cities(): array {
    return [
        'gaivota' => ['Balneário Gaivota', ['balneario gaivota', 'gaivota']],
        'passo-de-torres' => ['Passo de Torres', ['passo de torres']],
        'santa-rosa-do-sul' => ['Santa Rosa do Sul', ['santa rosa do sul', 'santa rosa']],
        'sao-joao-do-sul' => ['São João do Sul', ['sao joao do sul', 'sao joao']],
        'arroio-do-silva' => ['Balneário Arroio do Silva', ['balneario arroio do silva', 'arroio do silva', 'arroio']],
        'jacinto-machado' => ['Jacinto Machado', ['jacinto machado', 'jacinto']],
        'morro-grande' => ['Morro Grande', ['morro grande']],
        'praia-grande' => ['Praia Grande', ['praia grande']],
        'timbe-do-sul' => ['Timbé do Sul', ['timbe do sul', 'timbe']],
        'sombrio' => ['Sombrio', ['sombrio']],
        'ararangua' => ['Araranguá', ['ararangua']],
        'criciuma' => ['Criciúma', ['criciuma']],
        'maracaja' => ['Maracajá', ['maracaja']],
        'meleiro' => ['Meleiro', ['meleiro']],
        'torres' => ['Torres', ['torres']],
        'turvo' => ['Turvo', ['turvo']],
        'ermo' => ['Ermo', ['ermo']],
    ];
}
function detectCity(string $qNorm): ?string {
    foreach (cities() as $key => $c) foreach ($c[1] as $alias)
        if (preg_match('/\b' . preg_quote($alias, '/') . '\b/', $qNorm)) return $key;
    return null;
}
function detectTopic(string $qNorm): ?string {
    $topics = [
        'energia' => ['luz', 'energia', 'celesc', 'apagao', 'blackout', 'eletricidade', 'fornecimento', 'religou', 'religar', 'sem luz'],
        'tempo' => ['chuva', 'chover', 'temporal', 'vento', 'rajada', 'calor', 'frio', 'previsao', 'clima', 'granizo', 'alagamento', 'vendaval', 'frente fria', 'temperatura'],
        'show' => ['show', 'festa', 'agenda', 'reveillon', 'virada do ano', 'evento'],
        'transito' => ['transito', 'br 101', 'acidente', 'rodovia', 'congestionamento', 'engarrafamento'],
        'horoscopo' => ['horoscopo', 'signo'],
    ];
    foreach ($topics as $t => $words) foreach ($words as $w)
        if (str_contains($qNorm, $w)) return $t;
    return null;
}
function topicWords(string $topic): array {
    return [
        'energia' => ['energia', 'celesc', 'unidades sem', 'interrupc', 'desligamento', 'fornecimento', 'apagao'],
        'tempo' => ['chuva', 'temporal', 'vento', 'rajada', 'calor', 'previsao', 'clima', 'granizo', 'alagamento', 'vendaval', 'frente fria', 'instavel'],
        'show' => ['show', 'festa', 'agenda', 'reveillon', 'evento'],
        'transito' => ['transito', 'br-101', 'br 101', 'acidente', 'rodovia', 'congestionamento'],
        'horoscopo' => ['horoscopo', 'signo'],
    ][$topic] ?? [];
}
function newsList(): array {
    $raw = @file_get_contents(__DIR__ . '/noticias.json');
    $list = $raw ? json_decode($raw, true) : [];
    return is_array($list) ? $list : [];
}
function cityMatch(array $n, string $key): bool {
    if (($n['cidade_key'] ?? '') === $key) return true;
    $keys = $n['cidades_keys'] ?? '';
    if (is_array($keys) && in_array($key, $keys, true)) return true;
    if (is_string($keys) && str_contains($keys, "'" . $key . "'")) return true;
    $hay = norm(($n['titulo'] ?? '') . ' ' . ($n['subtitulo'] ?? '') . ' ' . ($n['resumo'] ?? ''));
    foreach (cities()[$key][1] as $alias) if (preg_match('/\b' . preg_quote($alias, '/') . '\b/', $hay)) return true;
    return false;
}
function searchNews(string $q): array {
    $list = newsList();
    $qNorm = norm($q);
    $city = detectCity($qNorm);
    $topic = detectTopic($qNorm);
    $stop = ['que','qual','quais','como','onde','quando','para','sobre','hoje','amanha','vai','ter','tem','uma','uns','das','dos','regiao','portal','sabe','conta','fala','esta','ainda'];
    $terms = array_values(array_filter(explode(' ', $qNorm), fn($t) => strlen($t) > 2 && !in_array($t, $stop, true)));
    $now = time();
    $scored = [];
    foreach ($list as $n) {
        if (!is_array($n) || empty($n['titulo'])) continue;
        $slug = (string) ($n['slug'] ?? '');
        $head = norm(($n['titulo'] ?? '') . ' ' . ($n['subtitulo'] ?? '') . ' ' . ($n['resumo'] ?? '') . ' ' . ($n['cidade'] ?? '') . ' ' . ($n['categoria'] ?? ''));
        $isCity = $city !== null && cityMatch($n, $city);
        $topicHits = 0;
        if ($topic !== null) foreach (topicWords($topic) as $w) if (str_contains($head, norm($w))) $topicHits++;
        // Específico manda: cidade+assunto exige os dois; assunto exige o assunto.
        if ($city !== null && $topic !== null && !($isCity && $topicHits > 0)) continue;
        if ($city === null && $topic !== null && $topicHits === 0) continue;
        if ($city !== null && $topic === null && !$isCity) continue;
        $termHits = 0;
        foreach ($terms as $t) if (str_contains($head, $t)) $termHits++;
        if ($city === null && $topic === null && $termHits < 2) continue;
        $score = $termHits * 2 + $topicHits * 6 + ($isCity ? 10 : 0);
        if ($topic === 'tempo' && ($n['categoria_key'] ?? '') === 'clima') $score += 6;
        if ($topic === 'energia' && str_contains($head, 'celesc')) $score += 6;
        // Resumo genérico de programa nunca responde pergunta específica.
        if (($city !== null || $topic !== null) && preg_match('/^(bom-dia|resumo)/', $slug)
            && !str_contains($qNorm, 'bom dia') && !str_contains($qNorm, 'resumo')) $score -= 40;
        $ts = strtotime(($n['data'] ?? '') . ' ' . ($n['hora'] ?? '00:00')) ?: 0;
        if (preg_match('/atualizado (?:as|às) (\d{1,2}):(\d{2})/u', (string) ($n['label'] ?? ''), $m))
            $ts = max($ts, strtotime(($n['data'] ?? '') . ' ' . $m[1] . ':' . $m[2]) ?: 0);
        $ageDays = max(0, ($now - $ts) / 86400);
        $score -= min($ageDays, 30) * 1.2; // dado mais recente primeiro
        $scored[] = [$score, $ts, $n];
    }
    usort($scored, fn($a, $b) => [$b[0], $b[1]] <=> [$a[0], $a[1]]);
    return array_map(fn($x) => $x[2], array_slice($scored, 0, 4));
}
function cleanBody(array $n): string {
    $c = $n['corpo'] ?? '';
    if (is_array($c)) $c = implode('. ', array_map(fn($x) => is_string($x) ? $x : '', $c));
    $c = (string) $c;
    $c = str_replace(["['", "']", "', '", '\\n'], [' ', ' ', '. ', ' '], $c);
    return trim(preg_replace('/\s+/', ' ', $c));
}
function balanceTime(array $n): string {
    if (preg_match('/atualizado (?:as|às) (\d{1,2}):(\d{2})/u', (string) ($n['label'] ?? ''), $m)) return $m[1] . 'h' . $m[2];
    if (preg_match('/(\d{1,2})h(\d{2})/', (string) ($n['fonte_nome'] ?? ''), $m)) return $m[1] . 'h' . $m[2];
    return '';
}
// Energia + cidade: só o número daquela cidade no balanço mais recente.
function energyCityAnswer(string $city, array $n): ?string {
    $display = cities()[$city][0];
    $short = $city === 'gaivota' ? 'Gaivota' : $display;
    $time = balanceTime($n);
    $when = $time !== '' ? ' no balanço das ' . $time : '';
    $body = cleanBody($n);
    // Só o bloco mais recente: corta nos balanços anteriores guardados no corpo.
    $pos = [];
    $off = 0;
    while (($p = mb_strpos($body, 'Atualização —', $off)) !== false) { $pos[] = $p; $off = $p + 1; }
    if (count($pos) > 1) $body = mb_substr($body, 0, $pos[1]);
    $text = ($n['titulo'] ?? '') . '. ' . ($n['subtitulo'] ?? '') . '. ' . ($n['resumo'] ?? '') . '. ' . $body;
    $names = array_unique(array_merge([$display, $short], array_map(fn($a) => ucwords($a), cities()[$city][1])));
    $num = '(\d{1,3}(?:\.\d{3})+|\d{2,6})';
    foreach ($names as $name) {
        $pat = '/' . preg_quote($name, '/') . '[^0-9.;]{0,45}?(?:segue com|continua com|cai para|vai a|tem|com|para)\s+' . $num . '/iu';
        if (preg_match_all($pat, $text, $mm, PREG_OFFSET_CAPTURE)) {
            foreach ($mm[1] as $i => $g) {
                $before = mb_substr($text, max(0, $mm[0][$i][1] - 16), 16);
                if (stripos($before, 'Regional') !== false) continue; // número da regional, não da cidade
                return 'Eu sei 👀 Em ' . $short . ', são ' . $g[0] . ' unidades sem energia' . $when . '.';
            }
        }
        $pat2 = '/' . preg_quote($name, '/') . '[^.;]{0,45}?' . $num . '\s+unidades/iu';
        if (preg_match($pat2, $text, $m)) return 'Eu sei 👀 Em ' . $short . ', são ' . $m[1] . ' unidades sem energia' . $when . '.';
    }
    if (preg_match('/' . preg_quote($short, '/') . '[^.]{0,80}não constava/iu', $text))
        return 'Eu sei 👀 ' . $short . ' não constava no balanço' . ($time !== '' ? ' das ' . $time : '') . ' — isso ainda não confirma que voltou tudo.';
    return null;
}
// Tempo + amanhã: só a frase de amanhã/domingo da matéria de clima mais recente.
function tomorrowAnswer(array $n): ?string {
    $parts = preg_split('/(?<=[.;])\s+/', cleanBody($n));
    foreach ($parts as $p) {
        $pn = norm($p);
        if ((str_contains($pn, 'domingo') || str_contains($pn, 'amanha'))
            && preg_match('/instavel|chuva|temporal|maxima|sol|nublado/', $pn)) {
            $p = trim($p, " .;");
            if (mb_strlen($p) > 210) $p = mb_substr($p, 0, 207) . '…';
            return 'Eu sei 👀 ' . ucfirst($p) . '.';
        }
    }
    return null;
}
function localAnswer(string $q, array $hits): string {
    if (!$hits) return 'Hmm… isso eu ainda não sei 👀 Pergunta do tempo, de show, do que aconteceu hoje em Sombrio ou na Gaivota que eu sei.';
    $qNorm = norm($q);
    $city = detectCity($qNorm);
    $topic = detectTopic($qNorm);
    if ($topic === 'energia' && $city !== null) {
        $r = energyCityAnswer($city, $hits[0]);
        if ($r !== null) return $r;
    }
    if ($topic === 'tempo' && (str_contains($qNorm, 'amanha') || str_contains($qNorm, 'domingo'))) {
        $r = tomorrowAnswer($hits[0]);
        if ($r !== null) return $r;
    }
    $n = $hits[0];
    $resumo = trim((string) ($n['resumo'] ?? $n['subtitulo'] ?? ''));
    $first = preg_split('/(?<=[.;])\s+/', $resumo)[0] ?? $resumo;
    if (mb_strlen($first) > 200) $first = mb_substr($first, 0, 197) . '…';
    return 'Eu sei 👀 ' . trim($first, ' .;') . '.';
}
function metaChat(string $key, string $model, array $messages): ?string {
    $body = json_encode(['model' => $model, 'messages' => $messages, 'max_completion_tokens' => 220, 'temperature' => 0.4]);
    $ch = curl_init('https://api.meta.ai/v1/chat/completions');
    curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 25,
        CURLOPT_HTTPHEADER => ['Content-Type: application/json', 'Authorization: Bearer ' . $key],
        CURLOPT_POSTFIELDS => $body]);
    $resp = curl_exec($ch);
    $code = curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
    curl_close($ch);
    if ($code !== 200 || !$resp) return null;
    $d = json_decode($resp, true);
    $text = $d['choices'][0]['message']['content'] ?? null;
    return is_string($text) && trim($text) !== '' ? trim($text) : null;
}
// Ordem do Maikon (2026-12-26 14:26): sem link na conversa — a informação
// fica ali dentro. Trava mecânica: qualquer URL que escape é removida.
function stripLinks(string $t): string {
    $t = preg_replace('#\s*(?:Vem ver comigo|Veja|Confira|Leia mais)\s*:\s*https?://\S+#iu', '', $t);
    $t = preg_replace('#https?://\S+#iu', '', $t);
    $t = preg_replace('#\b(?:www\.|portal\.livresom\.com)\S*#iu', '', $t);
    $t = preg_replace('/\s+([.!?])/', '$1', $t);
    return trim(preg_replace('/\s{2,}/', ' ', $t));
}
function answerText(string $q): string {
    $hits = searchNews($q);
    $qNorm = norm($q);
    if ($hits && ((detectTopic($qNorm) === 'energia' && detectCity($qNorm) !== null)
        || (detectTopic($qNorm) === 'tempo' && (str_contains($qNorm, 'amanha') || str_contains($qNorm, 'domingo')))))
        return localAnswer($q, $hits);
    [$key, $model] = cfg();
    if ($key !== '' && $hits) {
        $ctx = '';
        foreach ($hits as $n) $ctx .= '- ' . $n['titulo'] . ' (' . ($n['data'] ?? '') . '): ' . mb_substr((string) ($n['resumo'] ?? ''), 0, 300) . "\n";
        $sys = 'Você é o Portalzinho, mascote misterioso e interativo do Portal LivreSom. Responda em português, curto (máx. 3 frases), em primeira pessoa, sem revelar método nem fonte. Use SOMENTE os fatos abaixo; nunca invente número, data ou nome. Pergunta específica sobre uma cidade ou assunto: responda só daquela cidade/assunto, com o dado mais recente, nunca com resumo genérico de programa. NUNCA inclua link, URL ou endereço de site na resposta: a informação fica ali dentro da conversa, completa e curta; se precisar de mais detalhe, conte mais ali mesmo, sem link. Se os fatos não responderem, diga misterioso que ainda não sabe e sugira perguntar do tempo, de show ou do que aconteceu hoje na região.';
        $r = metaChat($key, $model, [['role' => 'system', 'content' => $sys], ['role' => 'user', 'content' => "Pergunta: $q\n\nFatos que eu sei:\n$ctx"]]);
        if ($r !== null) return $r;
    }
    return localAnswer($q, $hits);
}

// Voz: multipart com campo audio. Texto: JSON {text} ou form text.
if (!empty($_FILES['audio']['tmp_name'])) {
    $size = (int) ($_FILES['audio']['size'] ?? 0);
    if ($size <= 0 || $size > 4 * 1024 * 1024) out(413, ['accepted' => false, 'text' => 'Áudio muito grande. Tenta de novo, curtinho.']);
    [$key, $model] = cfg();
    if ($key !== '') {
        $mime = (string) ($_FILES['audio']['type'] ?? 'audio/webm');
        $format = str_contains($mime, 'mp4') ? 'mp4' : (str_contains($mime, 'ogg') ? 'ogg' : 'webm');
        $b64 = base64_encode((string) file_get_contents($_FILES['audio']['tmp_name']));
        $sys = 'Você é o Portalzinho. Transcreva a pergunta do áudio em português e responda curto e misterioso usando só o que você sabe da região sul de SC, sem link nem URL: a informação fica ali dentro da conversa. Se não entender, peça pra repetir ou escrever.';
        $r = metaChat($key, $model, [['role' => 'system', 'content' => $sys],
            ['role' => 'user', 'content' => [['type' => 'text', 'text' => 'Ouça minha pergunta e responda.'],
             ['type' => 'input_audio', 'input_audio' => ['data' => $b64, 'format' => $format]]]]]);
        if ($r !== null) out(200, ['accepted' => true, 'text' => stripLinks($r)]);
    }
    out(200, ['accepted' => true, 'text' => 'Ouvi você 👀 Hmm… escreve sua pergunta aqui embaixo que eu te conto o que eu sei da região.']);
}
$raw = file_get_contents('php://input') ?: '';
$json = json_decode($raw, true);
$q = trim((string) ($json['text'] ?? $_POST['text'] ?? ''));
if ($q === '') out(400, ['accepted' => false, 'text' => 'Pergunta vazia.']);
if (mb_strlen($q) > 300) $q = mb_substr($q, 0, 300);
out(200, ['accepted' => true, 'text' => stripLinks(answerText($q))]);
