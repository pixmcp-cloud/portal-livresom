/** Local microphone lifecycle. No network or storage. The UI must initiate start. */
export class VoiceCapture {
  constructor({mediaDevices, Recorder, AudioContext, onState=()=>{}, maxMs=60000}) {
    Object.assign(this,{mediaDevices,Recorder,AudioContext,onState,maxMs});
    this.state='idle';this.generation=0;this.stream=null;this.recorder=null;this.context=null;this.analyser=null;this.blob=null;this.startedAt=0;this.timer=0;
  }
  stateTo(state,extra={}){this.state=state;this.onState({state,blob:this.blob,...extra})}
  release(){clearTimeout(this.timer);this.timer=0;this.stream?.getTracks().forEach(t=>t.stop());this.stream=null;const c=this.context;this.context=null;this.analyser=null;if(c)try{Promise.resolve(c.close()).catch(()=>{})}catch{}}
  async start(){
    if(['permission','recording','stopping'].includes(this.state))return false;
    this.cancel(false);this.blob=null;const gen=++this.generation;
    if(!this.mediaDevices?.getUserMedia||!this.Recorder){this.stateTo('error',{reason:'Microfone/gravação indisponível neste navegador. Digite sua pergunta.'});return false}
    this.stateTo('permission');
    try{
      const stream=await this.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true},video:false});
      if(gen!==this.generation){stream.getTracks().forEach(t=>t.stop());return false}
      this.stream=stream;
      if(this.AudioContext){try{const ctx=new this.AudioContext();this.context=ctx;this.analyser=ctx.createAnalyser();this.analyser.fftSize=1024;ctx.createMediaStreamSource(stream).connect(this.analyser);if(ctx.state==='suspended')ctx.resume().catch(()=>{});}catch{this.analyser=null;}}
      const choices=['audio/webm;codecs=opus','audio/mp4','audio/ogg;codecs=opus'];
      const mime=choices.find(x=>this.Recorder.isTypeSupported?.(x));
      const rec=mime?new this.Recorder(stream,{mimeType:mime}):new this.Recorder(stream);
      this.recorder=rec;const parts=[];
      rec.ondataavailable=e=>{if(gen===this.generation&&e.data?.size)parts.push(e.data)};
      rec.onerror=()=>{if(gen===this.generation){this.cancel(false);this.stateTo('error',{reason:'A gravação falhou. Tente novamente ou digite.'})}};
      rec.onstop=()=>{if(gen!==this.generation)return;this.release();this.recorder=null;this.blob=new Blob(parts,{type:rec.mimeType||mime||'audio/webm'});if(!this.blob.size){this.blob=null;this.stateTo('error',{reason:'Nenhum áudio foi capturado.'})}else this.stateTo('ready')};
      stream.getAudioTracks?.().forEach(track=>track.addEventListener?.('ended',()=>{if(gen===this.generation&&this.state==='recording')this.stop()}));
      rec.start(250);this.startedAt=performance.now();this.stateTo('recording');this.timer=setTimeout(()=>this.stop(),this.maxMs);return true;
    }catch(e){if(gen!==this.generation)return false;this.release();this.recorder=null;this.stateTo('error',{reason:e?.name==='NotAllowedError'?'Permissão do microfone negada. Você pode autorizar e tentar de novo, ou digitar.':'Não consegui acessar o microfone. Você pode digitar a pergunta.'});return false}
  }
  stop(){if(this.state!=='recording'||!this.recorder)return false;this.stateTo('stopping');clearTimeout(this.timer);this.timer=0;try{if(this.recorder.state!=='inactive')this.recorder.stop();else{this.release();this.stateTo('error',{reason:'Gravação interrompida.'})}}catch{this.release();this.stateTo('error',{reason:'Não foi possível concluir a gravação.'})}return true}
  cancel(notify=true){++this.generation;const r=this.recorder;this.recorder=null;if(r&&r.state!=='inactive')try{r.stop()}catch{}this.release();this.blob=null;if(notify)this.stateTo('idle');else this.state='idle';}
}
