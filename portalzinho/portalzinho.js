import {VoiceCapture} from './voice-capture.js';
import {sendVoiceDirect} from './voice-direct.js';
const banner=document.getElementById('pl-portalzinho'),dialog=document.getElementById('plz-dialog');
if(banner&&dialog){
const $=id=>document.getElementById(id);
const stage=$('plz-stage'),still=$('plz-still'),note=$('plz-model-note'),messages=$('plz-messages'),status=$('plz-status'),clock=$('plz-clock'),wave=$('plz-wave'),action=$('plz-action'),cancel=$('plz-cancel'),help=$('plz-help'),form=$('plz-form'),input=$('plz-question'),textSend=$('plz-text-send');
const ctx=wave.getContext('2d');let viewer=null,modelReady=false,loading=null,raf=0,request=0,abort=null,busy=false,pose='idle';
const base=new URL('./',import.meta.url);
function msg(text,user=false){const p=document.createElement('p');p.className='plz-msg'+(user?' plz-msg-user':'');p.textContent=text;messages.append(p);messages.scrollTop=messages.scrollHeight;return p}
function visual(next){pose=next;const recording=next==='gravando';stage.classList.toggle('plz-recording',recording);still.src=new URL(recording?'preview-v7-gravando.png':'preview-v7.png',base).href;
 if(modelReady){viewer.variantName=recording?'Gravando':null;viewer.animationName=next;viewer.play();}}
async function model(){if(loading)return loading;loading=(async()=>{try{const c=document.createElement('canvas'),gl=c.getContext('webgl2');if(!gl)throw new Error('WebGL2 indisponível');gl.getExtension('WEBGL_lose_context')?.loseContext();await import('./model-viewer.min.js');await customElements.whenDefined('model-viewer');customElements.get('model-viewer').meshoptDecoderLocation=new URL('./meshopt_decoder.js',base).href;
 viewer=document.createElement('model-viewer');viewer.setAttribute('alt','Portalzinho 3D articulado');viewer.setAttribute('camera-controls','');viewer.setAttribute('interaction-prompt','none');viewer.setAttribute('environment-image','neutral');viewer.setAttribute('shadow-intensity','.4');viewer.setAttribute('camera-orbit','0deg 75deg auto');viewer.setAttribute('field-of-view','31deg');viewer.hidden=true;
 const loaded=new Promise((ok,no)=>{viewer.addEventListener('load',ok,{once:true});viewer.addEventListener('error',no,{once:true})});stage.prepend(viewer);viewer.src=new URL('./portalzinho-oficial-v7.glb',base).href;let timeout;try{await Promise.race([loaded,new Promise((_,reject)=>{timeout=setTimeout(()=>reject(new Error('Tempo de carregamento')),25000)})])}finally{clearTimeout(timeout)}
 modelReady=true;viewer.hidden=false;still.hidden=true;note.textContent='3D real · arraste para girar';if(dialog.open)visual(pose);else viewer.pause();
 }catch{viewer?.remove();viewer=null;modelReady=false;still.hidden=false;note.textContent='Visual estático · 3D indisponível neste aparelho'}})();return loading}
function animate(){if(voice.state!=='recording'||!dialog.open)return;clock.textContent='00:'+String(Math.min(59,Math.floor((performance.now()-voice.startedAt)/1000))).padStart(2,'0');const w=wave.width,h=wave.height;ctx.clearRect(0,0,w,h);ctx.fillStyle='#d7193c';const a=voice.analyser;if(a){const data=new Uint8Array(a.fftSize);a.getByteTimeDomainData(data);const n=56,step=Math.floor(data.length/n);for(let i=0;i<n;i++){let s=0;for(let j=0;j<step;j++){const v=(data[i*step+j]-128)/128;s+=v*v}const z=Math.max(2,Math.min(h-5,Math.sqrt(s/step)*h*4));ctx.fillRect(i*w/n+2,(h-z)/2,w/n-4,z)}}
 if(modelReady&&viewer.model){const pulse=.08+.12*(1-Math.cos(performance.now()/300))/2;for(const mat of viewer.model.materials||[])if(mat.name?.includes('| Gravando'))try{mat.setEmissiveFactor([pulse,.005,.009])}catch{}}
 raf=requestAnimationFrame(animate)}
function controls(){action.disabled=busy||['permission','stopping'].includes(voice.state);textSend.disabled=busy||['permission','recording','stopping'].includes(voice.state)}
function render({state:s,blob,reason}){cancelAnimationFrame(raf);wave.hidden=s!=='recording';cancel.hidden=!['permission','recording','stopping'].includes(s);controls();
 if(s==='recording'){status.textContent='Gravando sua voz';action.textContent='■ Parar e enviar';help.textContent='Sua pergunta segue automaticamente ao parar, sem player. Limite de 60 segundos.';visual('gravando');raf=requestAnimationFrame(animate)}
 else if(s==='permission'){status.textContent='Autorize o microfone';action.textContent='Aguardando…';clock.textContent='00:00';help.textContent='O navegador solicita acesso ao microfone.';visual('ouvir')}
 else if(s==='stopping'){status.textContent='Finalizando…';action.textContent='Aguarde…';visual('pensar')}
 else if(s==='ready'){void dispatch(blob)}
 else if(s==='error'){status.textContent='Microfone desligado';action.textContent='🎙 Gravar novamente';help.textContent=reason;visual('reflexivo')}
 else {status.textContent='Microfone desligado';action.textContent='🎙 Gravar voz';clock.textContent='00:00';help.textContent='Fala comigo… eu sei 👀 Toque em 🎙 Gravar voz quando quiser falar, ou escreva sua pergunta.';if(!busy)visual('idle')}
}
const voice=new VoiceCapture({mediaDevices:navigator.mediaDevices,Recorder:window.MediaRecorder,AudioContext:window.AudioContext||window.webkitAudioContext,onState:render});
async function dispatch(audio){if(busy||!dialog.open)return;busy=true;controls();const id=++request;const signal=(abort=new AbortController()).signal;status.textContent='Processando sua pergunta';action.textContent='Aguarde…';visual('pensar');const sent=msg('🎙 Pergunta por voz',true);let result;try{result=await sendVoiceDirect(audio,{transport:window.PortalzinhoMuse?.sendVoice,signal})}catch{result={status:'error'}}
 if(id!==request||signal.aborted||!dialog.open)return;abort=null;busy=false;voice.cancel(false);controls();action.textContent='🎙 Gravar voz';clock.textContent='00:00';wave.hidden=true;cancel.hidden=true;
 if(result.status==='sent'){sent.textContent='🎙 Pergunta enviada';status.textContent='Pergunta enviada';help.textContent='Áudio encaminhado diretamente.';visual('apresentar');if(result.reply?.text)msg(result.reply.text)}
 else {sent.textContent='🎙 Pergunta não enviada';status.textContent=result.status==='not_connected'?'API ainda desconectada':'Falha no envio';help.textContent=result.status==='not_connected'?'Sua voz foi capturada, mas não transmitida. A Muse ainda vai conectar a API.':'Não consegui enviar. Tente novamente.';msg(help.textContent);visual('reflexivo')}
}
function open(){if(dialog.open)return;dialog.showModal();voice.cancel(false);status.textContent='Microfone desligado';action.textContent='🎙 Gravar voz';clock.textContent='00:00';wave.hidden=true;cancel.hidden=true;help.textContent='Fala comigo… eu sei 👀 Toque em 🎙 Gravar voz quando quiser falar, ou escreva sua pergunta.';visual('idle');controls();void model()}
banner.querySelectorAll('button').forEach(b=>b.addEventListener('click',open));
$('plz-close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('close',()=>{++request;abort?.abort();abort=null;busy=false;voice.cancel();cancelAnimationFrame(raf);viewer?.pause();controls()});
action.addEventListener('click',()=>{if(!busy){if(voice.state==='recording')voice.stop();else void voice.start()}});
cancel.addEventListener('click',()=>voice.cancel());
form.addEventListener('submit',async e=>{e.preventDefault();const q=input.value.trim();if(!q||busy||['permission','recording','stopping'].includes(voice.state))return;msg(q,true);input.value='';if(typeof window.PortalzinhoMuse?.sendText!=='function'){msg('A API da Muse ainda será conectada. Por enquanto, não posso consultar notícias por pergunta.');visual('reflexivo');return}
 busy=true;controls();const id=++request;const signal=(abort=new AbortController()).signal;visual('pensar');try{const r=await window.PortalzinhoMuse.sendText({text:q,signal});if(id!==request||signal.aborted||!dialog.open)return;if(r?.accepted!==true)throw Error('Sem confirmação');if(r.text)msg(r.text);visual('apresentar')}catch{if(id===request&&dialog.open&&!signal.aborted){msg('Não consegui consultar o Portal. Tente novamente.');visual('reflexivo')}}finally{if(id===request){busy=false;abort=null;controls()}}});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&['recording','permission','stopping'].includes(voice.state))voice.cancel()});
window.addEventListener('pagehide',()=>{abort?.abort();voice.cancel()});
}
