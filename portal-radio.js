/* Portal LivreSom — Rádio 100,7 persistente (ordem do Maikon, 14/12/2026 20:31)
   "a rádio não pode sair quando muda de página ela permanece até dar pausa..
    e toca em segundo plano e pausa se tocar qualquer outro áudio"
   - Trocar de página dentro do Portal NÃO para a rádio: com a rádio tocando,
     a navegação interna troca o conteúdo sem recarregar o player (PJAX).
   - Se a página recarregar mesmo assim, a rádio retoma sozinha (fallback).
   - Segundo plano: MediaSession (título, capa e controles na tela de bloqueio).
   - Qualquer outro áudio do site pausa a rádio; play na rádio pausa os outros.
   Com a rádio desligada, a navegação é a normal do navegador (risco zero). */
(() => {
'use strict';
if (window.PortalRadio) return;

const STREAM = 'https://cast2.youngtech.radio.br:8320/radio';
const FLAG = 'pl-radio-on';
const audio = document.createElement('audio');
audio.id = 'pl-radio-audio';
audio.preload = 'none';
audio.setAttribute('aria-label', 'Rádio Som Maior 100,7 FM');
document.documentElement.appendChild(audio);

let state = 'idle'; // idle | loading | playing | paused | error
let wantOn = false; // intenção do visitante: só pausa quando ele der pausa
let retries = 0, retryTimer = null, loadTimer = null;
let navigating = false;

const store = {
  get() { try { return sessionStorage.getItem(FLAG) === '1'; } catch { return false; } },
  set(on) { try { on ? sessionStorage.setItem(FLAG, '1') : sessionStorage.removeItem(FLAG); } catch {} }
};

/* ---------- mini-player (controle em qualquer página) ---------- */
const style = document.createElement('style');
style.id = 'pl-radio-style';
style.textContent = `
#pl-radio-mini{position:fixed;left:12px;bottom:calc(92px + env(safe-area-inset-bottom));z-index:9998;
 display:none;align-items:center;gap:10px;max-width:calc(100vw - 24px);padding:8px 10px 8px 8px;
 border-radius:999px;color:#fff;background:linear-gradient(100deg,#0a1f3d,#123a6e 60%,#8f0d1d 135%);
 box-shadow:0 10px 28px rgba(0,0,0,.45);font-family:inherit;cursor:grab;touch-action:none;
 -webkit-user-select:none;user-select:none;-webkit-user-drag:none;-webkit-tap-highlight-color:transparent}
#pl-radio-mini.pl-dragging{cursor:grabbing;opacity:.94;box-shadow:0 16px 38px rgba(0,0,0,.55)}
#pl-radio-mini .pl-rm-grip{flex:none;font-size:15px;line-height:1;opacity:.65;letter-spacing:-2px;padding-left:2px}
#pl-radio-mini.pl-on{display:flex}
#pl-radio-mini .pl-rm-btn{flex:none;width:44px;height:44px;border:0;border-radius:50%;cursor:pointer;
 background:radial-gradient(circle at 38% 30%,#2e7cc4,#155a9e 55%,#0a3568);color:#fff;
 display:flex;align-items:center;justify-content:center;box-shadow:inset 0 0 0 2px rgba(160,215,255,.4)}
#pl-radio-mini .pl-rm-btn:focus-visible{outline:3px solid #f5c542;outline-offset:2px}
#pl-radio-mini .pl-rm-bars{display:none;gap:5px}
#pl-radio-mini .pl-rm-bars i{width:7px;height:22px;border-radius:999px;
 background:linear-gradient(180deg,#b6ff9e,#4fe83a 40%,#18b80c);box-shadow:0 0 10px rgba(80,255,70,.8)}
#pl-radio-mini[data-state="playing"] .pl-rm-bars,#pl-radio-mini[data-state="loading"] .pl-rm-bars{display:flex}
#pl-radio-mini[data-state="playing"] .pl-rm-play,#pl-radio-mini[data-state="loading"] .pl-rm-play{display:none}
#pl-radio-mini[data-state="loading"] .pl-rm-bars{animation:pl-rm-pulse 1s ease-in-out infinite}
#pl-radio-mini .pl-rm-play{font-size:19px;line-height:1;margin-left:3px}
@keyframes pl-rm-pulse{0%,100%{opacity:.45}50%{opacity:1}}
#pl-radio-mini .pl-rm-txt{min-width:0;line-height:1.15}
#pl-radio-mini .pl-rm-nome{display:block;font-size:14px;font-weight:900;white-space:nowrap}
#pl-radio-mini .pl-rm-status{display:block;font-size:11px;opacity:.85;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#pl-radio-mini .pl-rm-x{flex:none;width:32px;height:32px;border:0;border-radius:50%;cursor:pointer;
 background:rgba(255,255,255,.14);color:#fff;font-size:15px;line-height:1}
#pl-radio-mini.pl-attn{animation:pl-rm-attn 1.2s ease-in-out infinite}
@keyframes pl-rm-attn{0%,100%{box-shadow:0 10px 28px rgba(0,0,0,.45)}50%{box-shadow:0 0 0 5px rgba(245,197,66,.55),0 10px 28px rgba(0,0,0,.45)}}
#pl-radio-progress{position:fixed;top:0;left:0;height:3px;width:0;z-index:9999;opacity:0;
 background:linear-gradient(90deg,#f5c542,#c8102e);transition:width .35s ease,opacity .3s}
@media (prefers-reduced-motion:reduce){#pl-radio-mini.pl-attn,#pl-radio-mini[data-state="loading"] .pl-rm-bars{animation:none}}`;
document.head.appendChild(style);

const mini = document.createElement('div');
mini.id = 'pl-radio-mini';
mini.setAttribute('role', 'region');
mini.setAttribute('aria-label', 'Rádio Som Maior 100,7 FM');
mini.title = 'Arraste para mover';
mini.innerHTML =
  '<span class="pl-rm-grip" aria-hidden="true">⠿</span>' +
  '<button type="button" class="pl-rm-btn" aria-label="Pausar Som Maior 100,7 FM">' +
  '<span class="pl-rm-play" aria-hidden="true">▶</span>' +
  '<span class="pl-rm-bars" aria-hidden="true"><i></i><i></i></span></button>' +
  '<span class="pl-rm-txt"><span class="pl-rm-nome">📻 Som Maior 100,7 FM</span>' +
  '<span class="pl-rm-status" role="status">Tocando agora</span></span>' +
  '<button type="button" class="pl-rm-x" aria-label="Desligar a rádio">✕</button>';
document.documentElement.appendChild(mini);
const miniBtn = mini.querySelector('.pl-rm-btn');
const miniStatus = mini.querySelector('.pl-rm-status');
miniBtn.addEventListener('click', () => toggle());
mini.querySelector('.pl-rm-x').addEventListener('click', () => stop());

/* ---------- arrastar o mini-player (ordem do Maikon, 14/12/2026 20:50) ----------
   Mouse e dedo; posição lembrada entre páginas e visitas (localStorage,
   em proporção da tela); sempre dentro da tela; clique nos controles só
   vale sem arrastar (limiar de movimento suprime o clique após arrasto). */
const POS_KEY = 'pl-radio-pos';
function clampPos(x, y) {
  const r = mini.getBoundingClientRect();
  const m = 8;
  return {
    x: Math.min(Math.max(x, m), Math.max(m, innerWidth - r.width - m)),
    y: Math.min(Math.max(y, m), Math.max(m, innerHeight - r.height - m))
  };
}
function placeAt(x, y) {
  const p = clampPos(x, y);
  mini.style.left = p.x + 'px';
  mini.style.top = p.y + 'px';
  mini.style.bottom = 'auto';
  return p;
}
function savePos() {
  const r = mini.getBoundingClientRect();
  try {
    localStorage.setItem(POS_KEY, JSON.stringify({
      x: r.left, y: r.top, w: innerWidth, h: innerHeight
    }));
  } catch {}
}
function restorePos() {
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(POS_KEY) || 'null'); } catch {}
  if (!saved || typeof saved.x !== 'number' || typeof saved.y !== 'number') return;
  placeAt(saved.x * innerWidth / (saved.w || innerWidth),
          saved.y * innerHeight / (saved.h || innerHeight));
}
let drag = null, suppressClick = false;
mini.addEventListener('dragstart', e => e.preventDefault());
mini.addEventListener('pointerdown', e => {
  if (e.button !== undefined && e.button !== 0) return;
  if (!e.target.closest('button')) e.preventDefault(); // sem seleção/arrasto nativo
  const r = mini.getBoundingClientRect();
  drag = { id: e.pointerId, startX: e.clientX, startY: e.clientY,
           origX: r.left, origY: r.top, moved: false };
});
document.addEventListener('pointermove', e => {
  if (!drag || e.pointerId !== drag.id) return;
  const dx = e.clientX - drag.startX, dy = e.clientY - drag.startY;
  if (!drag.moved && Math.hypot(dx, dy) < 7) return; // clique normal nos controles
  if (!drag.moved) {
    drag.moved = true;
    mini.classList.add('pl-dragging');
  }
  e.preventDefault();
  placeAt(drag.origX + dx, drag.origY + dy);
});
function endDrag(e) {
  if (!drag || e.pointerId !== drag.id) return;
  if (drag.moved) {
    suppressClick = true;
    setTimeout(() => { suppressClick = false; }, 350);
    savePos();
  }
  mini.classList.remove('pl-dragging');
  drag = null;
}
document.addEventListener('pointerup', endDrag);
document.addEventListener('pointercancel', endDrag);
mini.addEventListener('click', e => {
  if (suppressClick) { e.preventDefault(); e.stopPropagation(); suppressClick = false; }
}, true);
window.addEventListener('resize', () => {
  if (mini.style.top) { const r = mini.getBoundingClientRect(); placeAt(r.left, r.top); }
});

