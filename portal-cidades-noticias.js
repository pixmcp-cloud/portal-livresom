'use strict';
/* Portal LivreSom — notícias por cidade dentro de /cidades.html (2026-12-12).
   Lista do noticias.json da cidade selecionada no seletor IBGE existente;
   dados IBGE e seletor da home não são tocados. */
(function () {
  var select = document.getElementById('cid-select');
  var titulo = document.getElementById('pl-cid-noticias-titulo');
  var status = document.getElementById('pl-cid-noticias-status');
  var grade = document.getElementById('pl-cid-noticias-grade');
  if (!select || !grade || !window.PortalCards) return;
  var PRIORIDADE = { 'sombrio': true, 'gaivota': true };

  function render() {
    var slug = select.value;
    var opt = select.options[select.selectedIndex];
    var nome = opt ? opt.textContent : slug;
    if (!slug || select.disabled) return;
    if (titulo) {
      titulo.textContent = 'Notícias de ' + nome + (PRIORIDADE[slug] ? ' ★' : '');
    }
    if (status) status.textContent = 'Carregando notícias de ' + nome + '…';
    window.PortalCards.carregarNoticias().then(function (records) {
      if (select.value !== slug) return;
      var daCidade = window.PortalCards.ordenar(records.filter(function (r) {
        return window.PortalCards.pertenceCidade(r, slug, nome);
      }));
      grade.replaceChildren.apply(grade, daCidade.map(window.PortalCards.criarCard));
      if (status) {
        status.textContent = daCidade.length
          ? daCidade.length + (daCidade.length === 1 ? ' notícia publicada de ' : ' notícias publicadas de ') + nome + ', da mais recente para a mais antiga.'
          : 'Ainda não há notícias publicadas de ' + nome + ' no Portal LivreSom. A cobertura dos 17 municípios é diária — volte em breve.';
      }
    }).catch(function () {
      if (status) status.textContent = 'Não foi possível carregar as notícias agora. Atualize a página.';
    });
  }
  select.addEventListener('change', function () {
    try {
      var u = new URL(location.href);
      u.searchParams.set('cidade', select.value);
      history.replaceState(null, '', u);
    } catch (e) {}
    render();
  });
  document.querySelectorAll('[data-pl-cidade]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var slug = btn.getAttribute('data-pl-cidade');
      if (select.value !== slug) {
        select.value = slug;
        select.dispatchEvent(new Event('change', { bubbles: true }));
      } else {
        render();
      }
      var painel = document.getElementById('pl-cid-noticias');
      if (painel && painel.scrollIntoView) painel.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });
  /* cidades.js popula o seletor de forma assíncrona: espera ele habilitar. */
  var tentativas = 0;
  var timer = setInterval(function () {
    tentativas++;
    if (!select.disabled && select.options.length > 1) {
      clearInterval(timer);
      render();
    } else if (tentativas > 60) {
      clearInterval(timer);
    }
  }, 250);
})();
