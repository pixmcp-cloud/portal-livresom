/* Contagem regressiva para 2027 — ordem do Maikon, 31/12/2026 18h37.
   Módulo sazonal: entra logo depois do card fixado da Alpha no feed,
   vira celebração à meia-noite e some sozinho ao meio-dia de 01/01/2027. */
(function () {
  'use strict';
  var ALVO = Date.UTC(2027, 0, 1, 3, 0, 0); /* 01/01/2027 00:00 America/Sao_Paulo */
  var FIM = Date.UTC(2027, 0, 1, 15, 0, 0); /* celebração até 01/01/2027 12:00 SP */
  if (Date.now() >= FIM) return;

  var css = [
    '#pl-contagem-2027{grid-column:1/-1;position:relative;overflow:hidden;border-radius:18px;padding:22px 16px 18px;text-align:center;color:#fff;background:radial-gradient(120% 160% at 50% -20%,#274b8f 0%,#101d3d 45%,#070d22 100%);border:1px solid rgba(255,199,64,.45);box-shadow:0 14px 34px rgba(3,8,30,.45),inset 0 1px 0 rgba(255,255,255,.18);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}',
    '#pl-contagem-2027::before{content:"";position:absolute;inset:0;background:radial-gradient(2px 2px at 12% 22%,#ffd766 50%,transparent 51%),radial-gradient(2px 2px at 84% 16%,#fff 50%,transparent 51%),radial-gradient(2px 2px at 68% 78%,#ff5a5a 50%,transparent 51%),radial-gradient(2px 2px at 26% 84%,#7dd3fc 50%,transparent 51%),radial-gradient(2px 2px at 46% 12%,#fff 50%,transparent 51%);opacity:.85;pointer-events:none}',
    '.plc-kicker{position:relative;font-size:12px;font-weight:800;letter-spacing:3px;color:#ffc740;text-transform:uppercase}',
    '.plc-title{position:relative;margin:6px 0 2px;font-size:clamp(24px,6vw,40px);line-height:1.05;font-weight:900;letter-spacing:.2px}',
    '.plc-title b{color:#ffc740}',
    '.plc-sub{position:relative;margin:0 0 16px;font-size:clamp(13px,3.4vw,16px);color:#dbe7ff}',
    '.plc-clock{position:relative;display:flex;justify-content:center;gap:clamp(6px,2vw,14px)}',
    '.plc-unit{flex:0 1 118px;min-width:0}',
    '.plc-flip{position:relative;border-radius:12px;background:linear-gradient(180deg,#2b2f3a 0%,#171a22 49%,#0c0e14 50%,#1d212c 100%);border:1px solid rgba(255,255,255,.16);box-shadow:0 8px 18px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,255,255,.22);padding:clamp(8px,2vw,14px) 2px}',
    '.plc-flip::after{content:"";position:absolute;left:0;right:0;top:50%;height:1px;background:rgba(0,0,0,.75);box-shadow:0 1px 0 rgba(255,255,255,.08)}',
    '.plc-num{display:block;font-size:clamp(34px,10vw,64px);line-height:1;font-weight:900;font-variant-numeric:tabular-nums;letter-spacing:1px;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.6)}',
    '.plc-num.plc-tick{animation:plcFlip .45s ease}',
    '@keyframes plcFlip{0%{transform:translateY(-38%) scaleY(.55);opacity:.25}100%{transform:none;opacity:1}}',
    '.plc-label{margin-top:8px;font-size:clamp(10px,2.8vw,13px);font-weight:800;letter-spacing:2px;text-transform:uppercase;color:#ffc740}',
    '.plc-foot{position:relative;margin:14px 0 0;font-size:13px;color:#b9cdf5}',
    '#pl-contagem-2027.plc-feliz .plc-title{font-size:clamp(34px,9vw,58px)}',
    '@media (prefers-reduced-motion:reduce){.plc-num.plc-tick{animation:none}}'
  ].join('');

  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  var sec = document.createElement('section');
  sec.id = 'pl-contagem-2027';
  sec.setAttribute('aria-labelledby', 'plc-title');
  sec.innerHTML =
    '<div class="plc-kicker">Réveillon no Portal LivreSom</div>' +
    '<h2 class="plc-title" id="plc-title">Contagem regressiva para <b>2027</b></h2>' +
    '<p class="plc-sub">Falta pouco para a virada do ano no sul de Santa Catarina</p>' +
    '<div class="plc-clock" role="timer" aria-label="Tempo restante para 1º de janeiro de 2027">' +
    ['Dias', 'Horas', 'Minutos', 'Segundos'].map(function (rotulo) {
      return '<div class="plc-unit"><div class="plc-flip"><span class="plc-num" data-plc="' + rotulo + '">00</span></div>' +
        '<div class="plc-label">' + rotulo + '</div></div>';
    }).join('') +
    '</div>' +
    '<p class="plc-foot">Até 1º de janeiro de 2027, à meia-noite</p>';

  function posicionar() {
    var grid = document.getElementById('news-grid');
    if (!grid) return false;
    var alpha = grid.querySelector('.card-fixado, .pl-alpha-editorial');
    var ref = alpha || grid.firstElementChild;
    if (!ref) { grid.appendChild(sec); return true; }
    if (ref.nextElementSibling !== sec) ref.after(sec);
    return true;
  }

  var nums = {};
  sec.querySelectorAll('[data-plc]').forEach(function (el) { nums[el.getAttribute('data-plc')] = el; });
  var clock = sec.querySelector('.plc-clock');
  var ultimoRotulo = '';

  function por(v) { return String(v).padStart(2, '0'); }
  function mostrar(rotulo, valor) {
    var el = nums[rotulo];
    if (el.textContent !== valor) {
      el.textContent = valor;
      el.classList.remove('plc-tick');
      void el.offsetWidth;
      el.classList.add('plc-tick');
    }
  }

  function atualizar() {
    var agora = Date.now();
    if (agora >= FIM) { sec.remove(); clearInterval(timer); return; }
    if (agora >= ALVO) {
      if (!sec.classList.contains('plc-feliz')) {
        sec.classList.add('plc-feliz');
        sec.querySelector('.plc-kicker').textContent = 'Chegou 2027';
        sec.querySelector('.plc-title').innerHTML = 'Feliz <b>2027!</b>';
        sec.querySelector('.plc-sub').textContent = 'Um ano novo de saúde, trabalho e boas notícias para toda a região da AMESC';
        clock.remove();
        sec.querySelector('.plc-foot').textContent = 'Portal LivreSom — o jornal do sul de Santa Catarina';
      }
      return;
    }
    var resta = Math.floor((ALVO - agora) / 1000);
    var d = Math.floor(resta / 86400);
    var h = Math.floor(resta % 86400 / 3600);
    var m = Math.floor(resta % 3600 / 60);
    var s = resta % 60;
    mostrar('Dias', por(d));
    mostrar('Horas', por(h));
    mostrar('Minutos', por(m));
    mostrar('Segundos', por(s));
    var rotulo = 'Faltam ' + d + ' dias, ' + h + ' horas e ' + m + ' minutos para 1º de janeiro de 2027';
    if (rotulo !== ultimoRotulo) { ultimoRotulo = rotulo; clock.setAttribute('aria-label', rotulo); }
  }

  posicionar();
  atualizar();
  var timer = setInterval(atualizar, 250);

  /* O feed é remontado pelo app.js: recoloca o módulo depois da Alpha. */
  var grid = document.getElementById('news-grid');
  if (grid && 'MutationObserver' in window) {
    var obs = new MutationObserver(function () {
      if (Date.now() >= FIM) { obs.disconnect(); return; }
      if (!sec.isConnected || (grid.querySelector('.card-fixado, .pl-alpha-editorial') &&
          grid.querySelector('.card-fixado, .pl-alpha-editorial').nextElementSibling !== sec)) {
        posicionar();
      }
    });
    obs.observe(grid, { childList: true });
  }
})();
