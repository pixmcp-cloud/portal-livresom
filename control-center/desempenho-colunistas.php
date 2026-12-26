<?php
declare(strict_types=1);
// Desempenho de colunistas no painel adm (ordem do Maikon, 17/12/2026 22:52).
// Só admin. Números da medição própria do portal (portal-metricas.php):
// visualizações das páginas do colunista e cliques na publicidade dele
// (banner grande, rodapé e WhatsApp do patrocinador). Só dados agregados,
// sem dado pessoal de leitor. Coleta de cliques começou em 17/12/2026.
try {
    $base = '/home/u919125494/domains/livresom.com/livresom-login-qa-20261216';
    require $base . '/bootstrap.php';
    require $base . '/conta.php';
    headers_private();
    ls_session($cfg);
    define('LS_PRO_CONTEXT', true);
    require dirname(__DIR__) . '/portal-profissional-lib.php';
    $user = ls_current($cfg);
} catch (Throwable $e) {
    http_response_code(503);
    exit('Desempenho de colunistas indisponível.');
}
if (!$user) {
    header('Location: /conta.php?action=login&next=%2Fcontrol-center%2Fdesempenho-colunistas.php', true, 303);
    exit;
}
if (!pro_admin($user)) {
    http_response_code(403);
    exit('Acesso administrativo obrigatório.');
}

$days = (int)($_GET['days'] ?? 7);
if (!in_array($days, [7, 30], true)) $days = 7;

$rootDir = dirname(__DIR__);
$colunas = [];
$publicidade = [];
try {
    $d = json_decode((string)file_get_contents($rootDir . '/colunas.json'), true, 512, JSON_THROW_ON_ERROR);
    $colunas = is_array($d) ? $d : [];
} catch (Throwable $e) { $colunas = []; }
try {
    $d = json_decode((string)file_get_contents($rootDir . '/publicidade.json'), true, 512, JSON_THROW_ON_ERROR);
    $publicidade = is_array($d['anuncios'] ?? null) ? $d['anuncios'] : [];
} catch (Throwable $e) { $publicidade = []; }

try {
    $report = pro_report($base, $days, time());
    $reportError = false;
} catch (Throwable $e) {
    $report = ['views' => [], 'ads' => [], 'ads_sponsor' => [], 'daily_detail' => [], 'days_with_data' => 0];
    $reportError = true;
}

// Patrocinador vigente de cada colunista (publicidade.json).
$sponsorOf = [];   // slug colunista => ['id'=>, 'titulo'=>]
$sponsorOwner = []; // id patrocinador => slug colunista
foreach ($publicidade as $ad) {
    $owner = (string)($ad['patrocinador_coluna'] ?? '');
    if ($owner !== '') {
        $sponsorOf[$owner] = ['id' => (string)($ad['id'] ?? ''), 'titulo' => (string)($ad['titulo'] ?? '')];
        $sponsorOwner[(string)($ad['id'] ?? '')] = $owner;
    }
}

$authors = is_array($colunas['colunistas'] ?? null) ? $colunas['colunistas'] : [];
$articles = is_array($colunas['artigos'] ?? null) ? $colunas['artigos'] : [];

// Páginas de cada colunista: apresentação + colunas publicadas.
$pathsOf = [];
$countOf = [];
foreach ($authors as $slug => $info) {
    $pathsOf[$slug] = ['/' . $slug . '.html'];
    $countOf[$slug] = 0;
}
foreach ($articles as $a) {
    $slug = (string)($a['autor'] ?? '');
    if (!isset($pathsOf[$slug])) continue;
    $pathsOf[$slug][] = '/' . $slug . '/' . (string)($a['slug'] ?? '') . '.html';
    $countOf[$slug]++;
}

function dc_num(int $n): string { return number_format($n, 0, ',', '.'); }

