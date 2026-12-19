/* Shows em destaque na home (ordem do Maikon, 2026-12-19: shows estava
   apagado e é importante). Duas frentes, sem tocar na identidade nem no
   feed do GPT/LIA:
   1) o botão "Eventos e shows" dos Serviços da região ganha cor e
      chamada próprias;
   2) um card "Shows do fim de semana" entra no feed principal DEPOIS da
      matéria fixada da Telemensagem Alpha e do destaque da coluna,
      lendo os destaques reais de /shows.html (nada inventado, nada
      vencido à mão: a página de shows é atualizada todo dia às 16h).
   Não entra em noticias.json nem no RSS regional. */
(function () {
  'use strict';
  var aplicando = false, itens = null;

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
    if (document.getElementById('pl-destaque-shows-css')) return;
    var s = document.createElement('style');
    s.id = 'pl-destaque-shows-css';
    s.textContent =
      /* botão de shows aceso nos Serviços da região */
      '#pl-capa-servicos .pl-capa-atalho.pl-atalho-shows{color:#fff !important;' +
      'background:linear-gradient(135deg,#7b1fa2,#c2185b 60%,#e91e63) !important;' +
      'border:1px solid #6a1b9a !important;font-size:1rem !important;' +
      'box-shadow:inset 0 1px 0 rgba(255,255,255,.45),inset 0 -3px rgba(0,0,0,.35),0 4px 10px rgba(123,31,162,.45) !important}' +
      '#pl-capa-servicos .pl-atalho-shows small{display:block;font-size:.72rem;font-weight:700;opacity:.92}' +
      /* card no feed */
      '#inicio .news-grid>.pl-shows-destaque{grid-column:1/-1;border:3px solid #7b1fa2 !important;' +
      'box-shadow:0 0 0 2px rgba(123,31,162,.22),0 0 18px rgba(194,24,91,.30) !important;overflow:hidden}' +
      '.pl-shows-destaque .pl-shows-topo{display:flex;align-items:center;gap:.6rem;flex-wrap:wrap;' +
      'padding:.7rem .9rem;background:linear-gradient(135deg,#4a148c,#880e4f);color:#fff}' +
      '.pl-shows-destaque .pl-shows-topo strong{font-size:1.15rem;letter-spacing:.2px}' +
      '.pl-shows-destaque .pl-shows-topo span{font-size:.82rem;opacity:.92}' +
      '.pl-shows-destaque .pl-shows-lista{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.7rem;padding:.8rem}' +
      '.pl-shows-destaque .pl-shows-item{text-decoration:none;color:inherit;display:block;min-width:0}' +
      '.pl-shows-destaque .pl-shows-item img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:.6rem;display:block}' +
      '.pl-shows-destaque .pl-shows-tag{display:inline-block;margin:.45rem 0 .2rem;background:#7b1fa2;color:#fff;' +
      'font-weight:800;font-size:.72rem;line-height:1;padding:4px 8px;border-radius:999px}' +
      '.pl-shows-destaque .pl-shows-item h3{margin:.1rem 0 .25rem;font-size:1rem;line-height:1.2}' +
      '.pl-shows-destaque .pl-shows-item p{margin:0;font-size:.83rem;line-height:1.35;opacity:.88}' +
      '.pl-shows-destaque .pl-shows-cta{display:block;margin:0 .8rem .85rem;padding:.75rem;text-align:center;' +
      'background:linear-gradient(135deg,#7b1fa2,#c2185b);color:#fff !important;font-weight:850;' +
      'border-radius:.7rem;text-decoration:none;box-shadow:0 4px 10px rgba(123,31,162,.35)}' +
      '@media(max-width:640px){.pl-shows-destaque .pl-shows-lista{grid-template-columns:1fr}' +
      '.pl-shows-destaque .pl-shows-item{display:grid;grid-template-columns:112px minmax(0,1fr);gap:.7rem;align-items:start}' +
      '.pl-shows-destaque .pl-shows-item img{aspect-ratio:1/1}}';
    document.head.appendChild(s);
  }

  function acenderBotao() {
    var b = document.querySelector('#pl-capa-servicos a.pl-capa-atalho[href="/shows.html"]');
    if (!b || b.classList.contains('pl-atalho-shows')) return;
    estilo();
    b.classList.add('pl-atalho-shows');
    b.innerHTML = '<span>🎤 Eventos e shows<small>agenda do fim de semana ›</small></span>';
    b.setAttribute('aria-label', 'Eventos e shows — agenda do fim de semana');
  }

  function montarCard() {
    var card = document.createElement('article');
    card.className = 'news-card pl-shows-destaque';
    card.setAttribute('data-shows-destaque', '1');
    var html = '<div class="pl-shows-topo"><strong>🎤 Shows do fim de semana</strong>' +
      '<span>de Torres a Criciúma, com cancelamentos</span></div><div class="pl-shows-lista">';
    itens.forEach(function (it) {
      html += '<a class="pl-shows-item" href="/shows.html">' +
        (it.img ? '<img src="' + it.img + '" alt="" loading="lazy">' : '') +
        '<span><span class="pl-shows-tag"></span><h3></h3><p></p></span></a>';
    });
    html += '</div><a class="pl-shows-cta" href="/shows.html">Ver todos os shows da região ›</a>';
    card.innerHTML = html;
    var nos = card.querySelectorAll('.pl-shows-item');
    itens.forEach(function (it, i) {
      nos[i].querySelector('.pl-shows-tag').textContent = it.tag;
      nos[i].querySelector('h3').textContent = it.titulo;
      nos[i].querySelector('p').textContent = it.texto;
      var img = nos[i].querySelector('img');
      if (img) img.alt = it.titulo;
    });
    return card;
  }

  function aplicar() {
    acenderBotao();
    if (!itens || !itens.length || aplicando) return;
    var grid = document.getElementById('news-grid');
    if (!grid) return;
    var existente = grid.querySelector('[data-shows-destaque]');
    if (!feedPrincipal()) {
      if (existente && !existente.classList.contains('hidden')) existente.classList.add('hidden');
      return;
    }
    aplicando = true;
    try {
      estilo();
      var card = existente || montarCard();
      if (card.classList.contains('hidden')) card.classList.remove('hidden');
      /* Alpha fixada primeiro, coluna em destaque depois; shows vem em
         seguida, nunca acima de nenhuma das duas. */
      var ancora = grid.querySelector('[data-coluna-destaque]') ||
        grid.querySelector('.card-fixado');
      var alvo = ancora ? ancora.nextSibling : grid.firstChild;
      if (card !== alvo) grid.insertBefore(card, alvo);
      if (grid.classList.contains('hidden')) grid.classList.remove('hidden');
    } finally { aplicando = false; }
  }

  fetch('/shows.html', { cache: 'no-cache' })
    .then(function (r) { return r.text(); })
    .then(function (html) {
      var doc = new DOMParser().parseFromString(html, 'text/html');
      var cards = doc.querySelectorAll('article.pl-card:not(.pl-cancel)');
      itens = [];
      cards.forEach(function (c) {
        if (itens.length >= 3) return;
        var h = c.querySelector('h3'), p = c.querySelector('.in p:not(.pl-fonte)'),
          tag = c.querySelector('.pl-tag'), img = c.querySelector('img');
        if (!h) return;
        itens.push({
          titulo: h.textContent.trim(),
          texto: p ? p.textContent.trim() : '',
          tag: tag ? tag.textContent.trim() : 'Show',
          img: img ? img.getAttribute('src') : ''
        });
      });
      aplicar();
    }).catch(function () { /* sem shows.html, só o botão aceso */ });

  acenderBotao();
  var grid = document.getElementById('news-grid');
  if (grid && window.MutationObserver) {
    new MutationObserver(function () { aplicar(); })
      .observe(grid, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
  }
  setInterval(aplicar, 5000);
})();
