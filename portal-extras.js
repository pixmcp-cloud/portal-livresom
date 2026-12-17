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
        /* updateViaCache:'none' + update(): o sw.js tem cache HTTP de
           7 dias na hospedagem; sem isto o celular fica preso num
           service worker velho e não vê banner/página nova (cobrança
           do Maikon em 17/12/2026 16:55). */
        navigator.serviceWorker.register('/sw.js', { scope: '/', updateViaCache: 'none' })
          .then(function (reg) { if (reg && reg.update) reg.update().catch(function () {}); })
          .catch(function () { /* PWA é melhoria progressiva: falha não quebra nada */ });
      });
    }
  } catch (e) { /* idem */ }


  /* ---------- 2) Publicidade em carrossel (ordem do Maikon 14/12/2026
     23:43): vários anúncios alternando no mesmo espaço, SEM LIMITE de
     quantidade. A lista vive em /publicidade.json — para anunciar,
     basta acrescentar um item lá (ativo, espaços, título/imagem, link).
     Rotação automática a cada 3 segundos (ordem 14/12/2026 23:48),
     indicadores e setas, deslize no toque,
     pausa ao passar o mouse/tocar/focar, respeito a reduced-motion. */
  var PL_ADS_PADRAO = [
    { id:'sua-marca-aqui', ativo:true, espacos:['rodape','feed','materia'],
      rotulo:'Publicidade', titulo:'Sua marca aqui para toda a região',
      sub:'Anuncie no Portal LivreSom e apareça nas notícias do Sul de SC',
      cta:'Anuncie', href:'/anuncie.html', tema:'vermelho', duracao:3 },
    { id:'anuncie-portal', ativo:true, espacos:['feed','materia','rodape'],
      rotulo:'Publicidade', titulo:'Anuncie no Portal LivreSom',
      sub:'Sua marca nas notícias do Sul de Santa Catarina — saiba como anunciar',
      cta:'Saiba como', href:'/anuncie.html', tema:'claro', duracao:3 }
  ];
  var plAdsPromise = null;
  function plAds() {
    if (!plAdsPromise) {
      plAdsPromise = (window.fetch
        ? fetch('/publicidade.json?v=20261217-timer-patrocinio', { cache:'no-cache' })
            .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
            .then(function (d) {
              var lista = d && Array.isArray(d.anuncios) ? d.anuncios : [];
              var agora = Date.now();
              lista = lista.filter(function (a) {
                /* timer de validade (Maikon 17/12/2026): anúncio com
                   validade_de/validade_ate fora da janela se esconde
                   sozinho em todos os espaços; renovação é manual,
                   só com confirmação de pagamento do Maikon */
                var de = a && a.validade_de ? Date.parse(a.validade_de) : NaN;
                var ate = a && a.validade_ate ? Date.parse(a.validade_ate) : NaN;
                return a && a.ativo !== false && a.href && (a.titulo || a.imagem) &&
                       (isNaN(de) || agora >= de) && (isNaN(ate) || agora <= ate) &&
                       !(/^(fulano|ciclano|beltrano)-exemplo$/.test(a.id||"")) &&
                       Array.isArray(a.espacos) && a.espacos.length;
              });
              return lista.length ? lista : PL_ADS_PADRAO;
            })
        : Promise.reject(new Error('sem fetch'))
      ).catch(function () { return PL_ADS_PADRAO; });
    }
    return plAdsPromise;
  }
  var plAdEstiloPronto = false;
  function plAdEstilo() {
    if (plAdEstiloPronto) return; plAdEstiloPronto = true;
    var st = document.createElement('style');
    st.textContent =
      '.pl-ad-carrossel{position:relative;overflow:hidden;border-radius:12px;perspective:700px}' +
      /* Virada de placa de CIMA pra BAIXO (Maikon 15/12/2026 00:36):
         placa antiga de relógio/placar — a nova cai por cima, girando
         no eixo horizontal com a dobradiça no topo. Sem deslize lateral. */
      '@keyframes plPlacaCai{0%{transform:rotateX(94deg);opacity:.35}' +
      '38%{transform:rotateX(-16deg);opacity:1}58%{transform:rotateX(7deg)}' +
      '76%{transform:rotateX(-3deg)}100%{transform:rotateX(0)}}' +
      '.pl-ad-slide.pl-ad-entrando .pl-ad-box{animation:plPlacaCai 1.1s linear;' +
      'transform-origin:50% 0;backface-visibility:hidden;box-shadow:0 14px 22px rgba(0,0,0,.28)}' +
      '.pl-ad-trilho{position:relative;transition:height .45s ease}' +
      '.pl-ad-slide{position:absolute;left:0;right:0;top:0;box-sizing:border-box;visibility:hidden}' +
      '.pl-ad-slide.pl-ad-ativo{position:relative;visibility:visible;z-index:2}' +
      '.pl-ad-slide.pl-ad-saindo{visibility:visible;z-index:1}' +
      '.pl-ad-slide .pl-ad-box{height:100%;box-sizing:border-box}' +
      '.pl-ad-slide img.pl-ad-img{display:block;width:100%;height:auto}' +
      '.pl-ad-tema-vermelho{background:linear-gradient(100deg,#5c0512,#8f0d1d 60%,#b30d27)!important;color:#fff!important;border:0!important}' +
      '.pl-ad-tema-vermelho .pl-ad-titulo,.pl-ad-tema-vermelho .pl-ad-sub,.pl-ad-tema-vermelho .pl-ad-rotulo{color:#fff}' +
      '.pl-ad-tema-azul{background:linear-gradient(100deg,#041236,#0a1f44 60%,#123a7a)!important;color:#fff!important;border:0!important}' +
      '.pl-ad-tema-azul .pl-ad-titulo,.pl-ad-tema-azul .pl-ad-sub,.pl-ad-tema-azul .pl-ad-rotulo{color:#fff}' +
      '.pl-ad-tema-verde{background:linear-gradient(100deg,#022c22,#065f46 60%,#047857)!important;color:#fff!important;border:0!important}' +
      '.pl-ad-tema-verde .pl-ad-titulo,.pl-ad-tema-verde .pl-ad-sub,.pl-ad-tema-verde .pl-ad-rotulo{color:#fff}' +
      '.pl-ad-cta{display:inline-block;margin-top:4px;background:#ffb000;color:#1a1000;font-weight:900;' +
      'font-size:13px;padding:7px 16px;border-radius:999px}' +
      '.pl-ad-tema-claro{background:linear-gradient(100deg,#1a0505,#3d0a10 60%,#5c0512)!important;color:#fff!important;border:0!important}' +
      '.pl-ad-tema-claro .pl-ad-titulo,.pl-ad-tema-claro .pl-ad-sub,.pl-ad-tema-claro .pl-ad-rotulo{color:#fff}' +
      '.pl-ad-sub{font-weight:700;opacity:1}' +
      '.pl-ad-rotulo{color:#ffb000!important;font-weight:900;letter-spacing:.08em}' +
      '.pl-ad-tema-claro .pl-ad-cta{background:#ffb000;color:#1a1000}' +
      '.pl-ad-nav{position:absolute;top:50%;transform:translateY(-50%);width:30px;height:30px;' +
      'border:0;border-radius:50%;background:rgba(0,0,0,.38);color:#fff;font-size:17px;line-height:1;' +
      'cursor:pointer;opacity:0;transition:opacity .25s;z-index:3;padding:0}' +
      '.pl-ad-carrossel:hover .pl-ad-nav,.pl-ad-carrossel:focus-within .pl-ad-nav{opacity:1}' +
      '@media(hover:none){.pl-ad-nav{opacity:.55}}' +
      '.pl-ad-ant{left:6px}.pl-ad-prox{right:6px}' +
      '.pl-ad-pontos{position:absolute;left:0;right:0;bottom:5px;display:flex;gap:6px;' +
      'justify-content:center;z-index:3}' +
      '.pl-ad-ponto{width:8px;height:8px;border-radius:50%;border:0;padding:0;cursor:pointer;' +
      'background:rgba(127,127,127,.55);transition:all .3s}' +
      '.pl-ad-ponto[aria-current="true"]{background:#c8102e;width:20px;border-radius:99px}' +
      '.pl-banner-rodape .pl-ad-carrossel{flex:1;min-width:0;border-radius:0;overflow:hidden;padding-bottom:12px}' +
      /* Rodapé (Maikon 15/12/2026 01:03): push lateral, sem sobrepor —
         o anúncio novo entra pela direita empurrando o atual pra fora.
         Banner geral mantém a virada de placa de cima pra baixo. */
      '.pl-ad-carrossel.pl-ad-push{perspective:none}' +
      '.pl-ad-push .pl-ad-trilho{display:flex;align-items:flex-start;' +
      'transition:transform .65s cubic-bezier(.22,.61,.36,1),height .65s ease;will-change:transform}' +
      '.pl-ad-push .pl-ad-slide{position:relative;left:auto;right:auto;top:auto;' +
      'flex:0 0 100%;width:100%;visibility:visible}' +
      '.pl-ad-push .pl-ad-slide .pl-ad-box{width:100%;height:auto}' +
      /* Rodapé (Maikon 15/12/2026 00:34): fundo BRANCO, fontes PRETAS,
         destaques em VERMELHO — igual nos três temas. */
      '.pl-banner-rodape .pl-ad-slide .pl-ad-box{background:transparent!important;border:0;min-height:0;' +
      'padding:0;align-items:flex-start;text-align:left;color:#050505!important}' +
      '/* nome da empresa em VERDE ESCURO (Maikon 15/12/2026 00:42) */' +
      '.pl-banner-rodape .pl-ad-titulo{font-size:19px;font-weight:900;color:#0b5d34!important}' +
      '.pl-banner-rodape .pl-ad-sub{font-size:14px;font-weight:700;color:#222!important}' +
      '.pl-banner-rodape .pl-ad-rotulo{display:block;color:#c8102e!important;font-size:11px;text-transform:uppercase;margin-bottom:1px}' +
      '.pl-banner-rodape .pl-ad-titulo{display:block}' +
      '.pl-banner-rodape .pl-ad-pontos{bottom:0;justify-content:flex-start}' +
      '.pl-banner-rodape .pl-ad-ponto{background:rgba(5,5,5,.28)}' +
      '.pl-banner-rodape .pl-ad-ponto[aria-current="true"]{background:#c8102e}' +
      '.pl-banner-rodape .pl-ad-nav{display:none}' +
      '@media(max-width:480px){.pl-banner-rodape .pl-ad-titulo{font-size:15px;line-height:1.25}' +
      /* descrição preta abaixo do nome verde, também no celular (Maikon 15/12/2026 01:05) */
      '.pl-banner-rodape .pl-ad-sub{display:block;font-size:12px;line-height:1.3;color:#222!important}}' +
      '@media(prefers-reduced-motion:reduce){.pl-ad-trilho,.pl-ad-push .pl-ad-trilho{transition:none}.pl-ad-slide.pl-ad-entrando .pl-ad-box{animation:none}}';
    document.head.appendChild(st);
  }
  function plAdSlide(ad, espaco) {
    var a = document.createElement('a');
    a.className = 'pl-ad-box pl-ad-tema-' + (ad.tema || 'claro');
    a.href = ad.href;
    if (/^https?:\/\//.test(ad.href) && ad.href.indexOf(location.origin) !== 0) {
      a.target = '_blank'; a.rel = 'noopener sponsored';
    } else { a.rel = 'sponsored'; }
    a.setAttribute('aria-label', (ad.rotulo || 'Publicidade') + ': ' + (ad.titulo || ad.alt || 'anúncio'));
    if (ad.imagem && (espaco === 'colunista' || espaco === 'feed')) {
      var img = document.createElement('img');
      img.className = 'pl-ad-img'; img.src = ad.imagem;
      if (ad.srcset) img.srcset = ad.srcset;
      img.sizes = '(max-width:900px) 100vw, 860px';
      img.alt = ad.alt || ad.titulo || ''; img.loading = 'lazy';
      a.style.padding = '0'; a.style.border = '0'; a.style.background = 'transparent';
      a.appendChild(img);
      return a;
    }
    var rotulo = document.createElement('span');
    rotulo.className = 'pl-ad-rotulo'; rotulo.textContent = ad.rotulo || 'Publicidade';
    var titulo = document.createElement('span');
    titulo.className = 'pl-ad-titulo'; titulo.textContent = ad.titulo || '';
    a.appendChild(rotulo); a.appendChild(titulo);
    if (ad.sub) {
      var sub = document.createElement('span');
      sub.className = 'pl-ad-sub'; sub.textContent = ad.sub; a.appendChild(sub);
    }
    if (ad.cta && espaco !== 'rodape') {
      var cta = document.createElement('span');
      cta.className = 'pl-ad-cta'; cta.textContent = ad.cta; a.appendChild(cta);
    }
    return a;
  }
  /* Monta o carrossel num espaço. Sem limite: quantos anúncios houver
     na lista para aquele espaço, todos alternam. Um só = sem controles. */
  /* Páginas do Pimentel (catálogo + colunas): o banner fixo do rodapé
     é o mostruário da coluna dele, alternando Patrola Lanches
     (patrocinadora) e Jingle grátis (Maikon 17/12/2026 17:04:
     "vou deixar os 2 de mostruário"). O bloco "Patrocínio da coluna"
     dentro das colunas segue fixo só com a Patrola. Nas demais
     páginas, o rodapé segue o carrossel global de sempre. */
  function plPaginaPimentel() {
    return location.pathname === '/pimentel.html' ||
           location.pathname === '/pimentel' ||
           location.pathname.indexOf('/pimentel/') === 0;
  }
  function plAdCarrossel(espaco, deslocamento, aoTrocar) {
    plAdEstilo();
    var caixa = document.createElement('div');
    caixa.className = 'pl-ad-carrossel' + (espaco === 'rodape' ? ' pl-ad-push' : '');
    caixa.setAttribute('role', 'region');
    caixa.setAttribute('aria-roledescription', 'carrossel');
    caixa.setAttribute('aria-label', 'Publicidade');
    plAds().then(function (lista) {
      var ads;
      if (espaco === 'rodape' && plPaginaPimentel()) {
        ads = lista.filter(function (a) {
          return a.espacos.indexOf('coluna-pimentel') >= 0;
        });
        /* patrocinadora da coluna abre o mostruário, jingle em seguida */
        ads.sort(function (a, b) {
          return (a.id === 'patrola-lanches' ? 0 : 1) -
                 (b.id === 'patrola-lanches' ? 0 : 1);
        });
        if (!ads.length) {
          ads = lista.filter(function (a) { return a.espacos.indexOf('rodape') >= 0; });
        }
      } else {
        ads = lista.filter(function (a) { return a.espacos.indexOf(espaco) >= 0; });
      }
      if (!ads.length) ads = PL_ADS_PADRAO;
      var trilho = document.createElement('div');
      trilho.className = 'pl-ad-trilho';
      ads.forEach(function (ad, i) {
        var slide = document.createElement('div');
        slide.className = 'pl-ad-slide';
        slide.setAttribute('role', 'group');
        slide.setAttribute('aria-roledescription', 'anúncio');
        slide.setAttribute('aria-label', (i + 1) + ' de ' + ads.length);
        slide.appendChild(plAdSlide(ad, espaco));
        trilho.appendChild(slide);
      });
      if (espaco === 'rodape' && ads.length > 1) {
        /* clones nas pontas: a volta do último pro primeiro (e vice-versa)
           segue empurrando pro mesmo lado, sem rebobinar pela fila */
        var cloneUltimo = trilho.children[ads.length - 1].cloneNode(true);
        var clonePrimeiro = trilho.children[0].cloneNode(true);
        [cloneUltimo, clonePrimeiro].forEach(function (clone) {
          clone.classList.add('pl-ad-clone');
          clone.setAttribute('aria-hidden', 'true');
          var linkClone = clone.querySelector('a');
          if (linkClone) linkClone.tabIndex = -1;
        });
        trilho.insertBefore(cloneUltimo, trilho.children[0]);
        trilho.appendChild(clonePrimeiro);
      }
      caixa.appendChild(trilho);
      if (ads.length < 2) {
        if (trilho.children[0]) trilho.children[0].classList.add('pl-ad-ativo');
        if (aoTrocar && ads[0]) aoTrocar(ads[0]);
        return;
      }
      var atual = ((deslocamento || 0) % ads.length + ads.length) % ads.length;
      var pontos = document.createElement('div');
      pontos.className = 'pl-ad-pontos';
      var botoes = ads.map(function (ad, i) {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'pl-ad-ponto';
        b.setAttribute('aria-label', 'Ver anúncio ' + (i + 1) + ': ' + (ad.titulo || ''));
        b.addEventListener('click', function (ev) {
          ev.preventDefault(); ev.stopPropagation(); ir(i); reiniciar();
        });
        pontos.appendChild(b);
        return b;
      });
      caixa.appendChild(pontos);
      function seta(classe, rotulo, delta) {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'pl-ad-nav ' + classe;
        b.textContent = delta < 0 ? '‹' : '›';
        b.setAttribute('aria-label', rotulo);
        b.addEventListener('click', function (ev) {
          ev.preventDefault(); ev.stopPropagation();
          ir(atual + delta); reiniciar();
        });
        caixa.appendChild(b);
      }
      seta('pl-ad-ant', 'Anúncio anterior', -1);
      seta('pl-ad-prox', 'Próximo anúncio', 1);
      var primeiraVez = true, timerPlaca = null;
      function slideReal(j) {
        return trilho.children[espaco === 'rodape' ? j + 1 : j];
      }
      function ir(i) {
        var anterior = atual;
        atual = ((i % ads.length) + ads.length) % ads.length;
        clearTimeout(timerPlaca);
        Array.prototype.forEach.call(trilho.children, function (slide) {
          slide.classList.remove('pl-ad-ativo', 'pl-ad-saindo', 'pl-ad-entrando');
        });
        var alvo = slideReal(atual);
        if (espaco === 'rodape') {
          /* push lateral: trilho inteiro desliza, anúncios lado a lado,
             um empurrando o outro pra fora — nunca sobrepostos */
          var posicao = atual + 1; /* +1 por causa do clone inicial */
          var volta = !primeiraVez && anterior !== atual &&
            ((anterior === ads.length - 1 && atual === 0) ||
             (anterior === 0 && atual === ads.length - 1));
          if (volta) posicao = atual === 0 ? ads.length + 1 : 0;
          if (primeiraVez) trilho.style.transition = 'none';
          trilho.style.height = alvo.offsetHeight + 'px';
          trilho.style.transform = 'translateX(' + (-posicao * 100) + '%)';
          if (primeiraVez) {
            void trilho.offsetWidth;
            trilho.style.transition = '';
          } else if (volta) {
            timerPlaca = setTimeout(function () {
              trilho.style.transition = 'none';
              trilho.style.transform = 'translateX(' + (-(atual + 1) * 100) + '%)';
              void trilho.offsetWidth;
              trilho.style.transition = '';
            }, 680);
          }
        } else if (!primeiraVez && anterior !== atual) {
          /* a placa antiga fica embaixo e a nova CAI por cima dela */
          slideReal(anterior).classList.add('pl-ad-saindo');
          void alvo.offsetWidth;
          alvo.classList.add('pl-ad-entrando');
          timerPlaca = setTimeout(function () {
            Array.prototype.forEach.call(trilho.children, function (slide) {
              slide.classList.remove('pl-ad-saindo', 'pl-ad-entrando');
            });
          }, 1150);
        }
        primeiraVez = false;
        alvo.classList.add('pl-ad-ativo');
        botoes.forEach(function (b, j) {
          if (j === atual) b.setAttribute('aria-current', 'true');
          else b.removeAttribute('aria-current');
        });
        ads.forEach(function (ad, j) {
          var slide = slideReal(j);
          slide.setAttribute('aria-hidden', j === atual ? 'false' : 'true');
          var link = slide.querySelector('a');
          if (link) link.tabIndex = j === atual ? 0 : -1;
        });
        if (aoTrocar) aoTrocar(ads[atual]);
      }
      var timer = null, pausado = false;
      var semMovimento = window.matchMedia &&
        window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      function agendar() {
        clearTimeout(timer);
        if (pausado || semMovimento || document.hidden) return;
        var seg = espaco === 'rodape' ? 6 : 7; /* rodapé 6s, banner geral 7s (Maikon 15/12/2026 01:13) */
        timer = setTimeout(function () { ir(atual + 1); agendar(); }, seg * 1000);
      }
      function reiniciar() { agendar(); }
      function pausar(v) { pausado = v; agendar(); }
      caixa.addEventListener('mouseenter', function () { pausar(true); });
      caixa.addEventListener('mouseleave', function () { pausar(false); });
      caixa.addEventListener('focusin', function () { pausar(true); });
      caixa.addEventListener('focusout', function () { pausar(false); });
      caixa.addEventListener('touchstart', function () { pausar(true); }, { passive: true });
      caixa.addEventListener('touchend', function () {
        setTimeout(function () { pausar(false); }, 4000);
      }, { passive: true });
      document.addEventListener('visibilitychange', agendar);
      var toqueX = null;
      caixa.addEventListener('touchstart', function (ev) {
        toqueX = ev.touches[0].clientX;
      }, { passive: true });
      caixa.addEventListener('touchend', function (ev) {
        if (toqueX === null) return;
        var dx = ev.changedTouches[0].clientX - toqueX;
        toqueX = null;
        if (Math.abs(dx) > 40) { ir(atual + (dx < 0 ? 1 : -1)); reiniciar(); }
      }, { passive: true });
      if (espaco === 'rodape') {
        window.addEventListener('resize', function () {
          trilho.style.height = slideReal(atual).offsetHeight + 'px';
        });
      }
      ir(atual);
      agendar();
    });
    return caixa;
  }

  /* ---------- Espaços de anúncio (carrossel) ---------- */
  function caixaAnuncio(espaco, deslocamento) {
    return plAdCarrossel(espaco || 'feed', deslocamento || 0);
  }
  function preencherSlot(el) {
    if (!el || el.dataset.plAdPreenchido) return;
    el.dataset.plAdPreenchido = '1';
    el.classList.add('pl-ad');
    el.removeAttribute('hidden');
    el.appendChild(caixaAnuncio('materia', 1));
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
      slot.appendChild(caixaAnuncio('feed', 0));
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


  /* Patrocínio da área Colunistas também alterna em carrossel: a arte
     oficial é o primeiro anúncio do espaço "colunista" na lista. */
  try {
    var secPat = document.querySelector('.pl-patrocinio');
    var imgPat = secPat && secPat.querySelector('img');
    if (secPat && imgPat && !secPat.dataset.plAdCarrossel) {
      secPat.dataset.plAdCarrossel = '1';
      imgPat.replaceWith(plAdCarrossel('colunista', 0));
    }
  } catch (e) { /* patrocínio é melhoria progressiva */ }

  /* ---------- 3) Mais lidas (desligado até existir medição real) ---------- */
  var bloco = document.getElementById('pl-mais-lidas');
  var lista = document.getElementById('pl-mais-lidas-lista');
  if (bloco && lista && window.fetch) {
    fetch('/mais-lidas-api.php', { cache: 'no-cache' })
      .then(function (resp) { if (!resp.ok) throw new Error(resp.status); return resp.json(); })
      .then(function (dados) {
        var itens = dados && Array.isArray(dados.itens) ? dados.itens : [];
        var validos = itens.filter(function (it) {
          return it && typeof it.slug === 'string' && /^[a-z0-9-]+$/.test(it.slug) &&
                 typeof it.titulo === 'string' && it.titulo.trim();
        }).slice(0, 5);
        /* Só exibe com dado real, recente (<= 7 dias) e ranking completo. */
        if (validos.length < 3) return;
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

  /* Bloco "Patrocínio da coluna" com timer: o banner grande é HTML
     estático da coluna; se o anúncio dele (data-patrocinio-anuncio)
     venceu a validade ou saiu do publicidade.json, o bloco volta ao
     convite "Patrocine esta coluna" — nunca espaço quebrado. */
  try {
    var blocoPatr = document.querySelector('.cl-patrocinio[data-patrocinio-anuncio]');
    if (blocoPatr) {
      plAds().then(function (lista) {
        var id = blocoPatr.getAttribute('data-patrocinio-anuncio');
        var vigente = lista.some(function (a) { return a.id === id; });
        if (!vigente) {
          blocoPatr.innerHTML =
            '<p class="cl-patrocinio-rotulo">Patrocínio da coluna</p>' +
            '<p><strong>Patrocine esta coluna.</strong> Sua marca toda semana ' +
            'ao lado do Pimentel, bem aqui no rodapé de cada artigo.</p>' +
            '<p class="cl-patrocinio-acao"><a class="fr-btn" ' +
            'href="https://wa.me/5548999951729?text=Ol%C3%A1%2C%20Portal%20LivreSom%21%20' +
            'Quero%20saber%20sobre%20patrocinar%20a%20coluna%20de%20Jorge%20Luis%20Pimentel." ' +
            'target="_blank" rel="noopener">Patrocine esta coluna</a></p>';
        }
      }).catch(function () { /* mantém o banner estático */ });
    }
  } catch (e) { /* idem */ }

  /* ---------- 4) Banner fixo no rodapé (ordem do Maikon 13/12/2026) ----------
     "Sua marca aqui para toda a região" -> /anuncie.html. Discreto,
     mobile-first, fecha no X só na página atual (Maikon 15/12/2026
     01:08: ao atualizar, a publicidade volta — sem persistir), não
     cobre conteúdo (reserva espaço no fim da página) nem áudio. */
  try {
    if (location.pathname !== '/anuncie.html') {
      var estilo = document.createElement('style');
      estilo.textContent =
        '.pl-banner-rodape{position:fixed;left:8px;right:8px;bottom:calc(8px + env(safe-area-inset-bottom));' +
        'z-index:900;max-width:728px;margin:0 auto;display:flex;align-items:center;gap:10px;' +
        'padding:10px 38px 10px 14px;border-radius:14px;text-decoration:none;color:#050505!important;' +
        'background:#fff!important;border:1px solid rgba(200,16,46,.45);border-top:3px solid #c8102e;' +
        'box-shadow:0 8px 24px rgba(0,0,0,.22);font-family:inherit}' +
        '.pl-banner-rodape .pl-br-txt{flex:1;min-width:0}' +
        '.pl-banner-rodape .pl-br-rotulo{display:block;font-size:9px;font-weight:700;' +
        'letter-spacing:.14em;text-transform:uppercase;opacity:.85}' +
        '.pl-banner-rodape .pl-br-titulo{display:block;font-size:16px;font-weight:900;line-height:1.2}' +
        '.pl-banner-rodape .pl-br-sub{display:block;font-size:12px;opacity:.92;line-height:1.3}' +
        '.pl-banner-rodape .pl-br-btn{flex:none;background:#c8102e;color:#fff;font-weight:900;' +
        'border-radius:999px;font-size:13px;padding:8px 16px}' +
        '.pl-banner-rodape .pl-br-x{position:absolute;top:2px;right:4px;width:28px;height:28px;' +
        'border:0;background:transparent;color:#050505;font-size:16px;line-height:1;cursor:pointer;opacity:.9}' +
        '@media(max-width:480px){.pl-banner-rodape .pl-br-titulo{font-size:14px}' +
        '.pl-banner-rodape .pl-br-sub{display:none}.pl-banner-rodape{padding:9px 34px 9px 12px}}';
      document.head.appendChild(estilo);
      var banner = document.createElement('div');
      banner.className = 'pl-banner-rodape';
      var noPimentel = plPaginaPimentel();
      banner.setAttribute('aria-label', noPimentel
        ? 'Publicidade da coluna do Pimentel'
        : 'Publicidade: sua marca aqui para toda a região — anuncie no Portal LivreSom');
      var btnAnuncie = document.createElement(noPimentel ? 'a' : 'span');
      btnAnuncie.className = 'pl-br-btn';
      if (noPimentel) {
        /* botão acompanha o anúncio da vez no mostruário
           (Patrola <-> Jingle grátis), nunca aponta pro destino errado */
        btnAnuncie.href = '/patrocinador/patrola-lanches.html';
        btnAnuncie.rel = 'sponsored';
        btnAnuncie.style.textDecoration = 'none';
        btnAnuncie.textContent = 'Conhecer';
      } else {
        btnAnuncie.textContent = 'Anuncie';
      }
      banner.appendChild(plAdCarrossel('rodape', 0, noPimentel
        ? function (ad) {
            btnAnuncie.href = ad.href;
            banner.setAttribute('aria-label',
              (ad.rotulo || 'Publicidade') + ': ' + (ad.titulo || ''));
          }
        : null));
      banner.appendChild(btnAnuncie);
      var fechar = document.createElement('button');
      fechar.className = 'pl-br-x';
      fechar.type = 'button';
      fechar.textContent = '✕';
      fechar.setAttribute('aria-label', 'Fechar banner');
      fechar.addEventListener('click', function (ev) {
        ev.preventDefault(); ev.stopPropagation();
        banner.remove();
        document.body.style.paddingBottom = '';
        /* sem gravar nada: atualizar a página traz a publicidade de volta */
      });
      banner.appendChild(fechar);
      document.body.appendChild(banner);
      var desktop=window.matchMedia('(min-width: 768px)');
      function posicionarBanner(){
        if(!banner.isConnected)return;
        if(desktop.matches){
          Object.assign(banner.style,{position:'relative',left:'auto',right:'auto',bottom:'auto',margin:'16px auto',width:'min(728px, calc(100% - 32px))',boxSizing:'border-box'});
          var footer=document.querySelector('footer.footer,footer');
          if(footer&&banner.nextElementSibling!==footer)footer.before(banner);
          document.body.style.paddingBottom='';
        }else{
          Object.assign(banner.style,{position:'',left:'',right:'',bottom:'',margin:'',width:'',boxSizing:''});
          if(banner.parentElement!==document.body||banner!==document.body.lastElementChild)document.body.appendChild(banner);
          document.body.style.paddingBottom=(banner.offsetHeight+20)+'px';
        }
      }
      desktop.addEventListener('change',posicionarBanner);posicionarBanner();
      if(window.ResizeObserver)new ResizeObserver(function(){if(banner.isConnected&&!desktop.matches)document.body.style.paddingBottom=(banner.offsetHeight+20)+'px';}).observe(banner);
    }
  } catch (e) { /* banner é melhoria progressiva */ }

  /* ---------- 5) Texto do player sem mencionar IA (regra do Maikon) ----------
     O leitor-noticias.js (asset protegido) escreve "voz de IA do Portal
     LivreSom" no cabeçalho do player gravado; troca só o texto exibido,
     sem tocar no funcionamento do player. */
  try {
    var trocarTextoPlayer = function () {
      var el = document.querySelector('.pl-recorded-heading p');
      if (el && /voz de IA/i.test(el.textContent)) {
        el.textContent = 'Narração: repórter do Portal LivreSom.';
      }
    };
    trocarTextoPlayer();
    if (window.MutationObserver) {
      var obsPlayer = new MutationObserver(trocarTextoPlayer);
      obsPlayer.observe(document.body, { childList: true, subtree: true });
      setTimeout(function () { obsPlayer.disconnect(); }, 10000);
    }
  } catch (e) { /* texto é melhoria progressiva */ }
})();

/* Auditoria editorial: contraste, URLs canônicas e resumo do boletim na capa.
   Não altera narrações nem arquivos editoriais durante a leitura. */
(function(){
 var style=document.createElement('style');
 style.textContent='html body .masthead .tagline{opacity:1!important;background:#171a1d!important;color:#ffffff!important;font-weight:600!important}';
 document.head.append(style);
 document.querySelectorAll('a[href]').forEach(function(a){try{var u=new URL(a.href,location.origin);if(u.origin===location.origin&&/^\/(?:franco|pimentel)(?:\/(?:index\.html)?)?$/.test(u.pathname)){u.pathname='/'+u.pathname.split('/')[1]+'.html';a.href=u.href;}}catch(e){}});
 var grid=document.querySelector('#news-grid');if(!grid)return;
 var records=null,loading=false;
 function aplicar(){
  if(!records)return;
  var bySlug=new Map(records.map(function(r){return [r.slug,r];}));
  var newest=records.filter(function(r){return !r.fixado&&/^\d{4}-\d{2}-\d{2}$/.test(r.data||'');}).map(function(r){return r.data;}).sort().pop();
  if(newest){var foot=document.querySelector('footer');if(foot)foot.querySelectorAll('p').forEach(function(p){var t=p.textContent.replace(/Conteúdo atualizado em \d{2}\/\d{2}\/\d{4}/,'Conteúdo atualizado em '+newest.split('-').reverse().join('/'));if(t!==p.textContent)p.textContent=t;});}
  grid.querySelectorAll('.news-card').forEach(function(c){
   var a=c.querySelector('h3 a');if(!a)return;var m=a.pathname.match(/\/(bom-dia-amesc-\d{4}-\d{2}-\d{2})\.html$/);if(!m)return;
   var r=bySlug.get(m[1]);if(!r||!r.fonte_url)return;
   var detail=records.find(function(x){return x.slug!==r.slug&&x.data===r.data&&x.categoria_key==='clima'&&x.fonte_url===r.fonte_url;});if(!detail)return;
   var title='Bom dia, AMESC: serviços e agenda — '+r.data.slice(8)+'/'+r.data.slice(5,7);if(a.textContent!==title)a.textContent=title;
   var body=c.querySelector('.news-card-body,.news-body')||c;
   var lead=body.querySelector('.home-summary')||Array.from(body.children).find(function(x){return x.tagName==='P'&&!x.matches('.news-meta,.source,.byline,.img-caption,[data-pl-weather-detail]');});
   if(lead){var summary='Resumo da manhã: tempo, trânsito, agenda e serviços da região.';if(lead.textContent!==summary)lead.textContent=summary;}
   if(!body.querySelector('[data-pl-weather-detail]')){var p=document.createElement('p');p.dataset.plWeatherDetail='1';var link=document.createElement('a');link.href='/noticias/'+detail.slug+'.html';link.textContent='Previsão completa da Defesa Civil';p.append(link);if(lead)lead.after(p);else body.append(p);}
  });
 }
 function load(){if(loading)return;loading=true;fetch('/noticias.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw Error();return r.json();}).then(function(d){if(Array.isArray(d)){records=d;aplicar();}}).catch(function(){}).finally(function(){loading=false;});}
 var pending=false;new MutationObserver(function(){if(pending)return;pending=true;requestAnimationFrame(function(){pending=false;aplicar();});}).observe(grid,{childList:true,subtree:true});
 load();setInterval(load,300000);
})();

/* Vídeo vertical em destaque no feed (ordem Maikon 16/12/2026): card do
   monitoramento SC mostra a capa original inteira na moldura 9:16, sem
   recorte deformado. Idempotente; não altera os demais cards. */
(function(){
 var SLUG='sc-monitoramento-alerta-vitima-violencia-domestica-tornozeleira';
 function aplicar(){
  var grid=document.querySelector('#news-grid');if(!grid)return false;
  var card=null;
  grid.querySelectorAll('.news-card').forEach(function(c){
   var a=c.querySelector('h3 a');
   if(a&&a.pathname.indexOf(SLUG)!==-1)card=c;
  });
  if(!card)return false;
  var fig=card.querySelector('.news-thumb');if(!fig)return false;
  if(fig.dataset.plVideoVertical)return true;
  fig.dataset.plVideoVertical='1';
  fig.style.cssText+=';height:auto;aspect-ratio:9/16;max-width:340px;width:100%;margin-inline:auto;overflow:hidden;border-radius:10px;background:#000';
  var img=fig.querySelector('img');
  if(img)img.style.cssText+=';width:100%;height:100%;object-fit:cover;display:block';
  return true;
 }
 if(aplicar())return;
 if(window.MutationObserver){
  var obs=new MutationObserver(function(){if(aplicar())obs.disconnect();});
  obs.observe(document.body,{childList:true,subtree:true});
  setTimeout(function(){obs.disconnect();},15000);
 }
})();
