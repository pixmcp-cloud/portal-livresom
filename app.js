/* Portal LivreSom — interações da página
   - Data de hoje em pt-BR
   - Rotação da barra de últimas notícias (breaking)
   - Filtro do menu por seção (Início / AMESC / Polícia / Esporte)
   - Filtro por cidade (botões 3D com ícone de jornal)
     Só um filtro fica ativo por vez: clicar numa cidade zera a seção
     do menu e vice-versa. "Todas as cidades" mostra o feed misturado.
*/

(function () {
  'use strict';

  /* ---- Data de hoje ---- */
  var dataEl = document.getElementById('data-hoje');
  if (dataEl) {
    var hoje = new Date();
    var dataFmt = hoje.toLocaleDateString('pt-BR', {
      weekday: 'long', day: '2-digit', month: 'long', year: 'numeric'
    });
    var horaFmt = hoje.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
    dataEl.textContent = dataFmt + ' · atualizado às ' + horaFmt;
  }

  /* ---- Barra de últimas notícias: rotação ---- */
  var breakingItens = [
    'Defesa Civil alerta para temporal com raios, rajadas de vento e alagamentos no Sul de SC',
    'Prefeitura de Gaivota esclarece patrocínio à Festa do Peixe e promete colaborar com investigações',
    'PRF apreende 80 kg de maconha na BR-101 em Torres',
    'Câmara de Criciúma aprova Selo Empresa Solidária',
    'Criciúma perde o acesso à Série A para o Fortaleza e fica na Série B em 2027',
    'Bom Pastor reabre dia 15 em Araranguá após obra de R$ 11,6 milhões',
    'Balneário Gaivota prepara três dias de festa para os 31 anos e o Réveillon 2027'
  ];
  var breakingEl = document.getElementById('breaking-text');
  var idx = 0;
  if (breakingEl && breakingItens.length > 1) {
    setInterval(function () {
      idx = (idx + 1) % breakingItens.length;
      breakingEl.textContent = breakingItens[idx];
    }, 6000);
  }

  /* ---- Corredor de LED: duplica o conteúdo para rolagem contínua ---- */
  var ledTrack = document.getElementById('led-track');
  if (ledTrack) {
    ledTrack.innerHTML += ledTrack.innerHTML;
  }

  /* ---- Filtros: seção do menu + cidade ---- */
  var navLinks = document.querySelectorAll('.main-nav .nav-link[data-filter]');
  var cityBtns = document.querySelectorAll('#city-buttons .city-btn');
  var headline = document.querySelector('.headline');
  var cards = document.querySelectorAll('#news-grid .news-card, #escolas .news-card');
  var latestItems = document.querySelectorAll('.latest-list li');
  var note = document.getElementById('filter-note');
  var secoes = document.getElementById('noticias');
  var escolasSec = document.getElementById('escolas');
  var latestSec = document.querySelector('.sidebar .latest');

  var rotulos = {
    todas: 'Mostrando todas as notícias do dia.',
    amesc: 'Mostrando notícias da AMESC.',
    policia: 'Mostrando notícias de Polícia.',
    esporte: 'Mostrando notícias de Esporte.',
    torres: 'Mostrando notícias de Torres/RS (extras).'
  };

  var nomesCidade = {
    todas: 'todas as cidades',
    sombrio: 'Sombrio',
    gaivota: 'Balneário Gaivota',
    ararangua: 'Araranguá',
    criciuma: 'Criciúma',
    turvo: 'Turvo',
    meleiro: 'Meleiro',
    'jacinto-machado': 'Jacinto Machado',
    'praia-grande': 'Praia Grande',
    'sao-joao-do-sul': 'São João do Sul',
    ermo: 'Ermo',
    'santa-rosa-do-sul': 'Santa Rosa do Sul',
    'passo-de-torres': 'Passo de Torres',
    'morro-grande': 'Morro Grande',
    'timbe-do-sul': 'Timbé do Sul',
    'arroio-do-silva': 'Balneário Arroio do Silva',
    torres: 'Torres/RS'
  };

  var filtroAtual = { cat: 'todas', cidade: 'todas' };

  function aplicarFiltros() {
    var visiveis = 0;

    /* Manchete: regional (data-city="regiao") só aparece no feed "Todas" */
    if (headline) {
      var mostrarHead = filtroAtual.cidade === 'todas' ||
        headline.getAttribute('data-city') === filtroAtual.cidade;
      headline.classList.toggle('hidden', !mostrarHead);
    }

    /* Grade + Escolas */
    cards.forEach(function (card) {
      var okCat = filtroAtual.cat === 'todas' ||
        card.getAttribute('data-cat') === filtroAtual.cat;
      var okCidade = filtroAtual.cidade === 'todas' ||
        card.getAttribute('data-city') === filtroAtual.cidade;
      var mostrar = okCat && okCidade;
      card.classList.toggle('hidden', !mostrar);
      if (mostrar) visiveis++;
    });

    /* Seção Escolas some inteira quando nenhum card dela está visível */
    if (escolasSec) {
      var visiveisEscolas = escolasSec.querySelectorAll('.news-card:not(.hidden)').length;
      escolasSec.classList.toggle('hidden', visiveisEscolas === 0);
    }

    /* Últimas notícias (lateral): filtra e esconde a seção se ficar vazia */
    var visiveisLatest = 0;
    latestItems.forEach(function (item) {
      var mostrar = filtroAtual.cidade === 'todas' ||
        item.getAttribute('data-city') === filtroAtual.cidade;
      item.classList.toggle('hidden', !mostrar);
      if (mostrar) visiveisLatest++;
    });
    if (latestSec) latestSec.classList.toggle('hidden', visiveisLatest === 0);

    /* Texto de apoio abaixo do título "Mais notícias" */
    if (note) {
      if (filtroAtual.cidade !== 'todas') {
        note.textContent = visiveis > 0
          ? 'Mostrando só as notícias de ' + nomesCidade[filtroAtual.cidade] + '.'
          : 'Nenhuma notícia de ' + nomesCidade[filtroAtual.cidade] +
            ' hoje — toque em “Todas as cidades” para ver o feed da região.';
      } else if (filtroAtual.cat !== 'todas') {
        note.textContent = rotulos[filtroAtual.cat] || rotulos.todas;
      } else {
        note.textContent = rotulos.todas;
      }
    }
  }

  function marcarAtivos() {
    navLinks.forEach(function (b) {
      b.classList.toggle('active', b.getAttribute('data-filter') === filtroAtual.cat);
    });
    cityBtns.forEach(function (b) {
      b.classList.toggle('active', b.getAttribute('data-city') === filtroAtual.cidade);
    });
  }

  navLinks.forEach(function (btn) {
    btn.addEventListener('click', function () {
      filtroAtual.cat = btn.getAttribute('data-filter');
      filtroAtual.cidade = 'todas';
      marcarAtivos();
      aplicarFiltros();
      if (secoes) secoes.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  cityBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      filtroAtual.cidade = btn.getAttribute('data-city');
      filtroAtual.cat = 'todas';
      marcarAtivos();
      aplicarFiltros();
      if (secoes) secoes.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });
})();