const progress = document.createElement('div');
progress.id = 'pl-radio-progress';
document.documentElement.appendChild(progress);

/* ---------- sincronização visual (banner da home + mini-player) ---------- */
function syncUI(message) {
  const bannerBtn = document.getElementById('pl-radio-play');
  if (bannerBtn) {
    bannerBtn.dataset.state = state === 'paused' || state === 'error' ? 'idle' : state;
    bannerBtn.setAttribute('aria-pressed', String(state === 'playing'));
    bannerBtn.setAttribute('aria-label',
      state === 'playing' || state === 'loading' ? 'Parar Som Maior 100,7 FM' : 'Ouvir Som Maior 100,7 FM');
    const span = bannerBtn.querySelector('span');
    if (span) span.textContent = state === 'playing' ? 'Ⅱ' : state === 'loading' ? '…' : '▶';
  }
  const feedback = document.getElementById('pl-radio-feedback');
  if (feedback && message !== undefined) { feedback.textContent = message; feedback.hidden = !message; }
  const fallback = document.getElementById('pl-radio-fallback');
  if (fallback) fallback.hidden = state !== 'error';

  mini.dataset.state = state;
  mini.classList.toggle('pl-on', state !== 'idle');
  if (state !== 'idle' && !mini.style.top) restorePos(); // posição lembrada
  miniBtn.setAttribute('aria-label',
    state === 'playing' || state === 'loading' ? 'Pausar Som Maior 100,7 FM' : 'Ouvir Som Maior 100,7 FM');
  miniStatus.textContent =
    state === 'playing' ? 'Tocando agora · continua nas páginas' :
    state === 'loading' ? 'Conectando…' :
    state === 'paused' ? 'Pausada — toque para continuar' :
    state === 'error' ? 'Sinal indisponível — toque para tentar' : '';
  if ('mediaSession' in navigator && window.PortalMediaOwner !== 'portal-home-news') {
    navigator.mediaSession.playbackState =
      state === 'playing' ? 'playing' : state === 'idle' ? 'none' : 'paused';
  }
}

