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
    "Prefeitura de Criciúma remove mais de 9,4 toneladas de cabos inativos das ruas",
    "Festa da Família do CRAS celebra vínculos e conquistas em Araranguá",
    "Agricultura de Sombrio soma mais de 5 mil horas de serviços com máquinas agrícolas",
    "Revitalização da Praça da Santa Luzia será entregue nesta sexta-feira em Criciúma",
    "Promotor Gabriel Meyer recebe Moção de Reconhecimento da Câmara de Araranguá por mais de uma década de atuação",
    "MPF cobra transparência sobre novos valores do pedágio na BR-101",
    "Papai Noel é afastado após ser flagrado assistindo a vídeos pornográficos em shopping de Araranguá"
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

  /* ---- Tempo ao vivo (Open-Meteo, sem chave) ----
     Atualiza a temperatura do topo, os 3 cartões de Tempo e a previsão
     de 7 dias de cada cidade. Se a consulta falhar, os valores fixos
     do HTML ficam como estão. Atualiza a cada 30 minutos. */
  var cidadesTempo = [
    { chave: 'sombrio', lat: -29.11, lon: -49.81 },
    { chave: 'ararangua', lat: -28.94, lon: -49.49 },
    { chave: 'criciuma', lat: -28.68, lon: -49.37 }
  ];

  var condicoes = {
    0: 'Céu limpo', 1: 'Quase limpo', 2: 'Parcialmente nublado', 3: 'Nublado',
    45: 'Nevoeiro', 48: 'Nevoeiro', 51: 'Garoa', 53: 'Garoa', 55: 'Garoa',
    56: 'Garoa congelante', 57: 'Garoa congelante',
    61: 'Chuva fraca', 63: 'Chuva', 65: 'Chuva forte',
    66: 'Chuva congelante', 67: 'Chuva congelante',
    71: 'Neve fraca', 73: 'Neve', 75: 'Neve forte', 77: 'Granizo fino',
    80: 'Pancadas de chuva', 81: 'Pancadas de chuva', 82: 'Pancadas fortes',
    85: 'Pancadas de neve', 86: 'Pancadas de neve',
    95: 'Temporal', 96: 'Temporal com granizo', 99: 'Temporal com granizo'
  };
  var condCurta = {
    0: 'Limpo', 1: 'Limpo', 2: 'Nublado', 3: 'Nublado',
    45: 'Nevoeiro', 48: 'Nevoeiro', 51: 'Garoa', 53: 'Garoa', 55: 'Garoa',
    56: 'Garoa', 57: 'Garoa', 61: 'Chuva', 63: 'Chuva', 65: 'Chuva',
    66: 'Chuva', 67: 'Chuva', 71: 'Neve', 73: 'Neve', 75: 'Neve',
    77: 'Neve', 80: 'Chuva', 81: 'Chuva', 82: 'Chuva', 85: 'Neve',
    86: 'Neve', 95: 'Temporal', 96: 'Temporal', 99: 'Temporal'
  };
  var diasSemana = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];

  function rumoVento(graus) {
    var dirs = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
      'S', 'SSO', 'SO', 'OSO', 'O', 'ONO', 'NO', 'NNO'];
    return dirs[Math.round(graus / 22.5) % 16];
  }

  function dataCurta(iso) {
    var partes = iso.split('-');
    return partes[2] + '/' + partes[1];
  }

  function diaSemana(iso) {
    var d = new Date(iso + 'T12:00:00');
    return diasSemana[d.getDay()];
  }

  function atualizarTempo() {
    var lats = cidadesTempo.map(function (c) { return c.lat; }).join(',');
    var lons = cidadesTempo.map(function (c) { return c.lon; }).join(',');
    var url = 'https://api.open-meteo.com/v1/forecast?latitude=' + lats +
      '&longitude=' + lons +
      '&current=temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,wind_direction_10m' +
      '&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max' +
      '&timezone=America%2FSao_Paulo&forecast_days=7';
    fetch(url).then(function (resp) {
      if (!resp.ok) throw new Error('HTTP ' + resp.status);
      return resp.json();
    }).then(function (dados) {
      var lista = Array.isArray(dados) ? dados : [dados];
      lista.forEach(function (cid, i) {
        var chave = cidadesTempo[i].chave;
        var cur = cid.current;
        var dia = cid.daily;
        var card = document.querySelector('.weather-card[data-cidade="' + chave + '"]');
        if (!card) return;

        var temp = card.querySelector('.w-temp');
        if (temp) temp.textContent = Math.round(cur.temperature_2m) + '°C';
        var cond = card.querySelector('.w-cond');
        if (cond) cond.textContent = condicoes[cur.weather_code] || '—';
        var det = card.querySelector('.w-detail');
        if (det) {
          det.innerHTML =
            'Máx. ' + Math.round(dia.temperature_2m_max[0]) + '°C · Mín. ' +
            Math.round(dia.temperature_2m_min[0]) + '°C<br>' +
            'Chuva: ' + (dia.precipitation_probability_max[0] == null ? '—' : dia.precipitation_probability_max[0] + '%') +
            ' · Sensação ' + Math.round(cur.apparent_temperature) + '°C<br>' +
            'Vento ' + rumoVento(cur.wind_direction_10m) + ' ' +
            Math.round(cur.wind_speed_10m) + ' km/h · Umidade ' +
            cur.relative_humidity_2m + '%';
        }
        var next = card.querySelector('.w-next');
        if (next) {
          next.textContent = 'Amanhã (' + dataCurta(dia.time[1]) + '): ' +
            (condicoes[dia.weather_code[1]] || '—').toLowerCase() + ', máx. ' +
            Math.round(dia.temperature_2m_max[1]) + '°C, ' +
            (dia.precipitation_probability_max[1] == null ? '—' : dia.precipitation_probability_max[1] + '%') +
            ' de chance';
        }

        /* Faixa de 7 dias dentro do cartão */
        var faixa = card.querySelector('.w-week');
        if (!faixa) {
          faixa = document.createElement('div');
          faixa.className = 'w-week';
          card.appendChild(faixa);
        }
        var htmlSemana = '';
        for (var d = 0; d < 7; d++) {
          htmlSemana += '<div class="w-day"><span class="w-day-name">' +
            (d === 0 ? 'Hoje' : diaSemana(dia.time[d])) + '</span>' +
            '<span class="w-day-cond">' + (condCurta[dia.weather_code[d]] || '—') + '</span>' +
            '<span class="w-day-temp">' + Math.round(dia.temperature_2m_max[d]) + '° / ' +
            Math.round(dia.temperature_2m_min[d]) + '°</span>' +
            '<span class="w-day-rain">' +
            (dia.precipitation_probability_max[d] == null ? '—' : dia.precipitation_probability_max[d] + '%') +
            ' chuva</span></div>';
        }
        faixa.innerHTML = htmlSemana;

        /* Topo: temperatura de Sombrio */
        if (chave === 'sombrio') {
          var miniTemp = document.getElementById('mini-temp');
          if (miniTemp) miniTemp.textContent = Math.round(cur.temperature_2m) + '°C';
          var miniCond = document.getElementById('mini-cond');
          if (miniCond) {
            miniCond.textContent = (condicoes[cur.weather_code] || '—') + ' · Sombrio';
          }
        }
      });
      var upd = document.getElementById('weather-updated');
      if (upd) {
        var agora = new Date();
        upd.textContent = 'atualizado às ' +
          agora.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
      }
    }).catch(function () {
      /* Sem conexão com o serviço: mantém os valores fixos do HTML. */
    });
  }

  atualizarTempo();
  setInterval(atualizarTempo, 30 * 60 * 1000);
})();