$cards = [];
foreach ($authors as $slug => $info) {
    $paths = $pathsOf[$slug];
    $views = 0;
    foreach ($paths as $p) $views += (int)($report['views'][$p] ?? 0);
    $banner = 0;
    $rodape = 0;
    foreach ($paths as $p) {
        $banner += (int)($report['ads'][$p]['ad_banner'] ?? 0);
        $rodape += (int)($report['ads'][$p]['ad_rodape'] ?? 0);
    }
    $sponsor = $sponsorOf[$slug] ?? null;
    $whatsapp = $sponsor ? (int)($report['ads_sponsor'][$sponsor['id']]['ad_whatsapp'] ?? 0) : 0;
    $clicks = $banner + $rodape + $whatsapp;

    // Série diária: visualizações x cliques na publicidade.
    $daily = [];
    foreach (($report['daily_detail'] ?? []) as $day => $detail) {
        if ($detail === null) { $daily[$day] = null; continue; }
        $v = 0;
        foreach ($paths as $p) $v += (int)($detail['views'][$p] ?? 0);
        $c = 0;
        foreach ($paths as $p) {
            $c += (int)($detail['ads'][$p]['ad_banner'] ?? 0);
            $c += (int)($detail['ads'][$p]['ad_rodape'] ?? 0);
        }
        if ($sponsor) $c += (int)($detail['ads_sponsor'][$sponsor['id']]['ad_whatsapp'] ?? 0);
        $daily[$day] = ['views' => $v, 'clicks' => $c];
    }

    $cards[$slug] = [
        'nome' => (string)($info['nome'] ?? $slug),
        'coluna' => (string)($info['coluna'] ?? ''),
        'count' => $countOf[$slug],
        'views' => $views,
        'banner' => $banner,
        'rodape' => $rodape,
        'whatsapp' => $whatsapp,
        'clicks' => $clicks,
        'ctr' => $views > 0 ? 100.0 * $clicks / $views : null,
        'sponsor' => $sponsor,
        'daily' => $daily,
    ];
}

header('Content-Type: text/html; charset=utf-8');
echo '<!doctype html><html lang="pt-BR"><meta charset="utf-8">'
    . '<meta name="viewport" content="width=device-width,initial-scale=1">'
    . '<title>Desempenho de colunistas · LivreSom</title><style>'
    . 'body{font:15px system-ui;background:#f4f5f7;color:#20232a;margin:0}'
    . 'header{background:#15191f;color:#fff;padding:22px}header a{color:#fff}'
    . 'main{max-width:1160px;margin:auto;padding:16px}'
    . 'section{background:white;border:1px solid #dddfe4;border-radius:12px;padding:18px;margin:12px 0}'
    . 'h1,h2{margin:0 0 6px}h2{font-size:19px}'
    . '.muted{color:#59616c;font-size:13px}.warn{color:#9b1320}'
    . '.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:10px;margin:14px 0}'
    . '.kpi{background:#f7f8fa;border:1px solid #e3e6eb;border-radius:10px;padding:12px}'
    . '.kpi strong{font-size:24px;display:block}.kpi span{color:#59616c;font-size:12px}'
    . '.daily{display:flex;align-items:end;gap:4px;height:150px;border-bottom:1px solid #aaa;margin-top:10px}'
    . '.day{flex:1;min-width:0;text-align:center;display:flex;flex-direction:column;justify-content:end;align-items:stretch;height:100%;gap:2px}'
    . '.vbar{background:#304d78;min-height:2px;border-radius:4px 4px 0 0}'
    . '.cbar{background:#c8102e;min-height:2px;border-radius:4px 4px 0 0}'
    . '.daylabel{font-size:9px;white-space:nowrap;overflow:hidden}.gap{font-size:12px;color:#777}'
    . '.legend{font-size:12px;color:#59616c}.legend b{display:inline-block;width:10px;height:10px;border-radius:2px;margin:0 4px 0 12px}'
    . 'select,button{font:inherit;padding:8px;border-radius:6px;border:1px solid #bbb}'
    . 'a{color:#a91220}'
    . '</style><header><a href="/control-center/administracao.php?secao=audiencia">← Control Center</a> · '
    . '<a href="/control-center/estatisticas.php">Estatísticas do portal</a>'
    . '<h1>Desempenho de colunistas</h1>Controle administrativo · visualizações e cliques na publicidade de cada coluna</header><main>';

