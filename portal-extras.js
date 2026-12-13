'use strict';
/* Portal LivreSom — acréscimos estruturais escopados (2026-12-12, lote 2).
   1) Registra o service worker (PWA) de forma defensiva: se falhar, a
      página segue normal, sem erro visível.
   2) Preenche os espaços de anúncio PRÓPRIOS (placeholder -> /anuncie.html).
      Sem rede externa de anúncios, sem AdSense, sem rastreamento.
   3) "Mais lidas": bloco nasce OCULTO e só aparece se existir
      /mais-lidas.json com dados reais e recentes (gerado a partir do GA4
      por tools/gerar-mais-lidas.py). Sem medição, nada é exibido —
      nunca ranking inventado nem números falsos. */
(function () {
  /* ---------- 1) PWA: registro defensivo do service worker ---------- */
  try {
    if ('serviceWorker' in navigator &&
        (location.protocol === 'https:' || location.hostname === 'localhost')) {
      window.addEventListener('load', function () {
        navigator.serviceWorker.register('/sw.js', { scope: '/' })
          .catch(function () { /* PWA é melhoria progressiva: falha não quebra nada */ });
      });
    }
  } catch (e) { /* idem */ }

  /* ---------- 2) Espaços de anúncio próprios ---------- */
  function caixaAnuncio() {
    var a = document.createElement('a');
    a.className = 'pl-ad-box';
    a.href = '/anuncie.html';
    a.setAttribute('aria-label', 'Publicidade: anuncie no Portal LivreSom');
    var rotulo = document.createElement('span');
    rotulo.className = 'pl-ad-rotulo';
    rotulo.textContent = 'Publicidade';
    var titulo = document.createElement('span');
    titulo.className = 'pl-ad-titulo';
    titulo.textContent = 'Anuncie no Portal LivreSom';
    var sub = document.createElement('span');
    sub.className = 'pl-ad-sub';
    sub.textContent = 'Sua marca nas notícias do Sul de Santa Catarina — saiba como anunciar';
    a.appendChild(rotulo); a.appendChild(titulo); a.appendChild(sub);
    return a;
  }
  function preencherSlot(el) {
    if (!el || el.dataset.plAdPreenchido) return;
    el.dataset.plAdPreenchido = '1';
    el.classList.add('pl-ad');
    el.removeAttribute('hidden');
    el.appendChild(caixaAnuncio());
  }
  /* Ordem do Maikon (2026-12-12 22:51): NENHUM espaço publicitário acima
     da matéria fixada e apenas UM na home, imediatamente abaixo dela
     (inserido no feed logo após o 1º card). Slots de topo/pós-manchete/
     sidebar removidos do HTML. */
  /* Slot dentro da matéria (matérias futuras, via gerar-portal.py). */
  var slotsMateria = document.querySelectorAll('[data-ad-slot="materia"]');
  for (var i = 0; i < slotsMateria.length; i++) preencherSlot(slotsMateria[i]);

  /* Único anúncio da home: imediatamente abaixo da matéria fixada
     (1º card do feed). Observamos a grade e mantemos a posição mesmo
     se ela for redesenhada — sempre de forma idempotente. */
  var grade = document.getElementById('news-grid');
  if (grade) {
    var inserindo = false;
    function inserirNoFeed() {
      var existente = grade.querySelector('.pl-ad-feed');
      var cards0 = grade.querySelectorAll(':scope > .news-card');
      if (existente) {
        if (cards0.length && existente.previousElementSibling !== cards0[0]) cards0[0].after(existente);
        return;
      }
      if (inserindo) return;
      var cards = grade.querySelectorAll(':scope > .news-card');
      if (cards.length < 2) return; /* grade curta: sem anúncio */
      inserindo = true;
      var slot = document.createElement('div');
      slot.className = 'pl-ad pl-ad-feed';
      slot.dataset.adSlot = 'home-feed';
      slot.dataset.plAdPreenchido = '1';
      slot.appendChild(caixaAnuncio());
      cards[0].after(slot); /* imediatamente abaixo da fixada (1º card) */
      inserindo = false;
    }
    inserirNoFeed();
    if (window.MutationObserver) {
      var timer = null;
      new MutationObserver(function () {
        clearTimeout(timer);
        timer = setTimeout(inserirNoFeed, 300);
      }).observe(grade, { childList: true });
    }
  }

  /* ---------- 3) Mais lidas (desligado até existir medição real) ---------- */
  var bloco = document.getElementById('pl-mais-lidas');
  var lista = document.getElementById('pl-mais-lidas-lista');
  if (bloco && lista && window.fetch) {
    fetch('/mais-lidas.json', { cache: 'no-cache' })
      .then(function (resp) { if (!resp.ok) throw new Error(resp.status); return resp.json(); })
      .then(function (dados) {
        var itens = dados && Array.isArray(dados.itens) ? dados.itens : [];
        var gerado = dados && dados.gerado_em ? Date.parse(dados.gerado_em) : NaN;
        var idadeDias = (Date.now() - gerado) / 86400000;
        var validos = itens.filter(function (it) {
          return it && typeof it.slug === 'string' && /^[a-z0-9-]+$/.test(it.slug) &&
                 typeof it.titulo === 'string' && it.titulo.trim();
        }).slice(0, 5);
        /* Só exibe com dado real, recente (<= 7 dias) e ranking completo. */
        if (validos.length < 3 || !(idadeDias >= 0 && idadeDias <= 7)) return;
        validos.forEach(function (it) {
          var li = document.createElement('li');
          var a = document.createElement('a');
          a.href = '/noticias/' + it.slug + '.html';
          a.textContent = it.titulo;
          li.appendChild(a);
          lista.appendChild(li);
        });
        bloco.removeAttribute('hidden');
      })
      .catch(function () { /* sem medição: bloco continua oculto */ });
  }
})();
