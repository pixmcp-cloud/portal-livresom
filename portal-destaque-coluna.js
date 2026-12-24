/* Coluna em destaque no feed principal (ordem do Maikon, 2026-12-19).
   Lê colunas.json: o artigo com destaque_feed=true entra como card grande
   logo DEPOIS da matéria fixada da Telemensagem Alpha, só no feed
   principal (sem filtro de categoria/cidade/dia/busca). Não entra em
   noticias.json nem no RSS regional: é destaque visual da coluna. */
(function () {
  'use strict';
  var coluna = null, aplicando = false;

  function feedPrincipal() {
    var q = new URLSearchParams(location.search);
    if (q.get('categoria') || q.get('dia') || q.get('busca')) return false;
    var cidade = document.getElementById('city-select');
    if (cidade && cidade.value && cidade.value !== 'todas') return false;
    var busca = document.getElementById('pl-busca-input');
    if (busca && busca.value.trim()) return false;
    var picker = document.getElementById('ed-picker');
    if (picker && picker.value && picker.max && picker.value !== picker.max) return false;
    return true;
  }

  function estilo() {
    if (document.getElementById('pl-destaque-coluna-css')) return;
    var s = document.createElement('style');
    s.id = 'pl-destaque-coluna-css';
    s.textContent =
      '#inicio .news-grid>.pl-coluna-destaque{grid-column:1/-1;border:3px solid #c8102e !important;' +
      'box-shadow:0 0 0 2px rgba(200,16,46,.25),0 0 18px rgba(200,16,46,.35) !important}' +
      '.pl-coluna-destaque .pl-selo-coluna{position:absolute;top:8px;left:8px;z-index:5;background:#c8102e;color:#fff;' +
      'font-weight:800;font-size:12px;line-height:1;padding:5px 10px;border-radius:999px;' +
      'box-shadow:0 2px 8px rgba(0,0,0,.35);letter-spacing:.3px;pointer-events:none}' +
      '.pl-coluna-destaque .news-thumb{position:relative}' +
      '.pl-coluna-destaque .news-thumb img{width:100%;height:auto;display:block}';
    document.head.appendChild(s);
  }

  function montarCard() {
    var card = document.createElement('article');
    card.className = 'news-card pl-coluna-destaque';
    card.setAttribute('data-coluna-destaque', coluna.slug);
    var url = coluna.url || ('/maikon/' + coluna.slug + '.html');
    var data = (coluna.data || '').split('-').reverse().join('/');
    card.innerHTML =
      '<figure class="news-thumb"><span class="pl-selo-coluna">📰 Coluna em destaque</span>' +
      '<a href="' + url + '"><img src="/' + coluna.foto + '" alt="" loading="lazy"></a></figure>' +
      '<div class="news-card-body">' +
      '<span class="section-label">Opinião Crítica · Coluna do Maikon Cristian · ' + data + '</span>' +
      '<h3><a href="' + url + '"></a></h3><p></p>' +
      '<p class="source">Opinião e visão pessoal do colunista.</p></div>';
    card.querySelector('h3 a').textContent = coluna.titulo;
    card.querySelector('.news-card-body p').textContent = coluna.subtitulo || '';
    card.querySelector('img').alt = coluna.titulo;
    return card;
  }

  function aplicar() {
    if (!coluna || aplicando) return;
    var grid = document.getElementById('news-grid');
    if (!grid) return;
    var existente = grid.querySelector('[data-coluna-destaque]');
    if (!feedPrincipal()) {
      if (existente && !existente.classList.contains('hidden')) existente.classList.add('hidden');
      return;
    }
    aplicando = true;
    try {
      estilo();
      var card = existente || montarCard();
      if (card.classList.contains('hidden')) card.classList.remove('hidden');
      /* Alpha fixada continua primeiro: destaque entra logo depois dela. */
      var alpha = grid.querySelector('.card-fixado:not(.hidden)');
      var alvo = alpha ? alpha.nextSibling : grid.firstChild;
      if (card !== alvo) grid.insertBefore(card, alvo);
      if (grid.classList.contains('hidden')) grid.classList.remove('hidden');
    } finally { aplicando = false; }
  }

  fetch('/colunas.json', { cache: 'no-cache' })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      var artigos = (d && d.artigos) || [];
      coluna = artigos.filter(function (a) { return a.destaque_feed; })[0] || null;
      aplicar();
    }).catch(function () {});

  var grid = document.getElementById('news-grid');
  if (grid && window.MutationObserver) {
    new MutationObserver(function () { aplicar(); })
      .observe(grid, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
  }
  setInterval(aplicar, 5000);
})();