echo '<form method="get"><label>Período <select name="days">';
foreach ([7 => '7 dias', 30 => '30 dias'] as $n => $label) {
    echo '<option value="' . $n . '"' . ($n === $days ? ' selected' : '') . '>' . $label . '</option>';
}
echo '</select></label> <button>Consultar</button></form>';

if ($reportError) echo '<p class="warn">Coleta de medição temporariamente indisponível. Não é zero.</p>';

foreach ($cards as $slug => $c) {
    echo '<section><h2>' . h($c['nome']) . '</h2>';
    echo '<p class="muted">' . h($c['coluna']);
    if ($c['sponsor']) echo ' · Patrocinador: <strong>' . h($c['sponsor']['titulo']) . '</strong>';
    else echo ' · Sem patrocinador ativo';
    echo '</p>';

    $semClique = $c['clicks'] === 0;
    echo '<div class="kpis">'
        . '<div class="kpi"><strong>' . dc_num($c['count']) . '</strong><span>Colunas publicadas</span></div>'
        . '<div class="kpi"><strong>' . ($reportError ? '—' : dc_num($c['views'])) . '</strong><span>Visualizações no período</span></div>'
        . '<div class="kpi"><strong>' . ($semClique ? '—' : dc_num($c['banner'])) . '</strong><span>Cliques no banner grande</span></div>'
        . '<div class="kpi"><strong>' . ($semClique ? '—' : dc_num($c['rodape'])) . '</strong><span>Cliques no rodapé</span></div>'
        . '<div class="kpi"><strong>' . ($semClique ? '—' : dc_num($c['whatsapp'])) . '</strong><span>Cliques no WhatsApp do patrocinador</span></div>'
        . '<div class="kpi"><strong>' . ($c['ctr'] === null || $semClique ? '—' : number_format($c['ctr'], 1, ',', '.') . '%') . '</strong><span>Taxa de clique (cliques ÷ visualizações)</span></div>'
        . '</div>';

    if ($semClique) {
        echo '<p class="muted">Cliques na publicidade: coletando desde 17/12/2026 — ainda sem clique registrado neste período.</p>';
    }

    $max = 1;
    foreach ($c['daily'] as $d) {
        if ($d !== null) $max = max($max, $d['views'], $d['clicks']);
    }
    echo '<p class="legend">Por dia:<b style="background:#304d78"></b>visualizações'
        . '<b style="background:#c8102e"></b>cliques na publicidade</p><div class="daily">';
    foreach ($c['daily'] as $day => $d) {
        if ($d === null) {
            echo '<div class="day" title="' . h($day) . ': sem dados"><span class="gap">—</span>'
                . ($days <= 7 ? '<span class="daylabel">' . h(substr($day, 8, 2)) . '</span>' : '') . '</div>';
            continue;
        }
        $title = $day . ': ' . $d['views'] . ' visualizações, ' . $d['clicks'] . ' cliques';
        echo '<div class="day" title="' . h($title) . '" aria-label="' . h($title) . '">'
            . '<div class="cbar" style="height:' . number_format(max(1, $d['clicks'] / $max * 100), 2, '.', '') . '%"></div>'
            . '<div class="vbar" style="height:' . number_format(max(1, $d['views'] / $max * 100), 2, '.', '') . '%"></div>'
            . ($days <= 7 ? '<span class="daylabel">' . h(substr($day, 8, 2)) . '</span>' : '')
            . '</div>';
    }
    echo '</div></section>';
}

echo '<p class="muted">Fonte: medição própria do Portal LivreSom, a mesma das Estatísticas do portal. '
    . 'Cliques na publicidade começaram a ser coletados em 17/12/2026 e também são enviados ao GA4 '
    . '(clique_banner_coluna, clique_rodape_coluna, clique_whatsapp_patrocinador). '
    . 'Só dados agregados: sem e-mails, IPs brutos ou perfis de leitores. '
    . 'Não inclui visitantes que bloqueiam scripts.</p></main></html>';
