// Adaptador da Muse — contrato docs/PORTALZINHO-INTEGRACAO-VOZ.md
// O servidor valida a sessão existente e CSRF; não há chave de API no frontend.
(function () {
  // Contexto da conversa: última pergunta/resposta vai junto pra continuação
  // ("e em Sombrio?") herdar o assunto e trocar só a cidade/tempo.
  let turns=[],stylePreference=null,epoch=0;
  function resetContext(){turns=[];stylePreference=null;epoch++}
  function restoreContext(rows){epoch++;const valid=(Array.isArray(rows)?rows:[]).filter(r=>typeof r?.question==='string'&&typeof r?.response==='string').slice(-5);turns=valid.map(r=>({question:r.question.slice(0,300),answer:r.response.slice(0,600)}));}
  function context(){return turns.length?{...turns[turns.length-1],turns:turns.slice(-5)}:null}
  function remember(question,answer,at){if(at!==epoch||!question||!answer)return;turns.push({question,answer});turns=turns.slice(-5)}
  async function decode(r) {
    const d=await r.json().catch(()=>null);
    if(!r.ok||!d){const e=new Error(d?.text||'Sem confirmação do servidor');e.status=r.status;e.data=d;throw e}
    return d;
  }
  async function history({signal}={}) {
    return decode(await fetch('/portalzinho-api.php?action=history',{credentials:'same-origin',cache:'no-store',signal}));
  }
  async function postText({text,signal,csrf,responseMode}) {
    const at=epoch;const r=await fetch('/portalzinho-api.php',{
      method:'POST',signal,credentials:'same-origin',cache:'no-store',
      headers:{'Content-Type':'application/json','X-LS-CSRF':csrf||''},
      body:JSON.stringify({text,responseMode,context:context(),stylePreference})
    });
    const d=await decode(r);if(d.accepted!==true)throw Error('Sem confirmação do servidor');if(at===epoch&&['more','less','none'].includes(d.stylePreference))stylePreference=d.stylePreference;
    remember(text,d.text,at);return d;
  }
  function voiceError(text){const e=Error(text);e.status=422;e.data={accepted:false,text,code:'voice_failed'};return e}
  async function wav16(audio,signal){
    if(signal?.aborted)throw new DOMException('Cancelado','AbortError');
    const Offline=window.OfflineAudioContext||window.webkitOfflineAudioContext;
    if(!Offline)throw voiceError('Seu navegador não conseguiu converter o áudio. Escreva sua pergunta.');
    if(!(audio instanceof Blob)||!audio.size||audio.size>4*1024*1024)throw voiceError('Áudio inválido ou muito grande. Tente novamente.');
    let decoded;
    try{
      const decoder=new Offline(1,16000,16000);
      decoded=await decoder.decodeAudioData(await audio.arrayBuffer());
      if(decoded.sampleRate!==16000){
        if(decoded.duration>61)throw Error('Áudio muito longo');
        const len=Math.max(1,Math.round(decoded.duration*16000));
        const render=new Offline(decoded.numberOfChannels,len,16000),source=render.createBufferSource();
        source.buffer=decoded;source.connect(render.destination);source.start();
        decoded=await render.startRendering();
      }
    }catch(e){throw voiceError('Não consegui converter esse áudio. Tente novamente ou escreva sua pergunta.')}
    if(signal?.aborted)throw new DOMException('Cancelado','AbortError');
    const n=decoded.length;
    if(decoded.sampleRate!==16000||!n||n>61*16000||!decoded.numberOfChannels||44+n*2>4*1024*1024)throw voiceError('Áudio inválido ou muito grande. Tente novamente.');
    const buffer=new ArrayBuffer(44+n*2),v=new DataView(buffer);
    const put=(offset,t)=>{for(let i=0;i<t.length;i++)v.setUint8(offset+i,t.charCodeAt(i))};
    put(0,'RIFF');v.setUint32(4,36+n*2,true);put(8,'WAVE');put(12,'fmt ');v.setUint32(16,16,true);
    v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,16000,true);v.setUint32(28,32000,true);
    v.setUint16(32,2,true);v.setUint16(34,16,true);put(36,'data');v.setUint32(40,n*2,true);
    const channels=Array.from({length:decoded.numberOfChannels},(_,i)=>decoded.getChannelData(i));
    for(let i=0;i<n;i++){
      let sum=0;for(const channel of channels)sum+=channel[i];
      const f=Math.max(-1,Math.min(1,sum/channels.length));
      v.setInt16(44+2*i,f<0?Math.round(f*32768):Math.round(f*32767),true);
    }
    return new Blob([buffer],{type:'audio/wav'});
  }
  async function postVoice({audio,mimeType,signal,csrf,responseMode}) {
    const at=epoch;
    const wav=await wav16(audio,signal);
    if(signal?.aborted)throw new DOMException('Cancelado','AbortError');
    const fd=new FormData();
    fd.append('audio',wav,'pergunta.wav');
    fd.append('responseMode',responseMode||'auto');
    if(stylePreference)fd.append('stylePreference',stylePreference);
    if(context())fd.append('context',JSON.stringify(context()));
    const r=await fetch('/portalzinho-api.php',{method:'POST',signal,credentials:'same-origin',cache:'no-store',headers:{'X-LS-CSRF':csrf||''},body:fd});
    const d=await decode(r);
    if(d.accepted!==true||typeof d.transcript!=='string'||!d.transcript.trim()||typeof d.text!=='string'||!d.text.trim()){
      const e=voiceError('O servidor não confirmou uma transcrição. Tente escrever sua pergunta.');e.data={...e.data,daily_count:d?.daily_count,daily_limit:d?.daily_limit};throw e
    }
    if(at===epoch&&['more','less','none'].includes(d.stylePreference))stylePreference=d.stylePreference;
    remember(d.transcript,d.text,at);return d;
  }
  window.PortalzinhoMuse={history,sendText:postText,sendVoice:postVoice,resetContext,restoreContext};
})();


