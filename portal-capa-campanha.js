/* Campanha editorial na capa principal. Não interage com o carrossel de anúncios,
 * com a conta nem com os módulos de publicação. Carregar via defer na home. */
(() => {
  'use strict';
  const loc = window.location;
  if (!['/', '/index.html'].includes(loc.pathname) || loc.hash ||
      typeof HTMLDialogElement === 'undefined' ||
      typeof HTMLDialogElement.prototype.showModal !== 'function' ||
      document.getElementById('lv-capa-campanha')) return;
  const params = new URLSearchParams(loc.search);
  if (['busca', 'categoria', 'cidade', 'city', 'dia'].some(key => params.has(key))) return;
  // Não apresentar outra caixa modal sobre um aviso ativo da capa.
  if (document.querySelector('dialog[open]')) return;
  // Uma exibição por hora neste navegador, inclusive após recarregar.
  // Sem armazenamento persistente, não arriscar reabrir a cada visita.
  const key = 'lv-capa-colunistas-visto-v2', hour = 60 * 60 * 1000;
  try {
    const last = Number(localStorage.getItem(key));
    if (last > 0 && Date.now() - last < hour) return;
  } catch (_) { return; }
  const dialog = document.createElement('dialog');
  dialog.id = 'lv-capa-campanha';
  dialog.setAttribute('aria-labelledby', 'lv-capa-campanha-chamada');
  // Conteúdo estático: nada é interpolado de um parâmetro, perfil ou catálogo.
  dialog.innerHTML = `
    <form class="lv-capa-campanha-fechar" method="dialog">
      <button type="submit" aria-label="Fechar anúncio de abertura" autofocus>×</button>
    </form>
    <a class="lv-capa-campanha-arte" href="/colunistas.html" aria-labelledby="lv-capa-campanha-chamada">
      <span class="lv-capa-campanha-selo">Publicidade</span>
      <div class="lv-capa-campanha-titulo">
        <span>PORTAL LIVRESOM</span>
        <strong id="lv-capa-campanha-chamada">Conheça nossos <em>colunistas</em></strong>
        <span>Opinião e análise da região</span>
      </div>
      <div class="lv-capa-campanha-retratos">
        <figure><img src="/images/capa-campanha/franco-sem-fundo.webp" width="496" height="620" alt="" decoding="async"><figcaption>Franco Vasconcellos</figcaption></figure>
        <figure><img src="/images/capa-campanha/maikon-sem-fundo.webp" width="620" height="620" alt="" decoding="async"><figcaption>Maikon Cristian</figcaption></figure>
        <figure><img src="/images/capa-campanha/jorge-sem-fundo.webp" width="496" height="620" alt="" decoding="async"><figcaption>Jorge Pimentel</figcaption></figure>
      </div>
    </a>`;
  document.body.appendChild(dialog);
  try {
    dialog.showModal();
    localStorage.setItem(key, String(Date.now()));
  } catch (_) { if (dialog.open) dialog.close(); dialog.remove(); return; }
  // O fundo do dialog retargeta o evento para o próprio dialog.
  // Exija que o gesto comece e termine fora; arrastar a partir da arte não fecha.
  const isBackdrop = event => {
    if (event.target !== dialog) return false;
    const {left, top, right, bottom} = dialog.getBoundingClientRect();
    return event.clientX < left || event.clientX >= right ||
           event.clientY < top || event.clientY >= bottom;
  };
  let pressedOutside = false;
  dialog.addEventListener('pointerdown', event => {
    pressedOutside = event.isPrimary && event.button === 0 && isBackdrop(event);
  });
  dialog.addEventListener('pointercancel', () => { pressedOutside = false; });
  dialog.addEventListener('click', event => {
    const dismiss = pressedOutside && isBackdrop(event);
    pressedOutside = false;
    if (!dismiss || !dialog.open) return;
    event.preventDefault();
    event.stopPropagation();
    dialog.close();
  });
  dialog.addEventListener('close', () => dialog.remove(), { once: true });
})();
