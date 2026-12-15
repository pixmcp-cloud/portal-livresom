<?php
declare(strict_types=1);
// Mais Lidas do Portal LivreSom — medição própria (plano estratégico do
// Maikon, 14/12/2026 23:17). Sem GA4: cada abertura de matéria conta 1
// leitura, com dedupe por leitor/dia (hash, sem guardar IP). Ranking só
// com dados reais; bloco da home fica oculto até haver 3+ matérias lidas.
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
$arquivo = __DIR__ . '/mais-lidas-dados.json';

function plLer(string $arquivo): array {
    if (!is_file($arquivo)) return ['contagens' => [], 'vistos' => []];
    $d = json_decode((string) file_get_contents($arquivo), true);
    return is_array($d) && isset($d['contagens']) ? $d : ['contagens' => [], 'vistos' => []];
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $corpo = json_decode((string) file_get_contents('php://input'), true);
    $slug = is_array($corpo) ? (string) ($corpo['slug'] ?? '') : '';
    if (!preg_match('/^[a-z0-9-]{3,160}$/', $slug)) { http_response_code(400); echo '{"ok":false}'; exit; }
    $fp = @fopen($arquivo, 'c+');
    if (!$fp) { http_response_code(503); echo '{"ok":false}'; exit; }
    flock($fp, LOCK_EX);
    $dados = plLer($arquivo);
    $hoje = gmdate('Y-m-d', time() - 3 * 3600); // Brasília
    // dedupe: mesmo leitor, mesma matéria, mesmo dia conta uma vez
    $chave = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . $slug . '|' . $hoje . '|portal-livresom');
    if (!isset($dados['vistos'][$chave])) {
        $dados['vistos'][$chave] = $hoje;
        $dados['contagens'][$slug] = (int) ($dados['contagens'][$slug] ?? 0) + 1;
        // limpa dedupe de dias anteriores para o arquivo não crescer sem fim
        foreach ($dados['vistos'] as $k => $dia) if ($dia !== $hoje) unset($dados['vistos'][$k]);
        ftruncate($fp, 0); rewind($fp);
        fwrite($fp, json_encode($dados, JSON_UNESCAPED_UNICODE));
    }
    flock($fp, LOCK_UN); fclose($fp);
    echo '{"ok":true}';
    exit;
}

$dados = plLer($arquivo);
$itens = [];
foreach ($dados['contagens'] as $slug => $n) {
    if ((int) $n > 0) $itens[] = ['slug' => $slug, 'leituras' => (int) $n];
}
usort($itens, fn($a, $b) => $b['leituras'] <=> $a['leituras']);
echo json_encode(['fonte' => 'medição própria do portal', 'itens' => array_slice($itens, 0, 10)], JSON_UNESCAPED_UNICODE);
