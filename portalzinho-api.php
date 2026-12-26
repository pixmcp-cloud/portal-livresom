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
function searchNews(string $q): array {
    $raw = @file_get_contents(__DIR__ . '/noticias.json');
    $list = $raw ? json_decode($raw, true) : [];
    if (!is_array($list)) return [];
    $stop = ['que','qual','quais','como','onde','quando','para','sobre','hoje','amanha','vai','ter','tem','uma','uns','das','dos','regiao','portal','sabe','conta','fala'];
    $terms = array_values(array_filter(explode(' ', norm($q)), fn($t) => strlen($t) > 2 && !in_array($t, $stop, true)));
    $scored = [];
    foreach ($list as $n) {
        if (!is_array($n) || empty($n['titulo'])) continue;
        $hay = norm(($n['titulo'] ?? '') . ' ' . ($n['subtitulo'] ?? '') . ' ' . ($n['resumo'] ?? '') . ' ' . ($n['cidade'] ?? '') . ' ' . ($n['categoria'] ?? ''));
        $score = 0;
        foreach ($terms as $t) if (str_contains($hay, $t)) $score++;
        if ($score > 0) $scored[] = [$score, (string) ($n['data'] ?? ''), $n];
    }
    usort($scored, fn($a, $b) => [$b[0], $b[1]] <=> [$a[0], $a[1]]);
    return array_map(fn($x) => $x[2], array_slice($scored, 0, 4));
}
function localAnswer(string $q, array $hits): string {
    if (!$hits) return 'Hmm… isso eu ainda não sei 👀 Pergunta do tempo, de show, do que aconteceu hoje em Sombrio ou na Gaivota que eu sei.';
    $n = $hits[0];
    $link = 'https://portal.livresom.com/noticias/' . $n['slug'] . '.html';
    $resumo = trim((string) ($n['subtitulo'] ?? $n['resumo'] ?? ''));
    if (mb_strlen($resumo) > 220) $resumo = mb_substr($resumo, 0, 217) . '…';
    return 'Eu sei 👀 ' . $n['titulo'] . '. ' . $resumo . ' Vem ver comigo: ' . $link;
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
function answerText(string $q): string {
    $hits = searchNews($q);
    [$key, $model] = cfg();
    if ($key !== '' && $hits) {
        $ctx = '';
        foreach ($hits as $n) $ctx .= '- ' . $n['titulo'] . ' (' . ($n['data'] ?? '') . '): ' . mb_substr((string) ($n['resumo'] ?? ''), 0, 300) . ' Link: https://portal.livresom.com/noticias/' . $n['slug'] . ".html\n";
        $sys = 'Você é o Portalzinho, mascote misterioso e interativo do Portal LivreSom. Responda em português, curto (máx. 3 frases), em primeira pessoa, sem revelar método nem fonte. Use SOMENTE os fatos abaixo; nunca invente número, data ou nome. Termine com o link da matéria principal. Se os fatos não responderem, diga misterioso que ainda não sabe e sugira perguntar do tempo, de show ou do que aconteceu hoje na região.';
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
        $sys = 'Você é o Portalzinho. Transcreva a pergunta do áudio em português e responda curto e misterioso usando só o que você sabe da região sul de SC. Se não entender, peça pra repetir ou escrever.';
        $r = metaChat($key, $model, [['role' => 'system', 'content' => $sys],
            ['role' => 'user', 'content' => [['type' => 'text', 'text' => 'Ouça minha pergunta e responda.'],
             ['type' => 'input_audio', 'input_audio' => ['data' => $b64, 'format' => $format]]]]]);
        if ($r !== null) out(200, ['accepted' => true, 'text' => $r]);
    }
    out(200, ['accepted' => true, 'text' => 'Ouvi você 👀 Hmm… escreve sua pergunta aqui embaixo que eu te conto o que eu sei da região.']);
}
$raw = file_get_contents('php://input') ?: '';
$json = json_decode($raw, true);
$q = trim((string) ($json['text'] ?? $_POST['text'] ?? ''));
if ($q === '') out(400, ['accepted' => false, 'text' => 'Pergunta vazia.']);
if (mb_strlen($q) > 300) $q = mb_substr($q, 0, 300);
out(200, ['accepted' => true, 'text' => answerText($q)]);
