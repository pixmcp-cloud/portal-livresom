'use strict';
/* Portal LivreSom — busca interna da home (2026-12-12).
   Bloco escopado próprio; o feed normal (com a matéria fixada no topo) não é
   tocado: ao limpar a busca, a home volta exatamente como estava. */
(function () {
  var form = document.getElementById('pl-busca-form');
  var input = document.getElementById('pl-busca-input');
  var limpar = document.getElementById('pl-busca-limpar');
  var secao = document.getElementById('pl-busca-resultados');
  var grade = document.getElementById('pl-busca-grade');
  var status = document.getElementById('pl-busca-status');
  var main = document.getElementById('home-content');
  if (!form || !input || !secao || !grade || !window.PortalCards) return;

  // Banner Web Rádio só na página inicial (ordem Maikon 14/12/2026 21:12).
  var radioBanner = document.querySelector('#inicio .pl-web-radio.pl-radio-banner');
  function mostrarFeed() {
    if (radioBanner) radioBanner.hidden = new URLSearchParams(location.search).has('dia') ||
        new URLSearchParams(location.search).has('categoria') || (document.getElementById('city-select')?.value || 'todas') !== 'todas';
    secao.hidden = true;
    grade.replaceChildren();
    if (status) status.textContent = '';
    if (limpar) limpar.hidden = true;
    if (main) main.classList.remove('pl-busca-oculto');
  }
  var request = 0;
  function executar(consulta) {
    var revision = ++request;
    if (!consulta.trim()) { mostrarFeed(); return; }
    if (radioBanner) radioBanner.hidden = true;
    if (limpar) limpar.hidden = false;
    secao.hidden = false;
    if (main) main.classList.add('pl-busca-oculto');
    if (status) status.textContent = 'Buscando…';
    window.PortalCards.carregarNoticias().then(function (records) {
      if (revision !== request || input.value.trim() !== consulta.trim()) return;
      var day = document.getElementById('ed-picker')?.value;
      var achados = window.PortalCards.buscar(records, consulta).filter(function (r) { return !r.fixado && r.data === day; }); // fixada só no feed principal (Maikon 14/12/2026 21:17)
      grade.replaceChildren.apply(grade, achados.map(window.PortalCards.criarCard));
      if (status) {
        status.textContent = achados.length
          ? achados.length + (achados.length === 1 ? ' notícia encontrada para “' : ' notícias encontradas para “') + consulta.trim() + '”.'
          : 'Nenhuma notícia encontrada para “' + consulta.trim() + '”. Tente outra palavra, cidade ou categoria.';
      }
    }).catch(function () {
      if (status) status.textContent = 'Busca indisponível no momento. Atualize a página e tente de novo.';
    });
  }
  document.addEventListener('portal:edition-change', function () { if (input.value.trim()) executar(input.value); });
  var timer = null;
  input.addEventListener('input', function () {
    clearTimeout(timer);
    timer = setTimeout(function () { executar(input.value); }, 250);
  });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    clearTimeout(timer);
    executar(input.value);
  });
  if (limpar) limpar.addEventListener('click', function () {
    input.value = '';
    mostrarFeed();
    input.focus();
  });
  var q = new URLSearchParams(location.search).get('busca');
  if (q) { input.value = q; executar(q); }
})();
