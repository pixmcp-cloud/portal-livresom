/* Jogos do dia — editoria Esporte (ordem do Maikon 14/12/2026 22:27, ampliada 22:28:
   todas as competições com times brasileiros, agrupadas por competição).
   Dados em /jogos-do-dia.json, atualizados diariamente pela rotina
   portal-jogos-do-dia. Nunca inventar jogo, horário, canal ou placar:
   sem jogo confirmado, a competição entra em "pausa" com a data de volta. */
(function () {
  'use strict';
  var sec = document.getElementById('pl-jogos-dia');
  if (!sec) return;
  var loaded = false;

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function hojeSP() {
    return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Sao_Paulo', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  }
  function fmtData(iso) {
    var p = String(iso || '').split('-');
    return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : iso;
  }
  function statusJogo(j) {
    if (j.status === 'ao-vivo') return '<span class="pl-jogo-status pl-jogo-ao-vivo">● AO VIVO' + (j.minuto ? ' · ' + esc(j.minuto) : '') + '</span>';
    if (j.status === 'encerrado') return '<span class="pl-jogo-status">Encerrado</span>';
    return '<span class="pl-jogo-status pl-jogo-hora">' + esc(j.horario || 'Horário a confirmar') + '</span>';
  }
  function placar(j) {
    if (j.placar_mandante == null || j.placar_visitante == null) return '<span class="pl-jogo-x">x</span>';
    return '<span class="pl-jogo-placar">' + esc(j.placar_mandante) + ' <small>x</small> ' + esc(j.placar_visitante) + '</span>';
  }
  function cardJogo(j) {
    var meta = [j.detalhe, j.estadio, j.canal ? '📺 ' + j.canal : ''].filter(Boolean).map(esc).join(' · ');
    return '<article class="pl-jogo-card" data-busca="' + esc((j.mandante + ' ' + j.visitante).toLowerCase()) + '">' +
      '<div class="pl-jogo-topo">' + statusJogo(j) + (j.horario && j.status !== 'agendado' ? '<span class="pl-jogo-quando">' + esc(j.horario) + '</span>' : '') + '</div>' +
      '<div class="pl-jogo-times"><span class="pl-jogo-time">' + esc(j.mandante) + '</span>' + placar(j) +
      '<span class="pl-jogo-time pl-jogo-visitante">' + esc(j.visitante) + '</span></div>' +
      (meta ? '<p class="pl-jogo-meta">' + meta + '</p>' : '') + '</article>';
  }

  function cardLista(j, comData) {
    var meta = [j.competicao, j.detalhe, j.estadio, j.canal ? '📺 ' + j.canal : ''].filter(Boolean).map(esc).join(' · ');
    var quando = comData ? esc(j.data || '') + (j.horario ? ' · ' + esc(j.horario) : '') : esc(j.data || '');
    return '<article class="pl-jogo-card" data-busca="' + esc(((j.mandante||'') + ' ' + (j.visitante||'') + ' ' + (j.competicao||'')).toLowerCase()) + '">' +
      '<div class="pl-jogo-topo"><span class="pl-jogo-status pl-jogo-hora">' + quando + '</span></div>' +
      '<div class="pl-jogo-times"><span class="pl-jogo-time">' + esc(j.mandante) + '</span>' + placar(j) +
      '<span class="pl-jogo-time pl-jogo-visitante">' + esc(j.visitante) + '</span></div>' +
      (meta ? '<p class="pl-jogo-meta">' + meta + '</p>' : '') + '</article>';
  }
  function secaoCards(titulo, lista, comData) {
    if (!Array.isArray(lista) || !lista.length) return '';
    return '<h3 class="pl-jogos-comp">' + titulo + '</h3><div class="pl-jogos-grid">' +
      lista.map(function (j) { return cardLista(j, comData); }).join('') + '</div>';
  }
  function secaoDestaques(lista) {
    if (!Array.isArray(lista) || !lista.length) return '';
    return '<h3 class="pl-jogos-comp">⭐ Destaques · Criciúma, Flamengo, Inter, Grêmio e amador</h3><div class="pl-jogos-grid">' +
      lista.map(function (x) {
        return '<article class="pl-jogo-card pl-destaque" style="border-top:4px solid ' + esc(x.cor || '#f3d27a') + '" data-busca="' + esc((x.time + ' ' + x.texto).toLowerCase()) + '">' +
          '<strong class="pl-destaque-time">' + esc(x.time) + '</strong><p class="pl-jogo-meta">' + esc(x.texto) + '</p></article>';
      }).join('') + '</div>';
  }
  function secaoTabelas(lista) {
    if (!Array.isArray(lista) || !lista.length) return '';
    return '<h3 class="pl-jogos-comp">🏆 Tabelas e classificação</h3><div class="pl-jogos-grid">' +
      lista.map(function (t) {
        var linhas = (t.linhas || []).map(function (l) {
          return '<div class="pl-tabela-linha"><span class="pl-tabela-pos">' + esc(l[0]) + '</span><span class="pl-tabela-time">' + esc(l[1]) + '</span>' +
            (l[2] ? '<strong>' + esc(l[2]) + ' pts</strong>' : '') + '</div>';
        }).join('');
        return '<article class="pl-jogo-card" data-busca="' + esc(t.nome.toLowerCase()) + '"><strong class="pl-destaque-time">' + esc(t.nome) + '</strong>' +
          linhas + (t.nota ? '<p class="pl-jogo-meta">' + esc(t.nota) + '</p>' : '') + '</article>';
      }).join('') + '</div>';
  }
  function ligarBuscaEAudio(d) {
    var input = sec.querySelector('.pl-jogos-busca');
    if (input) input.addEventListener('input', function () {
      var q = input.value.trim().toLowerCase();
      sec.querySelectorAll('[data-busca]').forEach(function (el) {
        el.style.display = !q || el.getAttribute('data-busca').indexOf(q) > -1 ? '' : 'none';
      });
    });
    var btn = sec.querySelector('.pl-jogos-ouvir');
    if (btn) btn.addEventListener('click', function () {
      if (!('speechSynthesis' in window)) return;
      if (speechSynthesis.speaking) { speechSynthesis.cancel(); btn.textContent = '▶ Ouvir resumo'; return; }
      var partes = ['Portal LivreSom Esporte.'];
      (d.competicoes || []).forEach(function (c) {
        (c.jogos || []).forEach(function (j) {
          partes.push(c.nome + ': ' + j.mandante + (j.placar_mandante != null ? ' ' + j.placar_mandante + ' a ' + j.placar_visitante + ' ' : ' contra ') + j.visitante + (j.status === 'encerrado' ? ', encerrado.' : j.horario ? ', às ' + j.horario + '.' : '.'));
        });
      });
      (d.destaques || []).forEach(function (x) { partes.push(x.time + '. ' + x.texto); });
      var u = new SpeechSynthesisUtterance(partes.join(' '));
      u.lang = 'pt-BR'; u.rate = 1.05;
      u.onend = u.onerror = function () { btn.textContent = '▶ Ouvir resumo'; };
      btn.textContent = '⏸ Parar';
      speechSynthesis.speak(u);
    });
  }
  function render(d) {
    var hoje = hojeSP();
    var titulo = d.data === hoje ? '⚽ Jogos de hoje' : '⚽ Jogos de ' + fmtData(d.data);
    var html = '<div class="pl-jogos-head"><h2>' + titulo + '</h2>' +
      '<span class="pl-jogos-data">' + fmtData(d.data) + '</span></div>' +
      '<div class="pl-jogos-tools"><input class="pl-jogos-busca" type="search" placeholder="Buscar time ou competição…" aria-label="Buscar time ou competição nos jogos">' +
      '<button type="button" class="pl-jogos-ouvir">▶ Ouvir resumo</button></div>';
    var comps = Array.isArray(d.competicoes) ? d.competicoes : [];
    if (!comps.length) {
      html += '<p class="pl-jogos-vazio">Nenhum jogo de time brasileiro confirmado para hoje.</p>';
    }
    comps.forEach(function (c) {
      html += '<h3 class="pl-jogos-comp">' + esc(c.nome) + '</h3><div class="pl-jogos-grid">' +
        (c.jogos || []).map(cardJogo).join('') + '</div>';
    });
    html += secaoCards('📅 Próximos jogos', d.proximos, true);
    html += secaoCards('✅ Resultados recentes', d.resultados, false);
    html += secaoDestaques(d.destaques);
    html += secaoTabelas(d.tabelas);
    if (Array.isArray(d.pausa) && d.pausa.length) {
      html += '<h3 class="pl-jogos-comp pl-jogos-pausa-titulo">Em pausa · quando volta</h3><div class="pl-jogos-pausa">' +
        d.pausa.map(function (p) {
          return '<div class="pl-jogos-pausa-item"><strong>' + esc(p.nome) + '</strong><span>' + esc(p.nota) + '</span></div>';
        }).join('') + '</div>';
    }
    if (d.fonte) {
      html += '<p class="pl-jogos-fonte">Fonte: ' +
        (d.fonte_url ? '<a href="' + esc(d.fonte_url) + '" target="_blank" rel="noopener noreferrer">' + esc(d.fonte) + '</a>' : esc(d.fonte)) +
        ' · horários de Brasília</p>';
    }
    sec.innerHTML = html;
    ligarBuscaEAudio(d);
  }
  function load() {
    if (loaded) return;
    loaded = true;
    fetch('/jogos-do-dia.json', { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(render)
      .catch(function () { loaded = false; sec.hidden = true; });
  }
  window.PLJogos = {
    toggle: function (show) {
      sec.hidden = !show;
      if (show) load();
    }
  };
  if (new URLSearchParams(location.search).get('categoria') === 'esporte') window.PLJogos.toggle(true);
})();
