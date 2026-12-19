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
  // Uma atualização explícita da capa pode mostrar a campanha novamente.
  const navigation = window.performance?.getEntriesByType?.('navigation')?.[0];
  const reloading = navigation ? navigation.type === 'reload' : window.performance?.navigation?.type === 1;
  const key = 'lv-capa-colunistas-dia-v1';
  let today;
  try {
    const dateParts = new Intl.DateTimeFormat('pt-BR', {
      timeZone: 'America/Sao_Paulo', year: 'numeric', month: '2-digit', day: '2-digit'
    }).formatToParts(new Date());
    today = ['year', 'month', 'day']
      .map(type => dateParts.find(part => part.type === type).value).join('-');
    if (!reloading && localStorage.getItem(key) === today) return;
  } catch (_) { if (!reloading) return; } // Sem persistência, só no recarregamento explícito.
  const dialog = document.createElement('dialog');
  dialog.id = 'lv-capa-campanha';
  dialog.setAttribute('aria-labelledby', 'lv-capa-campanha-chamada');
  // Conteúdo estático: nada é interpolado de um parâmetro, perfil ou catálogo.
  dialog.innerHTML = `
    <div class="lv-capa-campanha-topo">
      <p tabindex="-1" autofocus>Publicidade</p>
      <form method="dialog"><button type="submit" aria-label="Fechar anúncio de abertura">×</button></form>
    </div>
    <a class="lv-capa-campanha-arte" href="/colunistas.html" aria-labelledby="lv-capa-campanha-chamada">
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
      <span class="lv-capa-campanha-cta">Ver colunistas <span aria-hidden="true">›</span></span>
    </a>`;
  document.body.appendChild(dialog);
  try { localStorage.setItem(key, today); } catch (_) { if (!reloading) { dialog.remove(); return; } }
  try { dialog.showModal(); } catch (_) { dialog.remove(); return; }
  dialog.addEventListener('close', () => dialog.remove(), { once: true });
})();