/* ---------- MediaSession: segundo plano / tela de bloqueio ---------- */
function setupMediaSession() {
  if (!('mediaSession' in navigator)) return;
  window.PortalMediaOwner = 'portal-radio';
  try {
    navigator.mediaSession.metadata = new MediaMetadata({
      title: 'Som Maior 100,7 FM — ao vivo',
      artist: 'Portal LivreSom · Web Rádio',
      album: 'O jornal do sul de Santa Catarina',
      artwork: [
        { src: '/images/banner-web-radio-oficial-maikon-20261214-800.webp', sizes: '800x248', type: 'image/webp' },
        { src: '/logo-quadrado.webp', sizes: '512x512', type: 'image/webp' }
      ]
    });
    navigator.mediaSession.setActionHandler('play', () => play());
    navigator.mediaSession.setActionHandler('pause', () => pause());
    navigator.mediaSession.setActionHandler('stop', () => stop());
  } catch {}
}

/* ---------- núcleo ---------- */
function pauseOthers() {
  document.querySelectorAll('audio,video').forEach(el => {
    if (el !== audio && !el.paused) { try { el.pause(); } catch {} }
  });
  try { if (window.speechSynthesis?.speaking) speechSynthesis.cancel(); } catch {}
}

function play() {
  wantOn = true; store.set(true); retries = 0;
  pauseOthers();
  setupMediaSession(); // Retoma os controles da tela bloqueada ao voltar da fila de notícias.
  try { navigator.mediaSession?.setActionHandler('nexttrack',null); } catch {}
  state = 'loading'; syncUI('Conectando à Som Maior 100,7 FM…');
  clearTimeout(loadTimer);
  loadTimer = setTimeout(() => { if (state === 'loading') reconnect(); }, 20000);
  if (!audio.src) audio.src = STREAM;
  audio.play().catch(err => {
    if (err && err.name === 'NotAllowedError') {
      // Retomada automática barrada pelo navegador: um toque continua.
      state = 'paused'; syncUI('');
      mini.classList.add('pl-attn');
      miniStatus.textContent = 'Toque para continuar ouvindo';
    } else reconnect();
  });
}

