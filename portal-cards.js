'use strict';
/* Portal LivreSom — helpers compartilhados de cards (busca + notícias por cidade).
   Acréscimo estrutural escopado (2026-12-12): não altera identidade, menus nem feed. */
(function () {
  function normalizar(s) {
    return String(s == null ? '' : s)
      .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
      .toLowerCase().trim();
  }
  function formatarDataHora(r) {
    var p = String(r.data || '').split('-');
    var d = p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : (r.data || '');
    return r.hora ? d + ' hr' + r.hora : d;
  }
  function urlMateria(r) { return '/noticias/' + r.slug + '.html'; }
  function urlImagem(r) {
    var img = r.imagem;
    if (typeof img !== 'string' || !/^[a-zA-Z0-9_.-]+\.(?:jpg|jpeg|png|webp)$/i.test(img) || img.indexOf('..') !== -1) return null;
    return '/images/' + img;
  }
  function ordenar(records) {
    return records.slice().sort(function (a, b) {
      var ka = (a.data || '') + ' ' + (a.hora || '00:00');
      var kb = (b.data || '') + ' ' + (b.hora || '00:00');
      return kb < ka ? -1 : kb > ka ? 1 : 0;
    });
  }
  /* Busca por título, cidade e categoria, sem acento/caixa; todos os termos precisam casar. */
  function buscar(records, consulta) {
    var termos = normalizar(consulta).split(/\s+/).filter(Boolean);
    if (!termos.length) return [];
    return ordenar(records.filter(function (r) {
      var alvo = normalizar([r.titulo, r.cidade, r.categoria].join(' '));
      return termos.every(function (t) { return alvo.indexOf(t) !== -1; });
    }));
  }
  var ALIASES = {
    'arroio-do-silva': ['balneario arroio do silva', 'arroio do silva'],
    'gaivota': ['balneario gaivota', 'gaivota'],
    'torres': ['torres', 'torres/rs']
  };
  /* cidade_key nem sempre vem preenchido (muita matéria regional): casa também pelo nome. */
  function pertenceCidade(r, slug, nome) {
    if (r.cidade_key === slug) return true;
    var nomes = ALIASES[slug] || [normalizar(String(nome || '').replace(/\/RS$/, ''))];
    return nomes.indexOf(normalizar(r.cidade)) !== -1;
  }
  function criarCard(r) {
    var card = document.createElement('article');
    card.className = 'news-card pl-card';
    var img = urlImagem(r);
    if (img) {
      var fig = document.createElement('figure');
      fig.className = 'news-thumb';
      var aImg = document.createElement('a');
      aImg.href = urlMateria(r);
      var im = document.createElement('img');
      im.src = img; im.alt = r.img_alt || r.titulo || ''; im.loading = 'lazy';
      im.addEventListener('error', function () { fig.remove(); });
      aImg.appendChild(im); fig.appendChild(aImg); card.appendChild(fig);
    }
    var body = document.createElement('div');
    body.className = 'news-card-body';
    var meta = document.createElement('span');
    meta.className = 'section-label';
    meta.textContent = [r.categoria, r.cidade, formatarDataHora(r)].filter(Boolean).join(' · ');
    var h = document.createElement('h3');
    var a = document.createElement('a');
    a.href = urlMateria(r); a.textContent = r.titulo || '';
    h.appendChild(a);
    body.appendChild(meta); body.appendChild(h);
    if (r.resumo) {
      var p = document.createElement('p');
      p.textContent = r.resumo;
      body.appendChild(p);
    }
    card.appendChild(body);
    return card;
  }
  var cache = null;
  function carregarNoticias() {
    if (!cache) {
      cache = fetch('/noticias.json', { cache: 'no-cache' })
        .then(function (resp) { if (!resp.ok) throw new Error(resp.status); return resp.json(); })
        .then(function (d) { return Array.isArray(d) ? d : (d.noticias || []); });
    }
    return cache;
  }
  window.PortalCards = {
    normalizar: normalizar, formatarDataHora: formatarDataHora,
    urlMateria: urlMateria, urlImagem: urlImagem, ordenar: ordenar,
    buscar: buscar, pertenceCidade: pertenceCidade, criarCard: criarCard,
    carregarNoticias: carregarNoticias
  };
})();
