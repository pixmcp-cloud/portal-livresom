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
        /* 19/12/2026 18:26: celular do Maikon preso na home antiga, sem a
           capa do GPT. Quando um SW novo assume, recarrega UMA vez (trava
           em sessionStorage) para o aparelho pegar HTML/assets atuais. */
        var jaControlado = !!navigator.serviceWorker.controller;
        navigator.serviceWorker.addEventListener('controllerchange', function () {
          if (!jaControlado) return;
          try {
            if (sessionStorage.getItem('pl-sw-recarregou')) return;
            sessionStorage.setItem('pl-sw-recarregou', '1');
          } catch (e) { return; }
          location.reload();
        });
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
  // Artes homologadas da capa: não alteram anúncios contratados nem rodapé.
  var PL_CAPA_BANNERS = [
  {
    "id": "capa-jingle",
    "titulo": "Jingle grátis este mês",
    "href": "/patrocinador/jingle-livresom.html",
    "rotulo": "Publicidade",
    "vitrineEditorial": false,
    "imagem": "/images/capa-banners/jingle-1440.webp",
    "srcset": "/images/capa-banners/jingle-720.webp 720w, /images/capa-banners/jingle-1440.webp 1344w",
    "duracao": 7
  },
  {
    "id": "capa-anuncie",
    "titulo": "Anuncie aqui",
    "href": "/anuncie.html",
    "rotulo": "Publicidade",
    "vitrineEditorial": false,
    "imagem": "/images/capa-banners/anuncie-1440.webp",
    "srcset": "/images/capa-banners/anuncie-720.webp 720w, /images/capa-banners/anuncie-1440.webp 1440w",
    "duracao": 7
  },
  {
    "id": "capa-horoscopo",
    "titulo": "Horóscopo",
    "href": "/horoscopo.html",
    "rotulo": "CLICK NO BANNER E DESCUBRA MAIS",
    "vitrineEditorial": true,
    "imagem": "/images/capa-banners/horoscopo-1440.webp",
    "srcset": "/images/capa-banners/horoscopo-720.webp 720w, /images/capa-banners/horoscopo-1440.webp 1440w",
    "duracao": 7
  },
  {
    "id": "capa-policia",
    "titulo": "Polícia",
    "href": "/?categoria=policia",
    "rotulo": "CLICK NO BANNER E DESCUBRA MAIS",
    "vitrineEditorial": true,
    "imagem": "/images/capa-banners/policia-1440.webp",
    "srcset": "/images/capa-banners/policia-720.webp 720w, /images/capa-banners/policia-1440.webp 1440w",
    "duracao": 7
  },
  {
    "id": "capa-esporte",
    "titulo": "Esporte",
    "href": "/?categoria=esporte",
    "rotulo": "CLICK NO BANNER E DESCUBRA MAIS",
    "vitrineEditorial": true,
    "imagem": "/images/capa-banners/esporte-1440.webp",
    "srcset": "/images/capa-banners/esporte-720.webp 720w, /images/capa-banners/esporte-1440.webp 1440w",
    "duracao": 7
  },
  {
    "id": "capa-colunistas",
    "titulo": "Colunistas",
    "href": "/colunistas.html",
    "rotulo": "CLICK NO BANNER E DESCUBRA MAIS",
    "vitrineEditorial": true,
    "imagem": "/images/capa-banners/colunistas-1440.webp",
    "srcset": "/images/capa-banners/colunistas-720.webp 720w, /images/capa-banners/colunistas-1440.webp 1440w",
    "duracao": 7
  },
  {
    "id": "capa-brasil-e-mundo",
    "titulo": "Brasil e Mundo",
    "href": "/brasil-e-mundo.html",
    "rotulo": "CLICK NO BANNER E DESCUBRA MAIS",
    "vitrineEditorial": true,
    "imagem": "/images/capa-banners/brasil-e-mundo-1440.webp",
    "srcset": "/images/capa-banners/brasil-e-mundo-720.webp 720w, /images/capa-banners/brasil-e-mundo-1440.webp 1440w",
    "duracao": 7
  }
];
  var plAdsPromise = null;
  function plAds() {
    if (!plAdsPromise) {
      plAdsPromise = (window.fetch
        ? fetch('/publicidade.json?v=20261217-publicidade-automatica-coluna', { cache:'no-cache' })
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
      '.pl-ad-slide img.pl-ad-img{display:block;width:100%;height:auto;object-fit:contain}' +
      '.cl-patrocinio-banner{display:block;margin:4px auto 10px;max-width:860px}' +
      '.cl-patrocinio-banner img{display:block;width:100%;height:auto;object-fit:contain;border-radius:12px;box-shadow:0 10px 26px rgba(0,0,0,.25)}' +
      '.pl-ad-tema-vermelho{background:linear-gradient(100deg,#5c0512,#8f0d1d 60%,#b30d27)!important;color:#fff!important;border:0!important}' +
      '.pl-ad-tema-vermelho .pl-ad-titulo,.pl-ad-tema-vermelho .pl-ad-sub{color:#fff!important}' +
      '.pl-ad-tema-azul{background:linear-gradient(100deg,#041236,#0a1f44 60%,#123a7a)!important;color:#fff!important;border:0!important}' +
      '.pl-ad-tema-azul .pl-ad-titulo,.pl-ad-tema-azul .pl-ad-sub{color:#fff!important}' +
      '.pl-ad-tema-verde{background:linear-gradient(100deg,#022c22,#065f46 60%,#047857)!important;color:#fff!important;border:0!important}' +
      '.pl-ad-tema-verde .pl-ad-titulo,.pl-ad-tema-verde .pl-ad-sub{color:#fff!important}' +
      '.pl-ad-cta{display:inline-block;margin-top:4px;background:#ffb000;color:#1a1000;font-weight:900;' +
      'font-size:13px;padding:7px 16px;border-radius:999px}' +
      '.pl-ad-tema-claro{background:linear-gradient(100deg,#1a0505,#3d0a10 60%,#5c0512)!important;color:#fff!important;border:0!important}' +
      '.pl-ad-tema-claro .pl-ad-titulo,.pl-ad-tema-claro .pl-ad-sub{color:#fff!important}' +
      '.pl-ad-sub{font-weight:700;opacity:1}' +
      '.pl-ad-rotulo{display:block;color:#ffb000!important;font-weight:900;letter-spacing:.08em}' +
      '.pl-ad-titulo,.pl-ad-sub{display:block}' +
      '.pl-ad-tema-claro .pl-ad-cta{background:#ffb000;color:#1a1000}' +
      /* Flechinhas ACIMA do banner, em faixa própria (Maikon 26/12/2026
         13:15: "as flechinhas devem ser acima do banner e não em cima"
         — estavam sobre o banner cobrindo o texto). */
      '.pl-ad-controles{display:flex;justify-content:flex-end;gap:8px;padding:0 2px 6px}' +
      '.pl-ad-nav{position:static;transform:none;width:30px;height:30px;flex:none;' +
      'border:0;border-radius:50%;background:rgba(0,0,0,.38);color:#fff;font-size:17px;line-height:1;' +
      'cursor:pointer;opacity:.85;transition:opacity .25s;padding:0}' +
      '.pl-ad-carrossel:hover .pl-ad-nav,.pl-ad-carrossel:focus-within .pl-ad-nav{opacity:1}' +
      '.pl-ad-pontos{position:absolute;left:0;right:0;bottom:5px;display:flex;gap:6px;' +
      'justify-content:center;z-index:3}' +
      '.pl-ad-ponto{width:8px;height:8px;border-radius:50%;border:0;padding:0;cursor:pointer;' +
      'background:rgba(127,127,127,.55);transition:all .3s}' +
      '.pl-ad-ponto[aria-current="true"]{background:#c8102e;width:20px;border-radius:99px}' +
      '.pl-banner-rodape .pl-ad-carrossel{flex:1;min-width:0;border-radius:0;overflow:hidden;padding-bottom:12px}' +
      /* Banners do topo (Maikon 18/12/2026 16:30): fixo exclusivo e
         rotativo até 3, logo ABAIXO da Alpha — nunca acima, nunca no
         lugar dela. Altura controlada pra não empurrar a notícia. */
      '.pl-ad-topo{grid-column:1/-1;display:grid;gap:10px}' +
      '.pl-ad-topo .pl-ad-box{display:flex;flex-direction:column;gap:2px;align-items:flex-start;' +
      'text-decoration:none;border-radius:12px;padding:16px 18px;box-sizing:border-box}' +
      '.pl-ad-topo .pl-ad-titulo{font-size:20px;font-weight:900;line-height:1.25}' +
      '.pl-ad-topo .pl-ad-sub{font-size:14px;line-height:1.35}' +
      '.pl-ad-topo .pl-ad-rotulo{font-size:11px;text-transform:uppercase}' +
      '.pl-ad-topo img.pl-ad-img{border-radius:12px;max-height:180px;object-fit:contain;width:100%;height:auto}' +
      '.pl-ad-topo-convite{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;' +
      'border:1.5px dashed rgba(200,16,46,.55);border-radius:12px;padding:12px 16px;text-decoration:none;' +
      'color:inherit;font-weight:800;font-size:14.5px;line-height:1.35}' +
      '.pl-ad-topo-convite small{display:block;font-weight:600;opacity:.75;font-size:12.5px}' +
      '.pl-ad-topo-convite .pl-ad-cta{margin-top:0;white-space:nowrap}' +
      '@media(max-width:560px){.pl-ad-topo .pl-ad-box{padding:13px 14px}' +
      '.pl-ad-topo .pl-ad-titulo{font-size:17px}.pl-ad-topo img.pl-ad-img{max-height:120px}}' +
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
      '.pl-banner-rodape img.pl-ad-img{display:block;width:100%;height:auto;object-fit:contain;border-radius:8px}' +
      '.pl-banner-rodape .pl-ad-pontos{bottom:0;justify-content:flex-start}' +
      '.pl-banner-rodape .pl-ad-ponto{background:rgba(5,5,5,.28)}' +
      '.pl-banner-rodape .pl-ad-ponto[aria-current="true"]{background:#c8102e}' +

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
    /* Rodapé também exibe a IMAGEM do banner (Maikon 19/12/2026 15:31:
       "não foi a imagem so letras") — anúncio com imagem aprovada entra
       como imagem no rodapé, não só título/sub em texto. */
    if (ad.imagem && (espaco === 'colunista' || espaco === 'feed' || espaco === 'rodape' || espaco === 'topo-fixo' || espaco === 'topo-rotativo')) {
      var img = document.createElement('img');
      img.className = 'pl-ad-img'; img.src = ad.imagem;
      if (ad.srcset) img.srcset = ad.srcset;
      img.sizes = '(max-width:900px) 100vw, 860px';
      img.alt = ad.alt || ad.titulo || ''; img.loading = 'lazy';
      a.style.padding = '0'; a.style.border = '0'; a.style.background = 'transparent';
      a.appendChild(img);
      if (ad.vitrineEditorial) {
        a.rel = '';
        var convite = document.createElement('span');
        convite.className = 'pl-capa-banner-convite';
        convite.textContent = ad.rotulo;
        a.appendChild(convite);
      }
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
  /* REGRA PERMANENTE (Maikon 17/12/2026 22:50): coluna nova de
     colunista com patrocinador vigente recebe as publicidades
     AUTOMÁTICAS — banner grande + rodapé alternando patrocinador/
     jingle — sem ordem nem correção manual, e nunca nasce com o
     convite genérico "Patrocine esta coluna" havendo patrocinador
     vigente. Vale pra qualquer colunista: o patrocinador é o anúncio
     do publicidade.json com "patrocinador_coluna": "<slug>" e espaço
     "coluna-<slug>" (hoje: Pimentel = o Patrola Lanches, válido até
     16/01/2027; o rodapé alterna Patrola e Jingle grátis, Maikon
     17/12/2026 17:04 "vou deixar os 2 de mostruário"). Vencida a
     validade sem pagamento confirmado pelo Maikon, o banner volta
     ao convite genérico e o rodapé fica só com os demais anúncios
     do espaço. Nas páginas sem espaço de coluna, o rodapé segue o
     carrossel global de sempre. */
  var PL_RESERVADOS = { index:1, noticias:1, 'brasil-e-mundo':1, patrocinador:1,
    cidades:1, videos:1, audios:1, images:1, og:1 };
  function plColunistaSlug() {
    var m = location.pathname.match(/^\/([a-z0-9-]+)(?:\.html|\/.*)?$/);
    if (!m || PL_RESERVADOS[m[1]]) return null;
    return m[1];
  }
  function plPaginaPimentel() { return plColunistaSlug() === 'pimentel'; }
  function plAdCarrossel(espaco, deslocamento, aoTrocar) {
    plAdEstilo();
    var caixa = document.createElement('div');
    caixa.className = 'pl-ad-carrossel' + (espaco === 'rodape' ? ' pl-ad-push' : '');
    caixa.setAttribute('role', 'region');
    caixa.setAttribute('aria-roledescription', 'carrossel');
    caixa.setAttribute('aria-label', 'Publicidade');
    plAds().then(function (lista) {
      var ads;
      var slugColuna = espaco === 'rodape' ? plColunistaSlug() : null;
      if (slugColuna) {
        ads = lista.filter(function (a) {
          return a.espacos.indexOf('coluna-' + slugColuna) >= 0;
        });
        /* patrocinador da coluna abre o mostruário, jingle em seguida */
        ads.sort(function (a, b) {
          return (a.patrocinador_coluna === slugColuna ? 0 : 1) -
                 (b.patrocinador_coluna === slugColuna ? 0 : 1);
        });
        if (!ads.length) {
          ads = lista.filter(function (a) { return a.espacos.indexOf('rodape') >= 0; });
        }
      } else {
        ads = lista.filter(function (a) { return a.espacos.indexOf(espaco) >= 0; });
      }
      // Mascote autônomo só na home; a campanha não reaparece no banner de rodapé.
      if(espaco==='rodape'&&window.PortalAlpha&&!slugColuna){
        ads=ads.filter(function(ad){return ad.id!=='telemensagem-alpha';});
      }
      if (espaco === 'topo-fixo' || espaco === 'topo-rotativo' ||
          espaco === 'videos-tv-amesc' || espaco === 'esporte' || espaco === 'esporte-banner') {
        /* inventário com vaga: topo fixo 1, rotativo até 3 (inclui os
           pacotes Resumo/Bom Dia quando cadastrados no rotativo),
           Vídeos/TV AMESC exclusivo 1 — mesmo que o cadastro traga
           mais, só os primeiros entram; sem patrocinador vendido,
           nada de anúncio inventado nestes espaços */
        ads = ads.slice(0, espaco === 'topo-rotativo' ? 3 : 1);
        if (!ads.length) {
          /* sem patrocinador vendido: nada de anúncio inventado; quem
             chamou decide convite discreto ou esconder o espaço */
          caixa.dataset.plAdVazio = '1';
          if (aoTrocar) aoTrocar(null);
          return;
        }
      }
      if (!ads.length) ads = PL_ADS_PADRAO;
      if (espaco === 'feed' && document.getElementById('pl-capa-galeria')) {
        // Reaproveita um compromisso existente (inclusive validade) quando
        // a mesma campanha já consta da lista. Nunca troca criativo contratado.
        var jingle = lista.find(function (a) { return a.id === 'jingle-livresom'; });
        var vitrine = PL_CAPA_BANNERS.filter(function (b) {
          if(b.id !== 'capa-jingle') return true;
          var campanha = lista.some(function (a) { return a.href === b.href; });
          return campanha || jingle;
        });
        var padrao = ['jingle-livresom','anuncie-portal'];
        ads = ads.filter(function (a) {
          return padrao.indexOf(a.id) < 0 ||
            (a.id === 'jingle-livresom' && !vitrine.some(function (b) {return b.id === 'capa-jingle';}));
        }).concat(vitrine);
      }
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
      var controles = document.createElement('div');
      controles.className = 'pl-ad-controles';
      caixa.insertBefore(controles, trilho);
      function seta(classe, rotulo, delta) {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'pl-ad-nav ' + classe;
        b.textContent = delta < 0 ? '‹' : '›';
        b.setAttribute('aria-label', rotulo);
        b.addEventListener('click', function (ev) {
          ev.preventDefault(); ev.stopPropagation();
          ir(atual + delta); reiniciar();
        });
        controles.appendChild(b);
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
        if (pausado || semMovimento || document.hidden || !caixa.isConnected) return;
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
    /* Banners do topo (Maikon 18/12/2026 16:30): fixo exclusivo
       (R$ 800) e rotativo até 3 (R$ 600), logo ABAIXO da matéria
       fixada da Alpha — nunca acima dela, nunca no lugar dela.
       Sem patrocinador vendido, um convite discreto só; espaço
       rotativo vazio some em vez de mostrar caixa vazia. */
    function inserirTopo(ancora) {
      var topo = grade.querySelector('.pl-ad-topo');
      if (topo) {
        if (topo.previousElementSibling !== ancora) ancora.after(topo);
        return topo;
      }
      topo = document.createElement('div');
      topo.className = 'pl-ad-topo';
      topo.dataset.adSlot = 'home-topo';
      var slotFixo = document.createElement('div');
      slotFixo.className = 'pl-ad pl-ad-topo-fixo';
      slotFixo.dataset.adSlot = 'topo-fixo';
      slotFixo.appendChild(caixaAnuncio('topo-fixo', 0));
      var slotRot = document.createElement('div');
      slotRot.className = 'pl-ad pl-ad-topo-rotativo';
      slotRot.dataset.adSlot = 'topo-rotativo';
      slotRot.appendChild(caixaAnuncio('topo-rotativo', 0));
      topo.appendChild(slotFixo);
      topo.appendChild(slotRot);
      ancora.after(topo);
      plAds().then(function (lista) {
        var temFixo = lista.some(function (a) { return a.espacos.indexOf('topo-fixo') >= 0; });
        var temRot = lista.some(function (a) { return a.espacos.indexOf('topo-rotativo') >= 0; });
        if (!temRot) slotRot.remove();
        if (!temFixo) slotFixo.remove();
      });
      return topo;
    }
    /* Card órfão dobra de largura (ordem do Maikon, 25/12/2026 16:04):
       na grade de 2 colunas, matéria sozinha numa linha logo acima de
       bloco de largura total (propaganda/carrossel, fixada, coluna,
       separador de dia) ou no fim da grade ocupa as duas colunas,
       sem vazio à direita. Recalcula a cada mudança da grade/filtro. */
    function ajustarOrfaos() {
      var largos = ['card-fixado', 'pl-coluna-destaque', 'pl-alpha-editorial',
        'pl-ad-feed', 'pl-ad-topo', 'pl-dia-sep'];
      var coluna = 0, ultimo = null, orfaos = [];
      Array.prototype.forEach.call(grade.children, function (el) {
        if (el.hidden || el.classList.contains('hidden')) return;
        if (el.classList.contains('pl-ad-topo') && !el.childElementCount) return;
        var largo = largos.some(function (c) { return el.classList.contains(c); });
        if (largo) {
          if (coluna === 1 && ultimo) orfaos.push(ultimo);
          coluna = 0; ultimo = null; return;
        }
        if (el.classList.contains('news-card')) {
          coluna = (coluna + 1) % 2; ultimo = el;
        }
      });
      if (coluna === 1 && ultimo) orfaos.push(ultimo);
      Array.prototype.forEach.call(
        grade.querySelectorAll(':scope > .news-card'), function (card) {
          var deve = orfaos.indexOf(card) >= 0;
          if (card.classList.contains('pl-card-orfao-largo') !== deve) {
            card.classList.toggle('pl-card-orfao-largo', deve);
          }
        });
    }
    function inserirNoFeed() {
      var cards0 = grade.querySelectorAll(':scope > .news-card');
      if (cards0.length < 2) { ajustarOrfaos(); return; } /* grade curta: sem anúncio */
      var visiveis=Array.prototype.filter.call(cards0,function(card){return !card.hidden&&!card.classList.contains('hidden');});
      var topo = inserirTopo(visiveis[0]||cards0[0]);
      // Na capa editorial, o anúncio rotativo existente vem depois de duas notícias.
      // Os espaços comerciais contratados ficam imediatamente abaixo da Alpha.
      var capa = document.getElementById('pl-capa-galeria');
      var itens = capa && !capa.hidden ? Array.prototype.filter.call(cards0, function (card) {
        return !card.classList.contains('card-fixado') && !card.hasAttribute('data-coluna-destaque') && !card.hidden && !card.classList.contains('hidden');
      }) : [];
      var ancora = itens.length >= 2 ? itens[1] : topo;
      var existente = grade.querySelector('.pl-ad-feed');
      if (existente) {
        if (existente.previousElementSibling !== ancora) ancora.after(existente);
        ajustarOrfaos();
        return;
      }
      if (inserindo) return;
      inserindo = true;
      var slot = document.createElement('div');
      slot.className = 'pl-ad pl-ad-feed';
      slot.dataset.adSlot = 'home-feed';
      slot.dataset.plAdPreenchido = '1';
      slot.appendChild(caixaAnuncio('feed', 0));
      ancora.after(slot);
      inserindo = false;
      ajustarOrfaos();
    }
    inserirNoFeed();
    if (window.MutationObserver) {
      var timer = null;
      new MutationObserver(function (registros) {
        var relevante = registros.some(function (r) {
          return r.type === 'childList' || r.target.parentNode === grade;
        });
        if (!relevante) return;
        clearTimeout(timer);
        timer = setTimeout(inserirNoFeed, 300);
      }).observe(grade, {
        childList: true, subtree: true,
        attributes: true, attributeFilter: ['class', 'hidden']
      });
    }
  }


  /* Patrocínio Esporte (R$ 200 rodapé / R$ 400 banner+rodapé) e
     Vídeos/TV AMESC (R$ 300 exclusivo), ordens do Maikon 18/12/2026:
     o criativo entra no publicidade.json na liberação do pagamento
     confirmado, com validade_ate = vencimento; vencido sem renovação
     paga, some sozinho. Sem patrocinador vendido, nenhum espaço
     vazio nem anúncio inventado aparece. */
  try {
    var plInserirSecao = function (espaco, ancora, antes) {
      plAds().then(function (lista) {
        var tem = lista.some(function (a) { return a.espacos.indexOf(espaco) >= 0; });
        if (!tem || !ancora || ancora.querySelector('[data-ad-slot="' + espaco + '"]')) return;
        var slot = document.createElement('div');
        slot.className = 'pl-ad pl-ad-secao';
        slot.dataset.adSlot = espaco;
        slot.style.margin = '14px 0';
        slot.appendChild(caixaAnuncio(espaco, 0));
        if (antes) ancora.prepend(slot); else ancora.appendChild(slot);
      });
    };
    var tvAmesc = document.getElementById('tv-amesc');
    if (tvAmesc) plInserirSecao('videos-tv-amesc', tvAmesc, false);
    if (/[?&]categoria=esporte(&|$)/.test(location.search)) {
      var gradeEsporte = document.getElementById('news-grid');
      var paiEsporte = gradeEsporte && gradeEsporte.parentElement;
      if (paiEsporte) {
        plInserirSecao('esporte-banner', paiEsporte, true);
        plInserirSecao('esporte', paiEsporte, false);
      }
    }
  } catch (e) { /* patrocínio de seção nunca quebra a página */ }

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

  /* Banner grande "Patrocínio da coluna" AUTOMÁTICO (regra permanente
     acima): em qualquer página /<colunista>/<coluna>.html — inclusive
     coluna publicada pelo perfil do colunista, que nasce com o bloco
     genérico — o patrocinador vigente do publicidade.json entra
     sozinho, sem editar a página. Se o bloco já traz o patrocinador
     vigente (HTML estático do gerador), nada muda. Sem patrocinador
     vigente (validade vencida sem pagamento confirmado), o bloco
     volta ao convite "Patrocine esta coluna" — nunca espaço quebrado. */
  try {
    var slugPatr = plColunistaSlug();
    var blocoPatr = document.querySelector('.cl-patrocinio');
    var ehPaginaColuna = !!slugPatr &&
      /^\/[a-z0-9-]+\/[^\/]+\.html$/.test(location.pathname);
    if (slugPatr && (blocoPatr || ehPaginaColuna)) {
      plAds().then(function (lista) {
        var patr = null;
        lista.forEach(function (a) {
          if (!patr && a.patrocinador_coluna === slugPatr) patr = a;
        });
        if (patr) {
          if (!blocoPatr) {
            blocoPatr = document.createElement('section');
            blocoPatr.className = 'cl-patrocinio';
            blocoPatr.setAttribute('aria-label', 'Patrocínio da coluna');
            var main = document.querySelector('main');
            if (main) main.appendChild(blocoPatr);
            else document.body.appendChild(blocoPatr);
          }
          if (blocoPatr.getAttribute('data-patrocinio-anuncio') === patr.id) return;
          blocoPatr.setAttribute('data-patrocinio-anuncio', patr.id);
          blocoPatr.innerHTML = '';
          var rot = document.createElement('p');
          rot.className = 'cl-patrocinio-rotulo';
          rot.textContent = patr.rotulo || 'Patrocínio da coluna';
          blocoPatr.appendChild(rot);
          var link = document.createElement('a');
          link.className = 'cl-patrocinio-banner';
          link.href = patr.href; link.rel = 'sponsored';
          link.setAttribute('aria-label',
            'Patrocínio da coluna: ' + (patr.titulo || '') + ' — conhecer');
          if (patr.imagem) {
            var img = document.createElement('img');
            img.src = patr.imagem;
            if (patr.srcset) img.srcset = patr.srcset;
            img.sizes = '(max-width:900px) 100vw, 860px';
            img.width = 1200; img.height = 337; img.loading = 'lazy';
            img.alt = patr.alt || patr.titulo || '';
            link.appendChild(img);
          } else {
            link.textContent = patr.titulo || '';
          }
          blocoPatr.appendChild(link);
          var nome = document.createElement('p');
          nome.className = 'cl-patrocinio-nome';
          nome.textContent = patr.titulo || '';
          blocoPatr.appendChild(nome);
          if (patr.sub) {
            var sub = document.createElement('p');
            sub.textContent = patr.sub + ' Toque no banner e conheça.';
            blocoPatr.appendChild(sub);
          }
        } else if (blocoPatr &&
                   blocoPatr.hasAttribute('data-patrocinio-anuncio')) {
          var nomeCol = blocoPatr.getAttribute('data-colunista-nome') ||
            (slugPatr === 'pimentel' ? 'Jorge Pimentel'
             : slugPatr.charAt(0).toUpperCase() + slugPatr.slice(1));
          blocoPatr.removeAttribute('data-patrocinio-anuncio');
          blocoPatr.innerHTML =
            '<p class="cl-patrocinio-rotulo">Patrocínio da coluna</p>' +
            '<p><strong>Patrocine esta coluna.</strong> Sua marca toda semana ' +
            'ao lado de ' + nomeCol.split(' ')[0] +
            ', bem aqui no rodapé de cada artigo.</p>' +
            '<p class="cl-patrocinio-acao"><a class="fr-btn" ' +
            'href="https://wa.me/5548999951729?text=' +
            encodeURIComponent('Olá, Portal LivreSom! Quero saber sobre ' +
              'patrocinar a coluna de ' + nomeCol + '.') + '" ' +
            'target="_blank" rel="noopener">Patrocine esta coluna</a></p>';
        }
      }).catch(function () { /* mantém o bloco como está */ });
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
      var slugRodape = plColunistaSlug();
      banner.setAttribute('aria-label',
        'Publicidade: sua marca aqui para toda a região — anuncie no Portal LivreSom');
      var btnAnuncie = document.createElement('a');
      btnAnuncie.className = 'pl-br-btn';
      btnAnuncie.href = '/anuncie.html';
      btnAnuncie.style.textDecoration = 'none';
      btnAnuncie.textContent = 'Anuncie';
      var alphaMascote=window.PortalAlpha?.mount(banner);
      if(alphaMascote)plAds().then(function(lista){alphaMascote.show(lista.find(function(ad){return ad.id==='telemensagem-alpha'&&ad.espacos.indexOf('rodape')>=0;}));});
      banner.appendChild(plAdCarrossel('rodape', 0, slugRodape
        ? function (ad) {
            /* botão acompanha o anúncio da vez no mostruário da coluna
               (patrocinador <-> jingle), nunca aponta pro destino errado;
               sem anúncio do espaço da coluna, volta ao "Anuncie" global */
            if (ad.espacos && ad.espacos.indexOf('coluna-' + slugRodape) >= 0) {
              btnAnuncie.href = ad.href;
              btnAnuncie.rel = 'sponsored';
              btnAnuncie.textContent = 'Conhecer';
              banner.setAttribute('aria-label',
                (ad.rotulo || 'Publicidade') + ': ' + (ad.titulo || ''));
            } else {
              btnAnuncie.href = '/anuncie.html';
              btnAnuncie.removeAttribute('rel');
              btnAnuncie.textContent = 'Anuncie';
            }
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
        document.documentElement.style.scrollPaddingBottom = '';
        /* sem gravar nada: atualizar a página traz a publicidade de volta */
      });
      banner.appendChild(fechar);
      document.body.appendChild(banner);
      /* Rodapé FIXO em todos os tamanhos (Maikon 18/12/2026 15:19):
         no desktop ele era empurrado pro fim da página e sumia da
         amostra; agora fica visível no rodapé da tela, centralizado,
         com espaço reservado no fim da página pra não cobrir conteúdo. */
      function posicionarBanner(){
        if(!banner.isConnected)return;
        if(banner.parentElement!==document.body||banner!==document.body.lastElementChild)document.body.appendChild(banner);
        /* Reserva maior que o rodapé + respiro (Maikon, 21/12/2026:
           bloco do patrocinador cortado pelo rodapé fixo no celular):
           no fim da página dá pra rolar até o texto/botões ficarem
           inteiros acima do banner, em qualquer anúncio da rotação. */
        var reserva=(banner.offsetHeight+36)+'px';
        document.body.style.paddingBottom=reserva;
        document.documentElement.style.scrollPaddingBottom=reserva;
      }
      posicionarBanner();
      if(window.ResizeObserver)new ResizeObserver(posicionarBanner).observe(banner);
      window.addEventListener('load',posicionarBanner);
    }
  } catch (e) { /* banner é melhoria progressiva */ }


  /* ---------- 4b) Redes sociais do Portal no RODAPÉ DA PÁGINA
     (ordem Maikon 19/12/2026 14:20; correção 14:24: no rodapé da
     página, NUNCA dentro do banner/propaganda de rodapé). Só redes oficiais
     existentes: Instagram, Facebook, YouTube, TikTok e WhatsApp da redação.
     Threads do Portal ainda não existe — não inventar. */
  try {
    var PL_REDES = [
      { nome:'Instagram', handle:'@portal.livresom', href:'https://www.instagram.com/portal.livresom/', cor:'linear-gradient(45deg,#f09433,#e6683c,#dc2743,#cc2366,#bc1888)', icone:'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5"/><circle cx="12" cy="12" r="4.4"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor" stroke="none"/></svg>' },
      { nome:'Facebook', handle:'Portal.Livresom', href:'https://www.facebook.com/Portallivresom', cor:'#1877f2', icone:'<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.1-.1-2.1-.1-2.1 0-3.6 1.3-3.6 3.7V11H8.2v3h2.5v7h2.8z"/></svg>' },
      { nome:'YouTube', handle:'@portallivresom', href:'https://www.youtube.com/@portallivresom', cor:'#ff0000', icone:'<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8c1.6.4 7.8.4 7.8.4s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8zM10 15.2V8.8L15.5 12z"/></svg>' },
      { nome:'TikTok', handle:'@portal.livresom', href:'https://www.tiktok.com/@portal.livresom', cor:'#000000', icone:'<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M19.6 6.7a4.8 4.8 0 0 1-3.5-4.2V2h-3.4v13.7a2.9 2.9 0 1 1-2-2.7V9.4a6.3 6.3 0 1 0 5.4 6.3V8.6a8 8 0 0 0 4.6 1.4V6.6c-.4 0-.8 0-1.1.1z"/></svg>' },
      { nome:'WhatsApp', handle:'(48) 99995-1729', href:'https://wa.me/5548999951729?text=Ol%C3%A1%2C%20Portal%20LivreSom!', cor:'#1faa55', icone:'<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5.1-1.3A10 10 0 1 0 12 2zm0 18.2c-1.6 0-3.1-.4-4.4-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.6-6.1c-.3-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1-.2.3-.6.8-.8 1-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-2-1.2 7.5 7.5 0 0 1-1.4-1.7c-.1-.3 0-.4.1-.5l.4-.5c.1-.2.1-.3 0-.5l-.8-1.9c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1.1 2.7c.1.2 1.9 2.9 4.5 4 .6.3 1.1.4 1.5.6.6.2 1.2.2 1.6.1.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.5-.3z"/></svg>' }
    ];
    var estiloRedes = document.createElement('style');
    estiloRedes.textContent =
      '.pl-redes-rodape{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;align-items:center;margin:16px auto 6px;max-width:760px;text-align:center}' +
      '.pl-redes-rodape .pl-redes-titulo{flex:1 1 100%;font-weight:900;font-size:15px;margin:0}' +
      '.pl-rede-btn{display:inline-flex;align-items:center;gap:8px;padding:9px 15px;border-radius:999px;color:#fff!important;font-weight:800;text-decoration:none;font-size:14px;box-shadow:0 3px 10px rgba(0,0,0,.18)}' +
      '.pl-rede-btn svg{flex:none}.pl-rede-btn small{display:block;font-weight:600;font-size:11px;opacity:.92;text-align:left}' +
      '@media(max-width:560px){.pl-rede-btn{padding:8px 12px;font-size:13px}}';
    document.head.appendChild(estiloRedes);
    function plRedeLink(rede, classe, comTexto) {
      var a = document.createElement('a');
      a.className = classe;
      a.href = rede.href;
      a.target = '_blank';
      a.rel = 'noopener';
      a.style.background = rede.cor;
      a.setAttribute('aria-label', rede.nome + ' do Portal LivreSom: ' + rede.handle);
      a.title = rede.nome + ' — ' + rede.handle;
      a.innerHTML = rede.icone + (comTexto
        ? '<span>' + rede.nome + '<small>' + rede.handle + '</small></span>' : '');
      return a;
    }
    var rodape = document.querySelector('footer.footer, footer');
    if (rodape && !rodape.querySelector('.pl-redes-rodape')) {
      var caixa = document.createElement('nav');
      caixa.className = 'pl-redes-rodape';
      caixa.setAttribute('aria-label', 'Redes sociais do Portal LivreSom');
      var titulo = document.createElement('p');
      titulo.className = 'pl-redes-titulo';
      titulo.textContent = 'Siga o Portal LivreSom';
      caixa.appendChild(titulo);
      PL_REDES.forEach(function (rede) { caixa.appendChild(plRedeLink(rede, 'pl-rede-btn', true)); });
      var alvo = rodape.querySelector('.footer-inner') || rodape;
      alvo.appendChild(caixa);
    }
  } catch (e) { /* redes são melhoria progressiva */ }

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

/* ---------- Premium visual (ordem do Maikon 18/12/2026 15:19) ----------
   Card de play melhorado em TODAS as notícias e links de ação como
   botões premium, no padrão aprovado na coluna do Maikon: play verde
   brilhante 3D, pause vermelho brilhante, ícone branco, tamanho
   travado ~64px PC/tablet e 60px celular no card da matéria/coluna.
   Só apresentação: não muda reprodução, sequência nem navegação. */
(function () {
  try {
    var verde = 'radial-gradient(ellipse 70% 42% at 50% 12%,rgba(255,255,255,.95),rgba(255,255,255,.3) 50%,rgba(255,255,255,0) 72%),linear-gradient(180deg,#5fd97a,#22b14c 48%,#0a6e2c)';
    var vermelho = 'radial-gradient(ellipse 70% 42% at 50% 12%,rgba(255,255,255,.95),rgba(255,255,255,.3) 50%,rgba(255,255,255,0) 72%),linear-gradient(180deg,#ff7a6e,#ee2a24 48%,#9c0b15)';
    var st = document.createElement('style');
    st.id = 'pl-premium-20261218';
    st.textContent =
      /* card de áudio da matéria/coluna: limpo e premium nos 3 temas */
      '.pl-audio{background:linear-gradient(135deg,rgba(34,177,76,.08),rgba(200,16,46,.05))!important;' +
      'border:1px solid rgba(120,130,140,.35)!important;border-left:5px solid #0a6e2c!important;' +
      'border-radius:16px!important;box-shadow:0 6px 18px rgba(0,0,0,.12)!important;color:inherit!important}' +
      '.pl-recorded-heading strong,.pl-audio-head strong{font-size:18px!important;font-weight:900!important}' +
      '.pl-audio .pl-recorded-heading p,.pl-audio .pl-audio-head p{color:inherit!important;opacity:.75}' +
      /* play 3D premium travado: 64px PC/tablet, 60px celular */
      '.pl-audio .pl-round-play,.pl-audio .pl-audio-play{flex:0 0 64px!important;width:64px!important;' +
      'height:64px!important;min-width:64px;max-width:64px;min-height:64px!important;max-height:64px;' +
      'border-radius:50%!important;border:1px solid #0b6b2e!important;color:#fff!important;' +
      'background:' + verde + '!important;' +
      'box-shadow:inset 0 2px 3px rgba(255,255,255,.8),inset 0 -7px 12px rgba(0,60,20,.45),0 4px 0 #075c24,0 8px 16px rgba(10,110,44,.35)!important;' +
      'transition:background .25s ease,transform .12s ease}' +
      '.pl-audio .pl-round-play.is-playing,.pl-audio .pl-audio-play.is-playing{' +
      'border-color:#8f0d16!important;background:' + vermelho + '!important;' +
      'box-shadow:inset 0 2px 3px rgba(255,255,255,.8),inset 0 -7px 12px rgba(80,0,5,.45),0 4px 0 #7d0911,0 8px 16px rgba(180,16,28,.35)!important}' +
      '.pl-audio .pl-round-play span,.pl-audio .pl-audio-play span{color:#fff!important;font-size:27px!important;' +
      'text-shadow:0 1px 3px rgba(0,0,0,.45)!important}' +
      '@media(max-width:640px){.pl-audio .pl-round-play,.pl-audio .pl-audio-play{flex-basis:60px!important;' +
      'width:60px!important;height:60px!important;min-width:60px;max-width:60px;min-height:60px!important;max-height:60px}}' +
      /* linha do tempo no verde do play */
      '.pl-seek::-webkit-slider-runnable-track{background:linear-gradient(to right,#16a34a 0 var(--played),rgba(130,140,150,.35) var(--played) 100%)!important}' +
      '.pl-seek::-webkit-slider-thumb{background:#0a6e2c!important}' +
      '.pl-seek::-moz-range-progress{background:#16a34a!important}.pl-seek::-moz-range-thumb{background:#0a6e2c!important}' +
      /* play dos cards (home e Brasil e Mundo) no mesmo padrão */
      '.bm-card-play{width:52px!important;height:52px!important;min-width:52px;border-radius:50%!important;' +
      'border:1px solid #0b6b2e!important;color:#fff!important;background:' + verde + '!important;' +
      'box-shadow:inset 0 2px 3px rgba(255,255,255,.8),inset 0 -6px 10px rgba(0,60,20,.45),0 3px 0 #075c24,0 6px 12px rgba(10,110,44,.3)!important}' +
      '.bm-card-play[aria-pressed="true"]{border-color:#8f0d16!important;background:' + vermelho + '!important;' +
      'box-shadow:inset 0 2px 3px rgba(255,255,255,.8),inset 0 -6px 10px rgba(80,0,5,.45),0 3px 0 #7d0911,0 6px 12px rgba(180,16,28,.3)!important}' +
      '#inicio .home-audio-button{border:1px solid #0b6b2e!important;color:#fff!important;background:' + verde + '!important;' +
      'box-shadow:inset 0 2px 3px rgba(255,255,255,.8),inset 0 -6px 10px rgba(0,60,20,.45),0 3px 0 #075c24,0 6px 12px rgba(10,110,44,.3)!important;' +
      'border-radius:12px!important;min-height:48px!important}' +
      '#inicio .home-audio-button.is-playing{border-color:#8f0d16!important;background:' + vermelho + '!important;' +
      'box-shadow:inset 0 2px 3px rgba(255,255,255,.8),inset 0 -6px 10px rgba(80,0,5,.45),0 3px 0 #7d0911,0 6px 12px rgba(180,16,28,.3)!important}' +
      /* links de ação como botões premium (compartilhar, voltar, ler a
         coluna, patrocinador, CTA) — toque confortável, contraste nos temas */
      'main .fr-btn,main .pl-btn,main .pl-ler,.share-row a,.report-share,.report-back,' +
      '.cl-patrocinio-acao a,.pl-recorded-controls button,.pl-audio-controls button{' +
      'display:inline-flex!important;align-items:center;justify-content:center;gap:8px;' +
      'min-height:48px;padding:11px 22px!important;border-radius:999px!important;' +
      'font-weight:900!important;font-size:15px;line-height:1.2;text-decoration:none!important;' +
      'border:1px solid #8f0d16!important;color:#fff!important;' +
      'background:radial-gradient(ellipse 80% 60% at 50% 0%,rgba(255,255,255,.35),rgba(255,255,255,0) 60%),linear-gradient(180deg,#e51d29,#b90f19)!important;' +
      'box-shadow:inset 0 1px 2px rgba(255,255,255,.55),inset 0 -3px 6px rgba(80,0,5,.4),0 3px 0 #8c0b14,0 6px 14px rgba(180,16,28,.28)!important;' +
      'transition:transform .12s ease,filter .15s ease}' +
      'main .fr-btn:hover,main .pl-btn:hover,main .pl-ler:hover,.share-row a:hover,' +
      '.report-share:hover,.report-back:hover{filter:brightness(1.07)}' +
      'main .fr-btn:active,main .pl-btn:active,main .pl-ler:active,.share-row a:active{' +
      'transform:translateY(2px);box-shadow:inset 0 1px 2px rgba(255,255,255,.4),0 1px 0 #8c0b14!important}' +
      /* WhatsApp: verde premium, só ícone quando já é só ícone */
      '.share-row .whatsapp-share,main .cl-wpp-icone{border-color:#0b6b2e!important;' +
      'background:' + verde + '!important;' +
      'box-shadow:inset 0 1px 2px rgba(255,255,255,.55),inset 0 -3px 6px rgba(0,60,20,.4),0 3px 0 #075c24,0 6px 14px rgba(10,110,44,.3)!important}' +
      'main .fr-btn-azul{border-color:#0a2a5e!important;' +
      'background:radial-gradient(ellipse 80% 60% at 50% 0%,rgba(255,255,255,.35),rgba(255,255,255,0) 60%),linear-gradient(180deg,#1d5fd6,#0f3f96)!important;' +
      'box-shadow:inset 0 1px 2px rgba(255,255,255,.55),inset 0 -3px 6px rgba(0,20,60,.4),0 3px 0 #0a2a5e,0 6px 14px rgba(15,63,150,.3)!important}' +
      /* controles secundários do player: botão claro premium, sem competir com o play */
      '.pl-recorded-controls button,.pl-audio-controls button{border:1px solid rgba(120,130,140,.55)!important;' +
      'background:linear-gradient(180deg,rgba(255,255,255,.95),rgba(235,238,242,.95))!important;color:#222!important;' +
      'box-shadow:0 2px 0 rgba(90,100,110,.45),0 4px 10px rgba(0,0,0,.12)!important;min-height:44px}' +
      '@media(prefers-reduced-motion:reduce){.pl-audio .pl-round-play,.bm-card-play,' +
      'main .fr-btn,main .pl-btn{transition:none}}';
    document.head.appendChild(st);

    /* Título do card + duração visível sem apertar o play */
    var ehColuna = !!document.querySelector('main[data-pl-column-audio]');
    var ehServico = !!document.querySelector('main[data-pl-service-audio]');
    function ajustarCard() {
      var titulo = document.querySelector('.pl-recorded-heading strong');
      var textoTitulo = ehColuna ? '🎧 Ouça esta coluna' : (ehServico ? '🎧 Ouça o resumo' : '🎧 Ouça esta notícia');
      if (titulo && !titulo.closest('#pl-audio.pl-player-editorial') && titulo.textContent !== textoTitulo) titulo.textContent = textoTitulo;
      var audio = document.querySelector('.pl-recorded audio');
      if (audio && audio.preload !== 'metadata') {
        audio.preload = 'metadata';
        try { audio.load(); } catch (e) {}
      }
    }
    ajustarCard();
    if (window.MutationObserver) {
      var obs = new MutationObserver(ajustarCard);
      obs.observe(document.body, { childList: true, subtree: true });
      setTimeout(function () { obs.disconnect(); }, 8000);
    }

    /* Coluna com áudio gravado mas sem player no DOM (o leitor só monta
       em matéria com slug igual ao arquivo): monta o mesmo card premium
       a partir do meta portal:audio, sem duplicar se o leitor montar. */
    var meta = document.querySelectorAll('meta[name="portal:audio"]');
    var caminho = meta.length === 1 ? (meta[0].content || '').trim() : '';
    if (caminho && /^\/audios\/[a-z0-9-]+\.mp3$/.test(caminho) &&
        !document.getElementById('pl-audio')) {
      var ancora = document.querySelector('.cl-opiniao') ||
                   document.querySelector('main h1');
      if (ancora) {
        var box = document.createElement('section');
        box.id = 'pl-audio';
        box.className = 'pl-audio';
        box.setAttribute('aria-label', ehColuna ? 'Ouça esta coluna' : (ehServico ? 'Ouça o resumo' : 'Ouça esta notícia'));
        box.innerHTML =
          '<div class="pl-recorded-heading"><strong>' +
          (ehColuna ? '🎧 Ouça esta coluna' : (ehServico ? '🎧 Ouça o resumo' : '🎧 Ouça esta notícia')) +
          '</strong>' + (ehServico ? '' : '<p>Narração: repórter do Portal LivreSom.</p>') + '</div>' +
          '<div class="pl-player-row">' +
          '<button type="button" class="pl-recorded-play pl-round-play" aria-label="Reproduzir">' +
          '<span aria-hidden="true">▶</span></button>' +
          '<div class="pl-timeline"><input class="pl-seek" type="range" min="0" max="1" ' +
          'step="0.1" value="0" disabled aria-label="Posição da narração">' +
          '<div class="pl-time" aria-hidden="true">0:00 / —:—</div></div></div>' +
          '<p class="pl-recorded-status" role="status">Toque em reproduzir para ouvir.</p>';
        ancora.insertAdjacentElement('afterend', box);
        var som = new Audio();
        som.preload = 'metadata';
        som.src = caminho;
        var botao = box.querySelector('.pl-round-play');
        var barra = box.querySelector('.pl-seek');
        var relogio = box.querySelector('.pl-time');
        var estado = box.querySelector('.pl-recorded-status');
        var fmt = function (n) {
          return isFinite(n) ? Math.floor(n / 60) + ':' +
            String(Math.floor(n % 60)).padStart(2, '0') : '—:—';
        };
        function atualizar() {
          var ok = isFinite(som.duration) && som.duration > 0;
          barra.disabled = !ok;
          barra.max = ok ? som.duration : 1;
          barra.value = ok ? Math.min(som.currentTime, som.duration) : 0;
          barra.style.setProperty('--played',
            ok ? (som.currentTime / som.duration * 100) + '%' : '0%');
          relogio.textContent = fmt(som.currentTime) + ' / ' + fmt(som.duration);
          var tocando = !som.paused && !som.ended;
          botao.querySelector('span').textContent = tocando ? '❚❚' : '▶';
          botao.classList.toggle('is-playing', tocando);
          botao.setAttribute('aria-label', tocando ? 'Pausar' : 'Reproduzir');
        }
        botao.addEventListener('click', function () {
          if (som.paused || som.ended) {
            if (som.ended) som.currentTime = 0;
            som.play().catch(function () {
              estado.textContent = 'Não foi possível iniciar. Tente novamente.';
            });
          } else { som.pause(); }
        });
        barra.addEventListener('input', function () {
          if (isFinite(som.duration)) { som.currentTime = Number(barra.value); atualizar(); }
        });
        ['loadedmetadata', 'durationchange', 'timeupdate', 'play', 'pause', 'ended']
          .forEach(function (ev) { som.addEventListener(ev, atualizar); });
        som.addEventListener('play', function () { estado.textContent = 'Reproduzindo a narração.'; });
        som.addEventListener('pause', function () {
          if (!som.ended) estado.textContent = 'Narração pausada.';
        });
        som.addEventListener('ended', function () { estado.textContent = 'Narração concluída.'; });
        window.addEventListener('pagehide', function () { som.pause(); });
        atualizar();
      }
    }
  } catch (e) { /* premium é melhoria progressiva */ }
})();

/* LIA 22/12: resgate estritamente da página interna quando o navegador ainda executa leitor em cache antigo. */
(()=>{const article=document.querySelector('main article.artigo,main[data-pl-column-audio],main.report article'),c=document.querySelector('link[rel="canonical"]');
 if(!article||!c||!document.querySelector('meta[property="og:type"][content="article"]'))return;
 const u=new URL(c.href,location.href),p=u.pathname,alias=location.pathname==='/noticias/salvetti-gaivota.html'&&p==='/salvetti-gaivota.html';
 if(u.origin!==location.origin||(p!==location.pathname&&!alias)||!(/^\/(?:noticias|brasil-e-mundo)\/[a-z0-9-]+\.html$/.test(p)||/^\/[a-z0-9-]+\/coluna-[a-z0-9-]+\.html$/.test(p)||p==='/salvetti-gaivota.html'))return;
 const standard=document.querySelector('#pl-audio.pl-player-editorial');
 if(standard&&(document.querySelector('.qa-social,script[data-pl-conversa]')||document.querySelector('script[src*="/portal-leitor-compacto.js?v=4"]')))return;
 if(document.querySelector('script[data-pl-reader-recovery]'))return;
 const obsolete=document.querySelector('#pl-audio:not(.pl-player-editorial)');if(obsolete)obsolete.hidden=true;
 const reader=document.createElement('script');reader.dataset.plReaderRecovery='1';reader.src='/portal-leitor-compacto.js?v=4';reader.onerror=()=>{if(obsolete)obsolete.hidden=false;};document.head.append(reader);
})();