function pause() { // pausa do visitante (banner, mini-player ou tela de bloqueio)
  wantOn = false; store.set(false);
  clearTimeout(retryTimer); clearTimeout(loadTimer);
  audio.pause();
  state = 'paused'; syncUI('');
  mini.classList.remove('pl-attn');
}

function stop() { // desligar de vez: some o mini-player
  wantOn = false; store.set(false);
  clearTimeout(retryTimer); clearTimeout(loadTimer);
  audio.pause(); audio.removeAttribute('src'); audio.load();
  state = 'idle'; syncUI('');
  mini.classList.remove('pl-attn');
}

function toggle() {
  mini.classList.remove('pl-attn');
  if (state === 'playing' || state === 'loading') pause();
  else play();
}

function reconnect() {
  if (!wantOn) return;
  clearTimeout(loadTimer);
  if (retries >= 5) {
    state = 'error'; syncUI('Sinal indisponível. Tente novamente ou acesse a emissora.');
    return;
  }
  retries++;
  state = 'loading'; syncUI('Reconectando à Som Maior…');
  clearTimeout(retryTimer);
  retryTimer = setTimeout(() => {
    if (!wantOn) return;
    audio.src = STREAM; audio.load();
    audio.play().catch(() => reconnect());
    loadTimer = setTimeout(() => { if (state === 'loading') reconnect(); }, 20000);
  }, [2000, 4000, 8000, 15000, 30000][retries - 1]);
}

audio.addEventListener('playing', () => {
  clearTimeout(loadTimer); retries = 0;
  state = 'playing'; syncUI('Você está ouvindo Som Maior 100,7 FM · Criciúma');
});
audio.addEventListener('waiting', () => {
  if (wantOn && state === 'playing') { state = 'loading'; syncUI('Reconectando à Som Maior…'); }
});
audio.addEventListener('error', () => { if (wantOn) reconnect(); });
audio.addEventListener('ended', () => { if (wantOn) reconnect(); });

/* Qualquer outro áudio do site pausa a rádio (matéria, horóscopo, Ouvir tudo…) */
document.addEventListener('play', e => {
  if (e.target === audio) return;
  if (e.target instanceof HTMLMediaElement && (state === 'playing' || state === 'loading')) {
    wantOn = false; store.set(false);
    clearTimeout(retryTimer); clearTimeout(loadTimer);
    audio.pause();
    state = 'paused'; syncUI('');
  }
}, true);

/* Botão do banner da home (delegação: sobrevive à troca de página) */
document.addEventListener('click', e => {
  if (e.target.closest && e.target.closest('#pl-radio-play')) toggle();
});

/* ---------- navegação interna sem parar a rádio (PJAX) ---------- */
function internalURL(a) {
  if (!a || a.target === '_blank' || a.hasAttribute('download')) return null;
  let u;
  try { u = new URL(a.href, location.href); } catch { return null; }
  if (u.origin !== location.origin) return null;
  if (!/^https?:$/.test(u.protocol)) return null;
  if (/\.(xml|pdf|json|mp3|mp4|jpg|jpeg|png|webp|gif|svg|ico|txt|zip)$/i.test(u.pathname)) return null;
  if (/\.php$/i.test(u.pathname)) return null;
  if (u.pathname === location.pathname) return null; // filtros/âncoras da própria página: fluxo normal
  return u;
}

function headKey(el) {
  if (el.tagName === 'LINK') return 'link:' + el.getAttribute('href');
  if (el.tagName === 'STYLE') return 'style:' + el.textContent.length + ':' + el.textContent.slice(0, 80);
  return null;
}

