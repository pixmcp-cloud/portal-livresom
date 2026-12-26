// Adaptador da Muse — contrato docs/PORTALZINHO-INTEGRACAO-VOZ.md
// Sem chaves no frontend: tudo passa pelo proxy /portalzinho-api.php.
(function () {
  async function postText(text, signal) {
    const r = await fetch('/portalzinho-api.php', {
      method: 'POST', signal,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });
    const d = await r.json().catch(() => null);
    if (!d || d.accepted !== true) throw new Error('Sem confirmação do servidor');
    return { accepted: true, text: d.text || '' };
  }
  async function postVoice({ audio, mimeType, signal }) {
    const fd = new FormData();
    const ext = (mimeType || '').includes('mp4') ? 'mp4' : (mimeType || '').includes('ogg') ? 'ogg' : 'webm';
    fd.append('audio', audio, 'pergunta.' + ext);
    const r = await fetch('/portalzinho-api.php', { method: 'POST', signal, body: fd });
    const d = await r.json().catch(() => null);
    if (!d || d.accepted !== true) return { accepted: false };
    return { accepted: true, text: d.text || '' };
  }
  window.PortalzinhoMuse = { sendText: ({ text, signal }) => postText(text, signal), sendVoice: postVoice };
})();
