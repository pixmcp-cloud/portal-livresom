'use strict';
/* Portal LivreSom — service worker (PWA, 2026-12-12).
   Regra de ouro editorial: notícia velha NUNCA é servida como nova.
   - HTML, noticias.json, feed.xml e demais JSON: NETWORK-FIRST
     (rede primeiro; cache só como reserva offline).
   - Assets estáticos VERSIONADOS (?v=...): cache-first (a versão na URL
     garante que arquivo novo nunca é confundido com o antigo).
   - Restante: network-first com reserva de cache.
   - POST, outra origem, PHP e pedidos com Range (áudio/vídeo): fora do SW. */
var CACHE = 'portal-livresom-v20261219-capa1';
var PRE_CACHE = [
  '/',
  '/manifest.json',
  '/icon-192.png',
  '/icon-512.png',
  '/portal-leitor-compacto.js?v=4',
  '/portal-leitor-compacto.css?v=4',
  '/portal-extras.css?v=20261212-extras1',
  '/portal-extras.js?v=20261222-artigo-feedback2',
  '/portal-capa-editorial.css?v=20261219-capa1',
  '/portal-capa-campanha.css?v=20261219-capa1',
  '/portal-capa-editorial.js?v=20261219-capa1',
  '/portal-capa-campanha.js?v=20261219-capa1'
];

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE).then(function (cache) {
      return Promise.all(PRE_CACHE.map(function (url) {
        return cache.add(url).catch(function () { /* item ausente não trava a instalação */ });
      }));
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (nomes) {
      return Promise.all(nomes.map(function (nome) {
        return nome === CACHE ? null : caches.delete(nome);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

function guardarCopia(request, response) {
  if (response && response.ok) {
    var copia = response.clone();
    caches.open(CACHE).then(function (cache) { cache.put(request, copia); });
  }
  return response;
}

function networkFirst(request) {
  return fetch(request)
    .then(function (response) { return guardarCopia(request, response); })
    .catch(function () {
      return caches.match(request).then(function (cached) {
        if (cached) return cached;
        if (request.mode === 'navigate') return caches.match('/');
        throw new Error('offline e sem cache: ' + request.url);
      });
    });
}

function cacheFirst(request) {
  return caches.match(request).then(function (cached) {
    if (cached) return cached;
    return fetch(request).then(function (response) {
      return guardarCopia(request, response);
    });
  });
}

self.addEventListener('fetch', function (event) {
  var request = event.request;
  if (request.method !== 'GET') return;
  var url;
  try { url = new URL(request.url); } catch (e) { return; }
  if (url.origin !== self.location.origin) return;      /* fontes/CDN: rede direta */
  if (request.headers.has('range')) return;              /* áudio/vídeo: rede direta */
  if (/\.php$/i.test(url.pathname)) return;              /* APIs PHP: rede direta */

  var ehDocumento = request.mode === 'navigate' ||
    /\.(?:html?|json|xml|txt)$/i.test(url.pathname) ||
    url.pathname === '/';
  if (ehDocumento) { event.respondWith(networkFirst(new Request(request, {cache: 'no-cache'}))); return; }

  // LivreSom: revalidar assets compartilhados do menu e da conta, sem cache de versões antigas.
  if (['/portal-nav.js','/portal-nav.css','/portal-identidade.css','/portal-conta.js','/portal-recibos-aviso.js','/portal-metricas.js','/portal-perfil.js','/portal-identidade.js','/portal-extras.js','/app.js','/portal-capa-editorial.js','/portal-capa-campanha.js','/portal-capa-editorial.css','/portal-capa-campanha.css','/portal-destaque-coluna.js'].includes(url.pathname)) { event.respondWith(networkFirst(new Request(request, {cache: 'no-cache'}))); return; }

  if(url.pathname==='/leitor-noticias.js'){
    event.respondWith(networkFirst(new Request('/portal-leitor-compacto.js?v=4',{cache:'no-cache'})));return;
  }
  if(url.pathname==='/portal-leitor-compacto.js'){
    event.respondWith(networkFirst(new Request(request,{cache:'no-cache'})));return;
  }
  if (['/portal-comentarios-qa/mount.js','/portal-comentarios-qa/reaction-picker.js'].includes(url.pathname)) {
    event.respondWith(networkFirst(new Request(url.pathname+'?v=20261222-feedback2', {cache:'no-cache'})));return;
  }
  if(url.pathname==='/portal-comentarios-qa/thread.js'){
    event.respondWith(networkFirst(new Request(url.pathname+'?v=20261222-direto1',{cache:'no-cache'})));return;
  }
  var versionado = /[?&]v=/.test(url.search);
  var estatico = /\.(?:css|js|png|jpe?g|webp|gif|svg|ico|woff2?)$/i.test(url.pathname);
  if (estatico && versionado) { event.respondWith(cacheFirst(request)); return; }

  event.respondWith(networkFirst(request));
});
