import {VoiceCapture} from './voice-capture.js';
import {sendVoiceDirect} from './voice-direct.js';
import {classifyNetwork} from './network-mode.js';
const banner=document.getElementById('pl-portalzinho'),dialog=document.getElementById('plz-dialog');
if(banner&&dialog){
const $=id=>document.getElementById(id);
const stage=$('plz-stage'),still=$('plz-still'),note=$('plz-model-note'),messages=$('plz-messages'),status=$('plz-status'),clock=$('plz-clock'),wave=$('plz-wave'),action=$('plz-action'),cancel=$('plz-cancel'),help=$('plz-help'),form=$('plz-form'),input=$('plz-question'),textSend=$('plz-text-send');
const ctx=wave.getContext('2d');let viewer=null,modelReady=false,loading=null,raf=0,request=0,abort=null,busy=false,pose='idle';
const base=new URL('./',import.meta.url);
function msg(text,user=false){const p=document.createElement('p');p.className='plz-msg'+(user?' plz-msg-user':'');p.textContent=text;messages.append(p);messages.scrollTop=messages.scrollHeight;return p}
const account=$('plz-account'),accountText=$('plz-account-text'),login=$('plz-login'),logout=$('plz-logout'),logoutCsrf=$('plz-logout-csrf');
const loginMessage='Pra conversar comigo, faça o login aqui!';
const quotaMessage='Hoje você esgotou seu limite de perguntas. Volte amanhã! Tchau!';
const instagramMessage='E aí, já seguiu o Portal LivreSom no Instagram? Segue lá, vai, dá uma moral!';
let repliesThisSession=0,promoShown=false,quotaAnnounced=false;
function announceQuota(){if(auth.state==='signedin'&&auth.count>=auth.limit&&!quotaAnnounced){quotaAnnounced=true;msg(quotaMessage)}}
function afterReply(r){repliesThisSession++;announceQuota();if(r?.accepted===true&&r.allowPromo===true&&repliesThisSession>=4&&!promoShown&&allowed()&&navigator.onLine!==false&&!['permission','recording','stopping'].includes(voice.state)){promoShown=true;msg(instagramMessage)}}
let auth={state:'loading',csrf:null,name:null,count:0,limit:10},authSerial=0;
const voiceUnavailable='O reconhecimento de voz está temporariamente indisponível. Você pode escrever sua pergunta.';
function allowed(){return auth.state==='signedin'&&auth.count<auth.limit}
function voiceAllowed(){return allowed()&&auth.voiceAvailable===true}
function clearConversation(){messages.replaceChildren();msg('Oi… você chegou até mim 👀 Pode perguntar qualquer coisa da região que eu sei — por voz ou escrevendo.')}
function authView(){
 account.dataset.state=auth.state;
 login.hidden=auth.state!=='guest';logout.hidden=auth.state!=='signedin';logoutCsrf.value=auth.csrf||'';
 accountText.textContent=auth.state==='signedin'?(auth.name?'👤 '+auth.name+' · ':'')+'Hoje: '+auth.count+' de '+auth.limit+' perguntas.':auth.state==='guest'?loginMessage:auth.state==='loading'?'Conferindo sua conta…':'Não consegui conferir sua conta. Feche e abra para tentar novamente.';
 if(auth.state==='signedin'&&!allowed())help.textContent=quotaMessage;
 else if(auth.state==='signedin'&&!auth.voiceAvailable)help.textContent=voiceUnavailable;
 controls();
}
function setAuth(data){
 if(auth.csrf&&auth.csrf!==data.csrf){window.PortalzinhoMuse?.resetContext?.();clearConversation();repliesThisSession=0;promoShown=false;quotaAnnounced=false}
 auth={state:'signedin',csrf:data.csrf,name:typeof data.name==='string'&&data.name?data.name:null,count:Number(data.daily_count)||0,limit:Number(data.daily_limit)||10,voiceAvailable:data.voice_available===true};
 authView();checkConnection();if(!busy)announceQuota();
}
async function syncAuth(reset=false){
 const serial=++authSerial;
 if(reset){auth={state:'loading',csrf:null,count:0,limit:10};authView()}
 try{
  const data=await window.PortalzinhoMuse.history();
  if(!dialog.open||serial!==authSerial)return;
  if(data.logged_in!==true||typeof data.csrf!=='string'||!data.csrf)throw Error('Sessão indisponível');
  setAuth(data);
 }catch(e){
  if(!dialog.open||serial!==authSerial)return;
  const old=auth.state;
  auth={state:e?.status===401?'guest':'error',csrf:null,count:0,limit:10};
  if(old==='signedin'){window.PortalzinhoMuse?.resetContext?.();clearConversation();}authView();
 }
}
function applyQuota(data){if(Number.isFinite(Number(data?.daily_count))){auth.count=Number(data.daily_count);auth.limit=Number(data.daily_limit)||auth.limit;authView()}}
function handleAuthFailure(e){
 if(e?.status===401||e?.status===403){auth={state:e.status===401?'guest':'error',csrf:null,count:0,limit:10};window.PortalzinhoMuse?.resetContext?.();clearConversation();authView();return true}
 if(e?.status===429){applyQuota(e.data);announceQuota();visual('reflexivo');return true}
 return false
}

const connection=navigator.connection||navigator.mozConnection||navigator.webkitConnection;
const slowNotice='Percebi que sua conexão está bem lenta. Vou te responder só em texto por enquanto.';
let responseMode='auto',noticePending=false,noticeAnnounced=false,noticeSpeech=null,slowTransferUntil=0;
dialog.dataset.responseMode='auto';
function setResponseMode(mode){
 if(responseMode===mode)return;
 responseMode=mode;dialog.dataset.responseMode=mode;
 window.dispatchEvent(new CustomEvent('portalzinho:response-mode',{detail:{mode,reason:mode==='text'?'slow_connection':'connection_recovered'}}));
}
function stopNoticeSpeech(){
 if(!noticeSpeech)return;
 try{window.speechSynthesis?.cancel()}catch{}
 noticeSpeech=null;
}
function announceSlow(){
 if(!dialog.open||auth.state!=='signedin'||!noticePending||noticeAnnounced||['permission','recording','stopping'].includes(voice.state))return;
 noticePending=false;noticeAnnounced=true;msg(slowNotice);
 if(typeof window.SpeechSynthesisUtterance==='function'&&window.speechSynthesis){
  try{const u=new SpeechSynthesisUtterance(slowNotice);u.lang='pt-BR';u.rate=1;const v=window.speechSynthesis.getVoices().find(v=>v.lang.toLowerCase()==='pt-br'&&v.localService);if(v)u.voice=v;noticeSpeech=u;u.onend=u.onerror=()=>{if(noticeSpeech===u)noticeSpeech=null};window.speechSynthesis.speak(u)}catch{noticeSpeech=null}
 }
}
function checkConnection(transfer=null,changed=false){
 if(!dialog.open)return;
 const status=classifyNetwork(connection,{online:navigator.onLine,transfer});
 if(status==='offline')return; // offline is not slow; no promise of answering without internet.
 if(transfer&&status==='slow')slowTransferUntil=performance.now()+30000;
 if(status==='slow'){
  setResponseMode('text');if(!noticeAnnounced)noticePending=true;announceSlow();
 }else if(status==='fast'&&(changed||performance.now()>slowTransferUntil)){
  setResponseMode('auto');noticePending=false;noticeAnnounced=false;
 }
}
connection?.addEventListener?.('change',()=>checkConnection(null,true));
window.addEventListener('online',()=>checkConnection(null,true));
function visual(next){pose=next;const recording=next==='gravando';stage.classList.toggle('plz-recording',recording);still.src=new URL(recording?'preview-v8b-escuta-gravando.webp':'preview-v8b-transparente.webp',base).href;
 if(modelReady){viewer.variantName=recording?'Gravando':null;viewer.animationName=next;viewer.play();}}
async function model(){
 if(modelReady)return;
 if(loading)return loading;
 note.textContent='Carregando 3D…';note.classList.remove('plz-retry');note.removeAttribute('role');note.removeAttribute('tabindex');
 loading=(async()=>{try{
  if(typeof WebGL2RenderingContext==='undefined')throw new Error('WebGL2 não disponível');
  const probe=document.createElement('canvas');const gl=probe.getContext('webgl2',{failIfMajorPerformanceCaveat:false});if(!gl)throw new Error('WebGL2 não disponível');gl.getExtension('WEBGL_lose_context')?.loseContext();
  await import('./model-viewer.min.js');await customElements.whenDefined('model-viewer');
  const MV=customElements.get('model-viewer');MV.meshoptDecoderLocation=new URL('./meshopt_decoder.js',base).href;
  viewer=document.createElement('model-viewer');viewer.setAttribute('alt','Portalzinho 3D articulado');viewer.setAttribute('camera-controls','');viewer.setAttribute('interaction-prompt','none');viewer.setAttribute('environment-image','neutral');viewer.setAttribute('shadow-intensity','0');viewer.setAttribute('camera-orbit','0deg 75deg 140%');viewer.setAttribute('min-camera-orbit','auto 65deg 140%');viewer.setAttribute('max-camera-orbit','auto 105deg 180%');viewer.setAttribute('camera-target','auto auto auto');viewer.setAttribute('field-of-view','40deg');viewer.setAttribute('min-field-of-view','40deg');viewer.setAttribute('max-field-of-view','40deg');viewer.setAttribute('disable-zoom','');viewer.setAttribute('disable-pan','');viewer.setAttribute('disable-tap','');
  // A lazy viewer set to display:none cannot become visible to start loading. Give it
  // dimensions immediately and request eager loading; preserve the transparent fallback
  // above it until the actual GLB fires load.
  viewer.setAttribute('loading','eager');viewer.setAttribute('reveal','auto');viewer.classList.add('plz-loading');viewer.style.visibility='visible';
  let timeout;const loaded=new Promise((ok,no)=>{viewer.addEventListener('load',ok,{once:true});viewer.addEventListener('error',e=>no(new Error(e.detail?.type||'Falha na malha 3D')),{once:true})});
  stage.prepend(viewer);viewer.src=new URL('./portalzinho-oficial-v8b.glb',base).href;
  try{await Promise.race([loaded,new Promise((_,reject)=>{timeout=setTimeout(()=>reject(new Error('Tempo de carregamento')),35000)})])}finally{clearTimeout(timeout)}
  await viewer.updateComplete;viewer.jumpCameraToGoal();modelReady=true;checkConnection(performance.getEntriesByName(viewer.src).at(-1)||null);viewer.classList.remove('plz-loading');still.hidden=true;note.textContent='3D real · arraste para girar';if(dialog.open)visual(pose);else viewer.pause();
 }catch(error){console.warn('[Portalzinho] Carregamento 3D:',error?.message||error);viewer?.remove();viewer=null;modelReady=false;still.hidden=false;note.textContent='Prévia estática · tentar 3D novamente';note.classList.add('plz-retry');note.setAttribute('role','button');note.setAttribute('tabindex','0')}
 finally{loading=null}})();return loading
}
note.addEventListener('click',()=>{if(!modelReady&&!loading)void model()});
note.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&!modelReady&&!loading){e.preventDefault();void model()}});
function animate(){if(voice.state!=='recording'||!dialog.open)return;clock.textContent='00:'+String(Math.min(59,Math.floor((performance.now()-voice.startedAt)/1000))).padStart(2,'0');const w=wave.width,h=wave.height;ctx.clearRect(0,0,w,h);ctx.fillStyle='#d7193c';const a=voice.analyser;if(a){const data=new Uint8Array(a.fftSize);a.getByteTimeDomainData(data);const n=56,step=Math.floor(data.length/n);for(let i=0;i<n;i++){let s=0;for(let j=0;j<step;j++){const v=(data[i*step+j]-128)/128;s+=v*v}const z=Math.max(2,Math.min(h-5,Math.sqrt(s/step)*h*4));ctx.fillRect(i*w/n+2,(h-z)/2,w/n-4,z)}}
 if(modelReady&&viewer.model){const pulse=.08+.12*(1-Math.cos(performance.now()/300))/2;for(const mat of viewer.model.materials||[])if(mat.name?.includes('| Gravando'))try{mat.setEmissiveFactor([pulse,.005,.009])}catch{}}
 raf=requestAnimationFrame(animate)}