async function runScripts(doc) {
  const scripts = [...doc.querySelectorAll('script')];
  for (const old of scripts) {
    const src = old.getAttribute('src');
    if (src && /portal-radio\.js/.test(src)) continue; // já estamos rodando
    const s = document.createElement('script');
    for (const attr of old.attributes) if (attr.name !== 'src') s.setAttribute(attr.name, attr.value);
    if (src) {
      s.src = new URL(src, location.href).href;
      s.async = false;
      await new Promise(resolve => {
        const done = () => resolve();
        s.addEventListener('load', done, { once: true });
        s.addEventListener('error', done, { once: true });
        setTimeout(done, 8000);
        document.body.appendChild(s);
      });
    } else if (old.textContent.trim()) {
      s.textContent = old.textContent;
      document.body.appendChild(s);
    }
  }
}

async function pjax(url, push = true, scrollY = 0) {
  if (navigating) return;
  navigating = true;
  progress.style.opacity = '1'; progress.style.width = '55%';
  try {
    const res = await fetch(url.href, { headers: { 'Accept': 'text/html' }, credentials: 'same-origin' });
    if (!res.ok || !/text\/html/.test(res.headers.get('content-type') || '')) throw new Error('pjax');
    const html = await res.text();
    const doc = new DOMParser().parseFromString(html, 'text/html');
    if (!doc.body || !doc.title) throw new Error('pjax');

    // Cabeçalho: troca estilos da página, preserva o estilo da rádio.
    const wanted = new Map();
    doc.head.querySelectorAll('link[rel="stylesheet"],style').forEach(el => wanted.set(headKey(el), el));
    document.head.querySelectorAll('link[rel="stylesheet"],style').forEach(el => {
      if (el.id === 'pl-radio-style') return;
      if (!wanted.has(headKey(el))) el.remove(); else wanted.delete(headKey(el));
    });
    wanted.forEach(el => document.head.appendChild(document.importNode(el, true)));
    // Meta descrição/OG acompanham a página nova.
    document.head.querySelectorAll('meta[name="description"],meta[property^="og:"],meta[name="portal:audio"],link[rel="canonical"]')
      .forEach(el => el.remove());
    doc.head.querySelectorAll('meta[name="description"],meta[property^="og:"],meta[name="portal:audio"],link[rel="canonical"]')
      .forEach(el => document.head.appendChild(document.importNode(el, true)));

    // Corpo: troca o conteúdo; áudio e mini-player vivem fora do body e sobrevivem.
    document.title = doc.title;
    document.body.className = doc.body.className;
    document.body.innerHTML = doc.body.innerHTML;

    if (push) history.pushState({ plPjax: true, scrollY: 0 }, '', url.href);
    await runScripts(doc);
    document.dispatchEvent(new Event('DOMContentLoaded'));
    syncUI(state === 'playing' ? 'Você está ouvindo Som Maior 100,7 FM · Criciúma' : undefined);

    const anchor = url.hash && document.querySelector(url.hash);
    if (anchor) anchor.scrollIntoView();
    else window.scrollTo(0, scrollY || 0);
    progress.style.width = '100%';
  } catch {
    location.href = url.href; // fallback: navegação normal + retomada automática
    return;
  } finally {
    navigating = false;
    setTimeout(() => { progress.style.opacity = '0'; progress.style.width = '0'; }, 350);
  }
}

document.addEventListener('click', e => {
  if (state !== 'playing' && state !== 'loading') return; // rádio desligada: navegação normal
  if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const a = e.target.closest && e.target.closest('a[href]');
  const url = internalURL(a);
  if (!url) return;
  e.preventDefault();
  history.replaceState({ plPjax: true, scrollY: window.scrollY }, '', location.href);
  pjax(url);
});

document.addEventListener('submit', e => {
  if (state !== 'playing' && state !== 'loading') return;
  const form = e.target;
  if (!(form instanceof HTMLFormElement) || (form.method || 'get').toLowerCase() !== 'get') return;
  const url = new URL(form.action || location.href, location.href);
  if (url.origin !== location.origin || url.pathname === location.pathname) return;
  e.preventDefault();
  new FormData(form).forEach((v, k) => url.searchParams.set(k, v));
  pjax(url);
});

window.addEventListener('popstate', e => {
  if (e.state && e.state.plPjax) pjax(new URL(location.href), false, e.state.scrollY || 0);
});

/* ---------- partida ---------- */
if(window.PortalMediaOwner!=='portal-home-news')setupMediaSession();
syncUI('');
if (store.get()) play(); // recarregou a página com a rádio ligada: retoma sozinha

window.PortalRadio = { play, pause, stop, toggle, get state() { return state; } };
})();
