/* Formulário do gerador de recibo — Portal LivreSom.
   Cinco frentes de venda (ordens do Maikon, 18/12/2026 16:18, 16:23 e 16:24):
   - Patrocínio da coluna: R$ 100 rodapé + página simples / R$ 200 rodapé,
     banner + página premium / personalizado; 70% colunista, 30% Portal
     sempre em dinheiro, permuta automática fora dos 30%.
   - Publicidade no feed: R$ 200 rodapé do feed + página simples /
     R$ 400 banner no feed, rodapé + página premium; preço fechado, só em
     dinheiro, 70% Portal e 30% de comissão do colunista vendedor.
   Gerar SÓ no clique explícito em Gerar recibo: Enter não envia, clique
   duplo é travado e o token de idempotência impede duplicar. Arquivo
   externo versionado: JS inline era bloqueado pelo CSP da página. */
(function () {
  'use strict';
  function init() {
    var form = document.getElementById('form-recibo');
    var prev = document.getElementById('divisao-preview');
    if (!form || !prev) return;
    var inicio = document.getElementById('inicio');
    var venc = document.getElementById('vencimento');
    var valorInput = document.getElementById('valor');
    var pers = document.getElementById('valor-personalizado');
    var pctDin = document.getElementById('pct-dinheiro');
    var pctPerm = document.getElementById('pct-permuta');
    var blocoColuna = document.getElementById('bloco-coluna');
    var blocoFeed = document.getElementById('bloco-feed');
    var blocoBm = document.getElementById('bloco-bm');
    var blocoHor = document.getElementById('bloco-horoscopo');
    var blocoTempo = document.getElementById('bloco-tempo');
    var blocoTopo = document.getElementById('bloco-topo');
    var blocoResumo = document.getElementById('bloco-resumo');
    var blocoBomDia = document.getElementById('bloco-bom-dia');
    var blocoEsporte = document.getElementById('bloco-esporte');
    var blocoVideos = document.getElementById('bloco-videos');
    var descPlano = document.getElementById('descricao-plano');
    var textoDivisao = document.getElementById('texto-divisao');
    var clienteSel = document.getElementById('cliente');
    var nomeInput = document.getElementById('cliente-nome');
    var contatoInput = document.getElementById('cliente-contato');
    var nomeBmInput = document.getElementById('cliente-nome-bm');
    var contatoBmInput = document.getElementById('cliente-contato-bm');
    var linkBmInput = document.getElementById('cliente-link-bm');
    var nomeHorInput = document.getElementById('cliente-nome-hor');
    var contatoHorInput = document.getElementById('cliente-contato-hor');
    var linkHorInput = document.getElementById('cliente-link-hor');
    var campoLinkHor = document.getElementById('campo-link-hor');
    var nomeTempoInput = document.getElementById('cliente-nome-tempo');
    var contatoTempoInput = document.getElementById('cliente-contato-tempo');
    var nomeTopoInput = document.getElementById('cliente-nome-topo');
    var contatoTopoInput = document.getElementById('cliente-contato-topo');
    var nomeResumoInput = document.getElementById('cliente-nome-resumo');
    var contatoResumoInput = document.getElementById('cliente-contato-resumo');
    var nomeBomDiaInput = document.getElementById('cliente-nome-bomdia');
    var contatoBomDiaInput = document.getElementById('cliente-contato-bomdia');
    var nomeEsporteInput = document.getElementById('cliente-nome-esporte');
    var contatoEsporteInput = document.getElementById('cliente-contato-esporte');
    var nomeVideosInput = document.getElementById('cliente-nome-videos');
    var contatoVideosInput = document.getElementById('cliente-contato-videos');
    function brl(c) {
      return 'R$ ' + (c / 100).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }
    function parse(v) {
      v = (v || '').replace(/[^0-9.,]/g, '');
      if (v.indexOf(',') >= 0) v = v.replace(/\./g, '').replace(',', '.');
      var n = parseFloat(v);
      return isNaN(n) ? 0 : Math.round(n * 100);
    }
    function frente() {
      var r = document.querySelector('input[name=frente]:checked');
      return r ? r.value : 'coluna';
    }
    function opcao() {
      var r = document.querySelector('input[name=valor_opcao]:checked');
      return r ? r.value : '200';
    }
    function opcaoFeed() {
      var r = document.querySelector('input[name=valor_feed]:checked');
      return r ? r.value : '200';
    }
    function opcaoTopo() {
      var r = document.querySelector('input[name=valor_topo]:checked');
      return r ? r.value : '800';
    }
    function opcaoHoroscopo() {
      var r = document.querySelector('input[name=valor_horoscopo]:checked');
      return r ? r.value : '70';
    }
    function opcaoEsporte() {
      var r = document.querySelector('input[name=valor_esporte]:checked');
      return r ? r.value : '200';
    }
    function clampPct(el) {
      if (!el) return 100;
      var n = parseInt(el.value, 10);
      if (isNaN(n)) n = 0;
      return Math.max(0, Math.min(100, n));
    }
    var textosPlano = {
      simples: '<b>📄 Patrocínio de rodapé + página simples</b>' +
        'Descrição que vai no recibo: patrocínio de rodapé na coluna, sinalizado como patrocínio, ' +
        'com página simples do patrocinador no Portal, informações do negócio e botão de contato.',
      premium: '<b>⭐ Patrocínio de rodapé, banner + página premium</b>' +
        'Descrição que vai no recibo: patrocínio de rodapé e banner na coluna, sinalizado como patrocínio, ' +
        'com página premium exclusiva do patrocinador, botão de pedidos/contato e áudio da propaganda.',
      'feed-simples': '<b>📣 Publicidade no feed — rodapé + página simples</b>' +
        'Descrição que vai no recibo: publicidade no feed do Portal, sinalizada como publicidade, ' +
        'com nome do anunciante no rodapé do feed e página simples do anunciante, informações do negócio e botão de contato. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.',
      'feed-premium': '<b>⭐ Publicidade no feed — banner, rodapé + página premium</b>' +
        'Descrição que vai no recibo: publicidade no feed do Portal, sinalizada como publicidade, ' +
        'com banner no feed, nome do anunciante no rodapé e página premium exclusiva, botão de pedidos/contato e áudio da propaganda. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.',
      'bm-rodape': '<b>🌎 Patrocínio Brasil e Mundo — rodapé da seção</b>' +
        'Descrição que vai no recibo: patrocínio da seção Brasil e Mundo, sinalizado como patrocínio, ' +
        'só com o nome do patrocinador no rodapé da seção durante a vigência — sem página, sem banner e sem áudio; ' +
        'ao clicar, o leitor vai direto para o link escolhido pelo patrocinador. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.',
      'horoscopo-rodape': '<b>🔮 Patrocínio Horóscopo — só rodapé, sem página</b>' +
        'Descrição que vai no recibo: patrocínio da seção Horóscopo, sinalizado como patrocínio, ' +
        'só com o nome do patrocinador no rodapé da seção que o leitor consulta todo dia — sem página; ' +
        'ao clicar, o leitor vai direto para o link escolhido pelo patrocinador. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.',
      'horoscopo-simples': '<b>🔮 Patrocínio Horóscopo — rodapé + página simples</b>' +
        'Descrição que vai no recibo: patrocínio da seção Horóscopo, sinalizado como patrocínio, ' +
        'com nome do patrocinador no rodapé da seção que o leitor consulta todo dia e página simples do patrocinador, ' +
        'informações do negócio e botão de contato. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.',
      'topo-fixo': '<b>🏆 Banner fixo exclusivo do topo + página premium ⭐ Fundador</b>' +
        'Descrição que vai no recibo: banner fixo exclusivo no topo do feed, logo abaixo da matéria fixada, ' +
        'sinalizado como publicidade, um único patrocinador sem alternar, com página premium exclusiva, ' +
        'botão de pedidos/contato e áudio da propaganda. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal. Condição de Patrocinador Fundador: preço travado por 6 meses contados da confirmação do pagamento, com prioridade de renovação.',
      'topo-rotativo': '<b>🏆 Banner rotativo do topo + página premium ⭐ Fundador</b>' +
        'Descrição que vai no recibo: banner rotativo no topo do feed, logo abaixo da matéria fixada, ' +
        'sinalizado como publicidade, compartilhado com no máximo três patrocinadores alternando, ' +
        'com página premium exclusiva, botão de pedidos/contato e áudio da propaganda. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal. Condição de Patrocinador Fundador: preço travado por 6 meses contados da confirmação do pagamento, com prioridade de renovação.',
      'resumo-pacote': '<b>🎬 Pacote Resumo do Dia — exclusivo ⭐ Fundador</b>' +
        'Descrição que vai no recibo: pacote exclusivo do Resumo do Dia, sinalizado como publicidade, ' +
        'com banner de rodapé em todos os vídeos e divulgações do resumo em todos os canais, página premium exclusiva ' +
        'com botão de pedidos/contato e áudio da propaganda, e banner no rotativo do topo incluído. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal. Condição de Patrocinador Fundador: preço travado por 6 meses contados da confirmação do pagamento, com prioridade de renovação.',
      'bomdia-pacote': '<b>☀️ Pacote Bom Dia AMESC — exclusivo ⭐ Fundador</b>' +
        'Descrição que vai no recibo: pacote exclusivo do Bom Dia AMESC, sinalizado como publicidade, ' +
        'com banner de rodapé em todos os vídeos e divulgações do programa em todos os canais, página premium exclusiva ' +
        'com botão de pedidos/contato e áudio da propaganda, e banner no rotativo do topo incluído. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal. Condição de Patrocinador Fundador: preço travado por 6 meses contados da confirmação do pagamento, com prioridade de renovação.',
      'esporte-simples': '<b>⚽ Patrocínio Esporte — rodapé + página simples</b>' +
        'Descrição que vai no recibo: patrocínio da seção Esporte, sinalizado como patrocínio, ' +
        'com nome do patrocinador no rodapé da seção, junto aos jogos do dia, e página simples do patrocinador, ' +
        'informações do negócio e botão de contato. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.',
      'esporte-premium': '<b>⚽ Patrocínio Esporte — banner, rodapé + página premium</b>' +
        'Descrição que vai no recibo: patrocínio da seção Esporte, sinalizado como patrocínio, ' +
        'com banner na seção, junto aos jogos do dia, nome do patrocinador no rodapé e página premium exclusiva, ' +
        'botão de pedidos/contato e áudio da propaganda. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.',
      'videos-premium': '<b>📺 Patrocínio Vídeos/TV AMESC — exclusivo</b>' +
        'Descrição que vai no recibo: patrocínio exclusivo da seção Vídeos/TV AMESC, sinalizado como publicidade, ' +
        'com banner de rodapé nos vídeos da TV AMESC e página premium exclusiva, botão de pedidos/contato e áudio da propaganda. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.',
      'tempo-simples': '<b>🌦️ Patrocínio Tempo — rodapé + página simples</b>' +
        'Descrição que vai no recibo: patrocínio da página do Tempo, sinalizado como patrocínio, ' +
        'com nome do patrocinador no rodapé da página que o leitor consulta todo dia para se programar ' +
        'e página simples do patrocinador, informações do negócio e botão de contato. ' +
        'A veiculação começa após a confirmação do pagamento pelo Portal.'
    };
    function planoEscolhido() {
      if (frente() === 'resumo') return 'resumo-pacote';
      if (frente() === 'bom-dia') return 'bomdia-pacote';
      if (frente() === 'videos') return 'videos-premium';
      if (frente() === 'esporte') return opcaoEsporte() === '400' ? 'esporte-premium' : 'esporte-simples';
      if (frente() === 'topo') return opcaoTopo() === '600' ? 'topo-rotativo' : 'topo-fixo';
      if (frente() === 'tempo') return 'tempo-simples';
      if (frente() === 'horoscopo') return opcaoHoroscopo() === '100' ? 'horoscopo-simples' : 'horoscopo-rodape';
      if (frente() === 'brasil-mundo') return 'bm-rodape';
      if (frente() === 'feed') return opcaoFeed() === '400' ? 'feed-premium' : 'feed-simples';
      var o = opcao();
      if (o === '100') return 'simples';
      if (o === '200') return 'premium';
      var r = document.querySelector('input[name=plano]:checked');
      return r ? r.value : 'premium';
    }
    function atualiza() {
      var f = frente();
      if (blocoColuna) blocoColuna.hidden = f !== 'coluna';
      if (blocoFeed) blocoFeed.hidden = f !== 'feed';
      if (blocoBm) blocoBm.hidden = f !== 'brasil-mundo';
      if (blocoHor) blocoHor.hidden = f !== 'horoscopo';
      if (blocoTempo) blocoTempo.hidden = f !== 'tempo';
      if (blocoTopo) blocoTopo.hidden = f !== 'topo';
      if (blocoResumo) blocoResumo.hidden = f !== 'resumo';
      if (blocoBomDia) blocoBomDia.hidden = f !== 'bom-dia';
      if (blocoEsporte) blocoEsporte.hidden = f !== 'esporte';
      if (blocoVideos) blocoVideos.hidden = f !== 'videos';
      if (campoLinkHor) campoLinkHor.hidden = opcaoHoroscopo() !== '70';
      if (descPlano) descPlano.innerHTML = textosPlano[planoEscolhido()];
      if (f !== 'coluna') {
        var totalFeed = (f === 'resumo' || f === 'bom-dia') ? 100000 : (f === 'videos' ? 30000 : (f === 'esporte' ? (opcaoEsporte() === '400' ? 40000 : 20000) : (f === 'topo' ? (opcaoTopo() === '600' ? 60000 : 80000) : (f === 'brasil-mundo' ? 7000 : (f === 'tempo' ? 10000 : (f === 'horoscopo' ? (opcaoHoroscopo() === '100' ? 10000 : 7000) : (opcaoFeed() === '400' ? 40000 : 20000)))))));
        var portalFeed = Math.round(totalFeed * 0.70);
        var comissao = totalFeed - portalFeed;
        prev.innerHTML =
          '<div class="linha total"><span>' + (f === 'resumo' ? 'Valor total do pacote Resumo do Dia' : (f === 'bom-dia' ? 'Valor total do pacote Bom Dia AMESC' : (f === 'videos' ? 'Valor total do patrocínio Vídeos/TV AMESC' : (f === 'esporte' ? 'Valor total do patrocínio Esporte' : (f === 'topo' ? 'Valor total do banner do topo' : (f === 'brasil-mundo' ? 'Valor total do patrocínio Brasil e Mundo' : (f === 'horoscopo' ? 'Valor total do patrocínio Horóscopo' : (f === 'tempo' ? 'Valor total do patrocínio Tempo' : 'Valor total da publicidade no feed')))))))) + '</span><span>' + brl(totalFeed) + '</span></div>' +
          '<div class="linha"><span>Portal LivreSom (70%, em dinheiro)</span><span>' + brl(portalFeed) + '</span></div>' +
          '<div class="linha sobra"><span>Tua comissão de venda (30%)</span><span>' + brl(comissao) + '</span></div>';
        if (textoDivisao) textoDivisao.innerHTML = f === 'resumo'
          ? '<strong>Pacote Resumo do Dia: 70% do Portal e 30% de comissão tua</strong> — R$ 1.000,00 = Portal R$ 700,00 + tua comissão de R$ 300,00, só em dinheiro. Exclusivo, com banner no rotativo do topo incluído. ⭐ Patrocinador Fundador: preço travado por 6 meses da confirmação do pagamento. As vagas ficam reservadas por 72 horas aguardando o Maikon confirmar o pagamento.'
          : f === 'bom-dia'
          ? '<strong>Pacote Bom Dia AMESC: 70% do Portal e 30% de comissão tua</strong> — R$ 1.000,00 = Portal R$ 700,00 + tua comissão de R$ 300,00, só em dinheiro. Exclusivo, com banner no rotativo do topo incluído. As vagas ficam reservadas por 72 horas aguardando o Maikon confirmar o pagamento.'
          : f === 'videos'
          ? '<strong>Vídeos/TV AMESC: 70% do Portal e 30% de comissão tua</strong> — R$ 300,00 = Portal R$ 210,00 + tua comissão de R$ 90,00, só em dinheiro. Exclusivo, um patrocinador por vez. A vaga fica reservada por 72 horas aguardando o Maikon confirmar o pagamento.'
          : f === 'esporte'
          ? (opcaoEsporte() === '400'
            ? '<strong>Esporte premium: 70% do Portal e 30% de comissão tua</strong> — R$ 400,00 = Portal R$ 280,00 + tua comissão de R$ 120,00, só em dinheiro. O patrocínio só entra no ar depois que o Maikon confirmar o pagamento.'
            : '<strong>Esporte: 70% do Portal e 30% de comissão tua</strong> — R$ 200,00 = Portal R$ 140,00 + tua comissão de R$ 60,00, só em dinheiro. O patrocínio só entra no ar depois que o Maikon confirmar o pagamento.')
          : f === 'topo'
          ? (opcaoTopo() === '600'
            ? '<strong>Banner rotativo do topo: 70% do Portal e 30% de comissão tua</strong> — R$ 600,00 = Portal R$ 420,00 + tua comissão de R$ 180,00, só em dinheiro. Até 3 patrocinadores alternando, logo abaixo da Alpha. ⭐ Patrocinador Fundador: preço travado por 6 meses da confirmação do pagamento. A vaga fica reservada por 72 horas aguardando o Maikon confirmar o pagamento.'
            : '<strong>Banner fixo exclusivo do topo: 70% do Portal e 30% de comissão tua</strong> — R$ 800,00 = Portal R$ 560,00 + tua comissão de R$ 240,00, só em dinheiro. Um patrocinador por vez, logo abaixo da Alpha. ⭐ Patrocinador Fundador: preço travado por 6 meses da confirmação do pagamento. A vaga fica reservada por 72 horas aguardando o Maikon confirmar o pagamento.')
          : f === 'tempo'
          ? '<strong>Tempo com página simples: 70% do Portal e 30% de comissão tua</strong> — R$ 100,00 = Portal R$ 70,00 + tua comissão de R$ 30,00, só em dinheiro. O patrocínio só entra no ar depois que o Maikon confirmar o pagamento.'
          : f === 'horoscopo'
          ? (opcaoHoroscopo() === '100'
            ? '<strong>Horóscopo com página simples: 70% do Portal e 30% de comissão tua</strong> — R$ 100,00 = Portal R$ 70,00 + tua comissão de R$ 30,00, só em dinheiro. O patrocínio só entra no ar depois que o Maikon confirmar o pagamento.'
            : '<strong>Horóscopo sem página: 70% do Portal e 30% de comissão tua</strong> — R$ 70,00 = Portal R$ 49,00 + tua comissão de R$ 21,00, só em dinheiro. Só rodapé da seção, clique pro link do cliente. O patrocínio só entra no ar depois que o Maikon confirmar o pagamento.')
          : f === 'brasil-mundo'
          ? '<strong>Brasil e Mundo: 70% do Portal e 30% de comissão tua</strong> — R$ 70,00 = Portal R$ 49,00 + tua comissão de R$ 21,00, só em dinheiro. Só rodapé da seção, sem página. O patrocínio só entra no ar depois que o Maikon confirmar o pagamento.'
          : '<strong>Publicidade no feed: 70% do Portal e 30% de comissão tua</strong>, preço fechado e só em dinheiro, sem desconto por tua conta. ' +
            'Exemplo: plano de R$ 400,00 = Portal R$ 280,00 + tua comissão de R$ 120,00. O anúncio só entra no ar depois que o Maikon confirmar o pagamento.';
        return;
      }
      var o = opcao();
      if (pers) pers.hidden = o !== 'personalizado';
      if (valorInput) valorInput.required = o === 'personalizado';
      var pd = clampPct(pctDin), pp = 100 - pd;
      if (pctPerm) pctPerm.value = pp;
      var c = o === '100' ? 10000 : (o === '200' ? 20000 : parse(valorInput ? valorInput.value : ''));
      var p = Math.round(c * 0.30), col = c - p;
      var perm = Math.round(col * pp / 100), colDin = col - perm;
      if (c > 0) {
        prev.innerHTML =
          '<div class="linha total"><span>Valor total do patrocínio</span><span>' + brl(c) + '</span></div>' +
          '<div class="linha"><span>− 30% do Portal (sempre em dinheiro)</span><span>' + brl(p) + '</span></div>' +
          '<div class="linha sobra"><span>Sobra pro colunista (70%)</span><span>' + brl(col) + '</span></div>' +
          '<div class="linha"><span>&nbsp;&nbsp;em dinheiro (' + pd + '%)</span><span>' + brl(colDin) + '</span></div>' +
          '<div class="linha"><span>&nbsp;&nbsp;em permuta (' + pp + '%, automático)</span><span>' + brl(perm) + '</span></div>';
      } else {
        prev.textContent = 'Informe o valor personalizado para ver o total já descontando os 30% do Portal.';
      }
      if (textoDivisao) textoDivisao.innerHTML =
        '<strong>Os 30% do Portal são sempre em dinheiro</strong> — a permuta sai só da parte do colunista (70%), e dinheiro + permuta somam sempre 100% dessa parte. ' +
        'Exemplo: recibo de R$ 200,00 com 50% de permuta = Portal R$ 60,00 em dinheiro + colunista R$ 70,00 em dinheiro e R$ 70,00 em permuta.';
    }
    ['frente', 'valor_opcao', 'valor_feed', 'valor_horoscopo', 'valor_topo', 'valor_esporte', 'plano'].forEach(function (nome) {
      document.querySelectorAll('input[name=' + nome + ']').forEach(function (r) {
        r.addEventListener('change', atualiza);
        r.addEventListener('click', atualiza);
      });
    });
    [valorInput, pctDin].forEach(function (el) {
      if (!el) return;
      ['input', 'change', 'keyup'].forEach(function (ev) { el.addEventListener(ev, atualiza); });
    });
    if (inicio && venc) inicio.addEventListener('change', function () {
      if (!inicio.value) return;
      var d = new Date(inicio.value + 'T12:00:00');
      d.setDate(d.getDate() + 30);
      venc.value = d.toISOString().slice(0, 10);
    });
    function marca(el, msg) {
      el.classList.add('invalido');
      el.setAttribute('aria-invalid', 'true');
      var e = document.getElementById('erro-' + el.id);
      if (e) { e.textContent = msg; e.classList.add('mostrar'); }
      return false;
    }
    function limpa(el) {
      el.classList.remove('invalido');
      el.removeAttribute('aria-invalid');
      var e = document.getElementById('erro-' + el.id);
      if (e) { e.textContent = ''; e.classList.remove('mostrar'); }
      return true;
    }
    function pctValido(el) {
      return el.value.trim() !== '' && /^\d{1,3}$/.test(el.value.trim()) && +el.value >= 0 && +el.value <= 100;
    }
    function validaCampo(el) {
      if (!el) return true;
      if (el.id === 'cliente') {
        if (frente() !== 'coluna') return limpa(el);
        return el.value ? limpa(el) : marca(el, 'Escolha o patrocínio ativo publicado na coluna.');
      }
      if (el.id === 'cliente-nome') {
        if (frente() !== 'feed') return limpa(el);
        return el.value.trim().length >= 2 ? limpa(el) : marca(el, 'Informe o nome do negócio anunciante.');
      }
      if (el.id === 'cliente-contato') {
        if (frente() !== 'feed') return limpa(el);
        return el.value.trim().length >= 8 ? limpa(el) : marca(el, 'Informe o contato do anunciante (WhatsApp ou e-mail).');
      }
      if (el.id === 'cliente-nome-bm') {
        if (frente() !== 'brasil-mundo') return limpa(el);
        return el.value.trim().length >= 2 ? limpa(el) : marca(el, 'Informe o nome do negócio patrocinador.');
      }
      if (el.id === 'cliente-contato-bm') {
        if (frente() !== 'brasil-mundo') return limpa(el);
        return el.value.trim().length >= 8 ? limpa(el) : marca(el, 'Informe o contato do patrocinador (WhatsApp ou e-mail).');
      }
      if (el.id === 'cliente-link-bm') {
        if (frente() !== 'brasil-mundo') return limpa(el);
        var v = el.value.trim();
        var ok = /^https?:\/\/[^\s/$.?#].[^\s]*$/i.test(v) && v.split('/')[2] && v.split('/')[2].indexOf('.') > 0;
        return ok ? limpa(el) : marca(el, 'Link inválido. Use o endereço completo escolhido pelo cliente, começando com https://');
      }
      if (el.id === 'cliente-nome-hor') {
        if (frente() !== 'horoscopo') return limpa(el);
        return el.value.trim().length >= 2 ? limpa(el) : marca(el, 'Informe o nome do negócio patrocinador.');
      }
      if (el.id === 'cliente-contato-hor') {
        if (frente() !== 'horoscopo') return limpa(el);
        return el.value.trim().length >= 8 ? limpa(el) : marca(el, 'Informe o contato do patrocinador (WhatsApp ou e-mail).');
      }
      if (el.id === 'cliente-link-hor') {
        if (frente() !== 'horoscopo' || opcaoHoroscopo() !== '70') return limpa(el);
        var vh = el.value.trim();
        var okh = /^https?:\/\/[^\s/$.?#].[^\s]*$/i.test(vh) && vh.split('/')[2] && vh.split('/')[2].indexOf('.') > 0;
        return okh ? limpa(el) : marca(el, 'Link inválido. Use o endereço completo escolhido pelo cliente, começando com https://');
      }
      if (el.id === 'cliente-nome-tempo') {
        if (frente() !== 'tempo') return limpa(el);
        return el.value.trim().length >= 2 ? limpa(el) : marca(el, 'Informe o nome do negócio patrocinador.');
      }
      if (el.id === 'cliente-contato-tempo') {
        if (frente() !== 'tempo') return limpa(el);
        return el.value.trim().length >= 8 ? limpa(el) : marca(el, 'Informe o contato do patrocinador (WhatsApp ou e-mail).');
      }
      if (el.id === 'cliente-nome-topo') {
        if (frente() !== 'topo') return limpa(el);
        return el.value.trim().length >= 2 ? limpa(el) : marca(el, 'Informe o nome do negócio anunciante.');
      }
      if (el.id === 'cliente-contato-topo') {
        if (frente() !== 'topo') return limpa(el);
        return el.value.trim().length >= 8 ? limpa(el) : marca(el, 'Informe o contato do anunciante (WhatsApp ou e-mail).');
      }
      var mapaNome = { 'cliente-nome-resumo': 'resumo', 'cliente-nome-bomdia': 'bom-dia', 'cliente-nome-esporte': 'esporte', 'cliente-nome-videos': 'videos' };
      if (mapaNome[el.id]) {
        if (frente() !== mapaNome[el.id]) return limpa(el);
        return el.value.trim().length >= 2 ? limpa(el) : marca(el, 'Informe o nome do negócio patrocinador.');
      }
      var mapaContato = { 'cliente-contato-resumo': 'resumo', 'cliente-contato-bomdia': 'bom-dia', 'cliente-contato-esporte': 'esporte', 'cliente-contato-videos': 'videos' };
      if (mapaContato[el.id]) {
        if (frente() !== mapaContato[el.id]) return limpa(el);
        return el.value.trim().length >= 8 ? limpa(el) : marca(el, 'Informe o contato do patrocinador (WhatsApp ou e-mail).');
      }
      if (el.id === 'valor') {
        if (frente() !== 'coluna' || opcao() !== 'personalizado') return limpa(el);
        return parse(el.value) > 0 ? limpa(el) : marca(el, 'Informe um valor maior que zero, ex.: 350,00.');
      }
      if (el.id === 'pct-dinheiro') {
        if (frente() !== 'coluna') return limpa(el);
        return pctValido(el) ? limpa(el) : marca(el, 'Percentual em dinheiro de 0% a 100%. A permuta completa sozinha.');
      }
      if (el.id === 'inicio') return el.value ? limpa(el) : marca(el, 'Informe o início da vigência.');
      if (el.id === 'vencimento') {
        if (!el.value) return marca(el, 'Informe o vencimento.');
        if (inicio && inicio.value && el.value < inicio.value) return marca(el, 'O vencimento não pode ser antes do início da vigência.');
        if (inicio && inicio.value && (new Date(el.value) - new Date(inicio.value)) / 86400000 > 366) return marca(el, 'Vigência longa demais. Confira as datas.');
        return limpa(el);
      }
      return true;
    }
    var campos = [clienteSel, nomeInput, contatoInput, nomeBmInput, contatoBmInput, linkBmInput, nomeHorInput, contatoHorInput, linkHorInput, nomeTempoInput, contatoTempoInput, nomeTopoInput, contatoTopoInput, nomeResumoInput, contatoResumoInput, nomeBomDiaInput, contatoBomDiaInput, nomeEsporteInput, contatoEsporteInput, nomeVideosInput, contatoVideosInput, valorInput, pctDin, inicio, venc].filter(Boolean);
    campos.forEach(function (el) {
      el.addEventListener('input', function () { if (el.classList.contains('invalido')) validaCampo(el); });
      el.addEventListener('change', function () { if (el.classList.contains('invalido')) validaCampo(el); });
    });
    document.querySelectorAll('input[name=valor_opcao],input[name=frente]').forEach(function (r) {
      r.addEventListener('change', function () { campos.forEach(validaCampo); });
    });
    var acao = document.getElementById('acao-form');
    function validaTudo() {
      if (frente() === 'coluna' && !clienteSel) {
        alert('Esta coluna ainda não tem cliente ativo publicado. Para vender agora, use a frente Publicidade no feed.');
        return false;
      }
      var primeiro = null;
      campos.forEach(function (el) { if (!validaCampo(el) && !primeiro) primeiro = el; });
      if (primeiro) {
        primeiro.focus();
        primeiro.scrollIntoView({ behavior: 'smooth', block: 'center' });
        return false;
      }
      return true;
    }
    var enviado = false;
    function enviar(acaoNome, btn, rotulo) {
      if (enviado) return;
      if (!validaTudo()) return;
      enviado = true;
      if (acao) acao.value = acaoNome;
      [document.getElementById('btn-visualizar'), document.getElementById('btn-gerar')].forEach(function (b) {
        if (b) b.disabled = true;
      });
      if (btn) btn.textContent = rotulo;
      form.submit();
    }
    /* Qualquer submit que não venha dos botões (Enter no teclado, reenvio)
       é barrado: nunca gera recibo sem clique explícito. */
    form.addEventListener('submit', function (ev) { ev.preventDefault(); });
    form.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter' && ev.target && ev.target.tagName !== 'TEXTAREA') ev.preventDefault();
    });
    var btnVis = document.getElementById('btn-visualizar');
    if (btnVis) btnVis.addEventListener('click', function () {
      enviar('preview', btnVis, 'Abrindo prévia…');
    });
    var btnGerar = document.getElementById('btn-gerar');
    if (btnGerar) btnGerar.addEventListener('click', function () {
      enviar('create', btnGerar, 'Gerando…');
    });
    atualiza();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