function setAction(label,recording=false){action.dataset.recording=recording?'true':'false';action.setAttribute('aria-label',label);action.title=label;$('plz-action-label').textContent=label.toLowerCase()}
function controls(){action.disabled=!voiceAllowed()||busy||voice.state==='stopping';textSend.disabled=!allowed()||busy||['permission','recording','stopping'].includes(voice.state);input.disabled=!allowed()}
let hapticTimer=0;
function stopHaptics(){if(hapticTimer){clearInterval(hapticTimer);hapticTimer=0;try{navigator.vibrate?.(0)}catch{}}}
function startHaptics(){stopHaptics();if(typeof navigator.vibrate!=='function'||(window.matchMedia?.('(prefers-reduced-motion: reduce)').matches))return;const pulse=()=>{if(voice.state==='recording'&&dialog.open&&held!==null)try{navigator.vibrate([16,360,16,360,16])}catch{}};pulse();hapticTimer=setInterval(pulse,1200)}
function render({state:s,blob,reason}){cancelAnimationFrame(raf);if(s!=='recording')stopHaptics();wave.hidden=s!=='recording';cancel.hidden=!['permission','recording','stopping'].includes(s);controls();
 if(s==='recording'){status.textContent='Gravando sua voz';setAction('Solte para enviar',true);help.textContent='Solte o botão para enviar automaticamente. Limite de 60 segundos.';visual('gravando');startHaptics();raf=requestAnimationFrame(animate)}
 else if(s==='permission'){status.textContent='Autorize o microfone';setAction('Aguardando…');clock.textContent='00:00';help.textContent='Autorize o microfone e depois mantenha o botão pressionado para gravar.';visual('ouvir')}
 else if(s==='stopping'){status.textContent='Finalizando…';setAction('Aguarde…');visual('pensar')}
 else if(s==='ready'){void dispatch(blob)}
 else if(s==='error'){status.textContent='Microfone desligado';setAction('Gravar novamente');help.textContent=reason;visual('reflexivo')}
 else {status.textContent='Microfone desligado';setAction('Gravar voz');clock.textContent='00:00';help.textContent='Segure o botão para falar. Solte para enviar, ou escreva sua pergunta.';if(!busy)visual('idle')}
}
const voice=new VoiceCapture({mediaDevices:navigator.mediaDevices,Recorder:window.MediaRecorder,AudioContext:window.AudioContext||window.webkitAudioContext,onState:render});
async function dispatch(audio){if(busy||!dialog.open||!voiceAllowed())return;checkConnection();announceSlow();busy=true;controls();const id=++request;const signal=(abort=new AbortController()).signal;status.textContent='Processando sua pergunta';setAction('Aguarde…');visual('pensar');const sent=msg('🎙 Transcrevendo sua pergunta…',true);let result;try{result=await sendVoiceDirect(audio,{transport:typeof window.PortalzinhoMuse?.sendVoice==='function'?req=>window.PortalzinhoMuse.sendVoice({...req,responseMode,csrf:auth.csrf}):undefined,signal})}catch(e){result={status:'error',error:e}}
 if(id!==request||signal.aborted||!dialog.open)return;abort=null;busy=false;voice.cancel(false);controls();setAction('Gravar voz');clock.textContent='00:00';wave.hidden=true;cancel.hidden=true;
 if(result.status==='sent'&&typeof result.reply?.transcript==='string'&&result.reply.transcript.trim()&&typeof result.reply?.text==='string'&&result.reply.text.trim()){
  applyQuota(result.reply);void syncAuth();sent.textContent='🎙 '+result.reply.transcript;status.textContent='Pergunta por voz transcrita';help.textContent='Pergunta transcrita e respondida.';visual('apresentar');msg(result.reply.text);authView();afterReply(result.reply)
 }else{
  if(result.error?.status===429){sent.textContent='🎙 Pergunta não concluída';status.textContent='Limite diário atingido';if(handleAuthFailure(result.error))return}
  if(handleAuthFailure(result.error))return;
  const d=result.error?.data;
  if(d?.voice_available===false)auth.voiceAvailable=false;
  applyQuota(d);sent.textContent='🎙 Pergunta não transcrita';status.textContent='Pergunta não concluída';
  const honest=d?.code==='voice_failed'&&typeof d.text==='string'?d.text:'Não consegui confirmar uma transcrição. Tente novamente ou escreva sua pergunta.';
  help.textContent=honest;msg(honest);visual('reflexivo');controls();void syncAuth();
 }
}
function open(){if(dialog.open)return;window.PortalzinhoMuse?.resetContext?.();repliesThisSession=0;promoShown=false;quotaAnnounced=false;dialog.showModal();clearConversation();void syncAuth(true);if(modelReady&&viewer){viewer.cameraOrbit='0deg 75deg 140%';viewer.cameraTarget='auto auto auto';viewer.jumpCameraToGoal()}voice.cancel(false);status.textContent='Microfone desligado';setAction('Gravar voz');clock.textContent='00:00';wave.hidden=true;cancel.hidden=true;help.textContent='Segure o botão para falar. Solte para enviar, ou escreva sua pergunta.';visual('idle');controls();checkConnection();void model()}
banner.querySelectorAll('button').forEach(b=>b.addEventListener('click',open));
$('plz-close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('close',()=>{window.PortalzinhoMuse?.resetContext?.();++authSerial;auth={state:'loading',csrf:null,count:0,limit:10};clearConversation();input.value='';stopNoticeSpeech();held=null;++request;abort?.abort();abort=null;busy=false;voice.cancel();cancelAnimationFrame(raf);viewer?.pause();controls()});
let held=null,lastPointerEnd=0;
function beginHold(id){
 if(!dialog.open||!voiceAllowed()||busy||held!==null||['permission','recording','stopping'].includes(voice.state))return false;
 held=id;stopNoticeSpeech();void voice.start();return true
}
function endHold(id,send=true){
 if(held!==id)return;held=null;stopHaptics();
 if(voice.state==='recording'){if(send)voice.stop();else voice.cancel()}
 else if(voice.state==='permission'){voice.cancel();help.textContent='Depois de autorizar, mantenha o botão pressionado de novo para gravar.'}
}
action.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'&&e.button!==0)return;e.preventDefault();const id='p'+e.pointerId;if(beginHold(id)){try{action.setPointerCapture(e.pointerId)}catch{}}});
action.addEventListener('pointerup',e=>{e.preventDefault();lastPointerEnd=performance.now();endHold('p'+e.pointerId,true)});
action.addEventListener('pointercancel',e=>endHold('p'+e.pointerId,false));
window.addEventListener('pointerup',e=>{if(held==='p'+e.pointerId){lastPointerEnd=performance.now();endHold(held,true)}});
window.addEventListener('pointercancel',e=>endHold('p'+e.pointerId,false));
action.addEventListener('lostpointercapture',e=>endHold('p'+e.pointerId,false));
action.addEventListener('contextmenu',e=>e.preventDefault());
action.addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();if(!e.repeat)beginHold('k'+e.key)}});
action.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();endHold('k'+e.key,true)}});
action.addEventListener('blur',()=>{if(held?.startsWith('k'))endHold(held,false)});
// Virtual clicks (screen reader controls) provide an accessible start/stop alternative.
action.addEventListener('click',e=>{if(!voiceAllowed()||e.detail!==0||held!==null||busy||performance.now()-lastPointerEnd<700)return;if(voice.state==='recording'){voice.stop();return}if(voice.state==='idle'||voice.state==='error'){stopNoticeSpeech();void voice.start()}});
cancel.addEventListener('click',()=>{held=null;voice.cancel()});
form.addEventListener('submit',async e=>{e.preventDefault();const q=input.value.trim();if(!q||!allowed()||busy||['permission','recording','stopping'].includes(voice.state))return;msg(q,true);input.value='';if(typeof window.PortalzinhoMuse?.sendText!=='function'){msg('A API da Muse ainda será conectada. Por enquanto, não posso consultar notícias por pergunta.');visual('reflexivo');return}
 checkConnection();busy=true;controls();const id=++request;const signal=(abort=new AbortController()).signal;visual('pensar');try{const r=await window.PortalzinhoMuse.sendText({text:q,signal,responseMode,csrf:auth.csrf});if(id!==request||signal.aborted||!dialog.open)return;if(r?.accepted!==true)throw Error('Sem confirmação');if(r.text)msg(r.text);applyQuota(r);afterReply(r);void syncAuth();visual('apresentar')}catch(e){if(id===request&&dialog.open&&!signal.aborted&&!handleAuthFailure(e)){msg('Não consegui consultar o Portal. Tente novamente.');visual('reflexivo')}}finally{if(id===request){busy=false;abort=null;controls()}}});
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(['recording','permission','stopping'].includes(voice.state)){held=null;voice.cancel()}if(dialog.open&&!busy){window.PortalzinhoMuse?.resetContext?.();++authSerial;auth={state:'loading',csrf:null,count:0,limit:10};clearConversation();authView()}}else if(dialog.open&&!busy){void syncAuth(true)}});
window.addEventListener('pagehide',()=>{window.PortalzinhoMuse?.resetContext?.();++authSerial;auth={state:'loading',csrf:null,count:0,limit:10};clearConversation();stopNoticeSpeech();held=null;abort?.abort();voice.cancel()});

