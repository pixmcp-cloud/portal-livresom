<?php
// Encurtador próprio de fontes do Portal LivreSom (ordem do Maikon, 2026-12-23).
// fonte.livresom.com/<slug> e portal.livresom.com/fonte/<slug> redirecionam
// para a URL oficial registrada em fontes-links.json (corrigível num lugar só).
header('X-Robots-Tag: noindex, nofollow');
$slug = strtoupper(trim($_GET['s'] ?? '', " /"));
$registro = json_decode(@file_get_contents(__DIR__ . '/fontes-links.json'), true);
$links = $registro['links'] ?? [];
if ($slug !== '' && isset($links[$slug]['url'])) {
    header('Location: ' . $links[$slug]['url'], true, 302);
    exit;
}
http_response_code(404);
header('Content-Type: text/html; charset=utf-8');
echo '<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">'
   . '<meta name="viewport" content="width=device-width, initial-scale=1">'
   . '<title>Fonte não encontrada — Portal LivreSom</title></head>'
   . '<body style="font-family:system-ui,sans-serif;text-align:center;padding:48px 20px">'
   . '<h1>Fonte não encontrada</h1>'
   . '<p>Este link curto de fonte não existe ou foi atualizado.</p>'
   . '<p><a href="https://portal.livresom.com/">Voltar ao Portal LivreSom</a></p>'
   . '</body></html>';
