// Adaptador da Muse — contrato docs/PORTALZINHO-INTEGRACAO-VOZ.md
// O servidor valida a sessão existente e CSRF; não há chave de API no frontend.
(function () {
  // Contexto da conversa: última pergunta/resposta vai junto pra continuação
  // ("e em Sombrio?") herdar o assunto e trocar só a cidade/tempo.
  let lastContext=null,stylePreference=null;
  function resetContext(){lastContext=null;stylePreference=null}
  async function decode(r) {
    const d=await r.json().catch(()=>null);
    if(!r.ok||!d){const e=new Error(d?.text||'Sem confirmação do servidor');e.status=r.status;e.data=d;throw e}
    return d;
  }
  async function history({signal}={}) {
    return decode(await fetch('/portalzinho-api.php?action=history',{credentials:'same-origin',cache:'no-store',signal}));
  }
  async function postText({text,signal,csrf,responseMode}) {
    const r=await fetch('/portalzinho-api.php',{
      method:'POST',signal,credentials:'same-origin',cache:'no-store',
      headers:{'Content-Type':'application/json','X-LS-CSRF':csrf||''},
      body:JSON.stringify({text,responseMode,context:lastContext,stylePreference})
    });
    const d=await decode(r);if(d.accepted!==true)throw Error('Sem confirmação do servidor');if(['more','less','none'].includes(d.stylePreference))stylePreference=d.stylePreference;
    else if(!['beleza','nao_posso_fazer'].includes(d.fixedPhrase))lastContext={question:text,answer:d.text||''};return d;
  }
  async function postVoice({audio,mimeType,signal,csrf,responseMode}) {
    const fd=new FormData();
    const ext=(mimeType||'').includes('mp4')?'mp4':(mimeType||'').includes('ogg')?'ogg':'webm';
    fd.append('audio',audio,'pergunta.'+ext);
    fd.append('responseMode',responseMode||'auto');
    const r=await fetch('/portalzinho-api.php',{method:'POST',signal,credentials:'same-origin',cache:'no-store',headers:{'X-LS-CSRF':csrf||''},body:fd});
    const d=await decode(r);if(d.accepted!==true)throw Error('Sem confirmação do servidor');lastContext={question:'',answer:d.text||''};return d;
  }
  window.PortalzinhoMuse={history,sendText:postText,sendVoice:postVoice,resetContext};
})();