// Piscada natural (ordem do Maikon, 26/12/2026): intervalos variando entre 3, 4 e 5
// segundos, sem repetir o mesmo intervalo em sequência. No banner (imagem estática)
// troca rápida para a variante de olhos fechados; no painel usa o morph "piscando"
// do GLB oficial (os clips não piscam: peso zerado nos 8 estados). Não interfere em
// aceno, giro nem estados; respeita prefers-reduced-motion e pausa com a aba oculta.
const reducedMotion=window.matchMedia?.('(prefers-reduced-motion: reduce)');
const bannerImg=banner.querySelector('.plz-art img');
const bannerOpen=bannerImg?.getAttribute('src');
const bannerBlink=new URL('./capa-piscando.webp',base).href;
if(bannerImg){const pre=new Image();pre.src=bannerBlink}
let blinkBag=[],blinkTimer=0,bannerVisible=true,morphMeshes=null,morphViewer=null,lastBlinkDelay=0;
function nextBlinkDelay(){
 if(!blinkBag.length){blinkBag=[3000,4000,5000];for(let i=blinkBag.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[blinkBag[i],blinkBag[j]]=[blinkBag[j],blinkBag[i]]}
  if(blinkBag[blinkBag.length-1]===lastBlinkDelay)[blinkBag[0],blinkBag[blinkBag.length-1]]=[blinkBag[blinkBag.length-1],blinkBag[0]]}
 lastBlinkDelay=blinkBag.pop();return lastBlinkDelay;
}
function findMorphMeshes(){
 if(morphViewer===viewer&&morphMeshes?.length)return morphMeshes;
 morphViewer=viewer;morphMeshes=[];
 if(!viewer)return morphMeshes;
 const seen=new Set(),stack=[];
 const push=v=>{if(v&&typeof v==='object'&&!seen.has(v)){seen.add(v);stack.push(v)}};
 for(const sym of Object.getOwnPropertySymbols(viewer)){try{push(viewer[sym])}catch{}}
 try{push(viewer.model)}catch{}
 let guard=0;
 while(stack.length&&guard++<6000){
  const o=stack.pop();
  if(o.morphTargetDictionary&&'piscando' in o.morphTargetDictionary&&Array.isArray(o.morphTargetInfluences)){morphMeshes.push(o);continue}
  if(Array.isArray(o.children))for(const c of o.children)push(c);
  for(const k of ['scene','model','_model','pivot','gltf','root'])try{push(o[k])}catch{}
 }
 return morphMeshes;
}
function blink3d(){
 const meshes=findMorphMeshes();if(!meshes.length)return;
 const start=performance.now(),dur=200;
 const apply=()=>{
  const t=(performance.now()-start)/dur;
  const v=t>=1?0:Math.sin(Math.PI*t);
  for(const m of meshes)m.morphTargetInfluences[m.morphTargetDictionary.piscando]=v;
  if(t>=1)clearInterval(iv);
 };
 const iv=setInterval(apply,16);apply();
}
function doBlink(){
 if(document.hidden||reducedMotion?.matches)return;
 if(dialog.open){if(modelReady)blink3d()}
 else if(bannerVisible&&bannerImg&&bannerOpen){
  bannerImg.src=bannerBlink;
  setTimeout(()=>{if(!dialog.open)bannerImg.src=bannerOpen},140);
 }
}
function scheduleBlink(){clearTimeout(blinkTimer);blinkTimer=setTimeout(()=>{doBlink();scheduleBlink()},nextBlinkDelay())}
if('IntersectionObserver' in window)new IntersectionObserver(es=>{bannerVisible=es[0].isIntersecting}).observe(banner);
scheduleBlink();
}
