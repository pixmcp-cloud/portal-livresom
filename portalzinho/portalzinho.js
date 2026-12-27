/** Browser SpeechRecognition push-to-talk. Never records, stores, or uploads an audio Blob to the Portal. */
class BrowserSpeechCapture {
 constructor({Recognition,onState=()=>{},onPreview=()=>{},maxMs=60000,finalMs=4500}={}){
  Object.assign(this,{Recognition,onState,onPreview,maxMs,finalMs});
  this.supported=typeof Recognition==='function';this.state='idle';this.recording=null;this.generation=0;this.startedAt=0;this.timer=0;this.finishTimer=0;this.speechDetected=false;this.localAvailable=false;this.localChecked=false;this.finalText='';this.preview='';this.ended=false;
 }
 async checkLocal(){
  if(this.localChecked||!this.supported)return this.localAvailable;this.localChecked=true;
  try{
   if(typeof this.Recognition.available==='function'){
    const result=await this.Recognition.available({langs:['pt-BR'],processLocally:true,quality:'dictation'});
    this.localAvailable=result==='available';
   }
  }catch{this.localAvailable=false}
  // Never auto-download a language pack. A browser may provide recognition via its own online service.
  return this.localAvailable;
 }
 stateTo(state,extra={}){this.state=state;this.onState({state,...extra})}
 clearTimers(){clearTimeout(this.timer);clearTimeout(this.finishTimer);this.timer=0;this.finishTimer=0}
 cancel(notify=true){
  ++this.generation;this.clearTimers();const r=this.recording;this.recording=null;
  this.speechDetected=false;this.finalText='';this.preview='';this.ended=false;
  if(r)try{r.abort()}catch{}
  if(notify)this.stateTo('idle');else this.state='idle';
 }
 fail(reason){
  this.cancel(false);this.stateTo('error',{reason});
 }
 start(){
  if(!this.supported){this.fail('Este navegador não oferece reconhecimento de voz. Digite sua pergunta.');return false}
  if(['permission','recording','stopping'].includes(this.state))return false;
  this.cancel(false);const gen=++this.generation;
  let r;try{r=new this.Recognition()}catch{this.fail('Não consegui iniciar o reconhecimento de voz. Digite sua pergunta.');return false}
  this.recording=r;r.lang='pt-BR';r.continuous=true;r.interimResults=true;r.maxAlternatives=1;
  if(this.localAvailable&&'processLocally' in r)try{r.processLocally=true}catch{}
  const current=()=>gen===this.generation&&this.recording===r;
  r.onstart=()=>{if(!current()||this.state!=='permission')return;clearTimeout(this.timer);this.startedAt=performance.now();this.stateTo('recording');this.timer=setTimeout(()=>this.stop(),this.maxMs)};
  r.onspeechstart=()=>{if(current())this.speechDetected=true};
  r.onspeechend=()=>{if(current())this.speechDetected=false};
  r.onsoundend=()=>{if(current())this.speechDetected=false};
  r.onresult=e=>{
   if(!current()||!['recording','stopping'].includes(this.state))return;
   const final=[],interim=[];for(let i=0;i<e.results.length;i++){
    const entry=e.results[i],t=String(entry?.[0]?.transcript??'').trim();
    if(t)(entry.isFinal?final:interim).push(t);
   }
   this.finalText=final.join(' ').trim();this.preview=[...final,...interim].join(' ').trim();
   this.onPreview(this.preview);
  };
  r.onerror=e=>{
   if(!current())return;
   const reasons={'not-allowed':'Autorize o microfone nas configurações do navegador e tente novamente.','service-not-allowed':'O reconhecimento de voz não está disponível neste navegador. Digite sua pergunta.','audio-capture':'Não consegui acessar seu microfone. Confira as permissões.','network':'O serviço de reconhecimento do navegador está sem conexão. Escreva sua pergunta.','no-speech':'Não consegui ouvir uma pergunta. Segure o botão e fale novamente.','language-not-supported':'O navegador não conseguiu reconhecer português brasileiro. Digite sua pergunta.'};
   this.fail(reasons[e.error]||'Não consegui reconhecer sua voz. Escreva ou tente novamente.');
  };
  r.onend=()=>{
   if(!current())return;this.ended=true;this.speechDetected=false;
   if(this.state==='permission'){this.fail('O navegador encerrou o reconhecimento. Tente novamente.');return}
   // Some Android browsers end recognition on silence, even while the button remains held.
   // Never deliver a question before explicit release (or the disclosed time limit).
   if(this.state==='stopping')this.finish();
   else if(this.state==='recording')this.onPreview(this.preview);
  };
  this.stateTo('permission');
  this.timer=setTimeout(()=>{if(current()&&this.state==='permission')this.fail('O reconhecimento não iniciou. Confira a permissão do microfone e tente novamente.')},15000);
  try{r.start();return true}catch{this.fail('Não consegui iniciar o reconhecimento de voz. Digite sua pergunta.');return false}
 }
 stop(){
  if(this.state!=='recording')return false;
  const r=this.recording;clearTimeout(this.timer);this.timer=0;this.speechDetected=false;this.stateTo('stopping');
  if(this.ended){this.finish();return true}
  this.finishTimer=setTimeout(()=>this.fail('O navegador demorou a concluir a transcrição. Tente novamente ou escreva.'),this.finalMs);
  try{r.stop();return true}catch{this.fail('Não consegui finalizar a transcrição. Escreva sua pergunta.');return false}
 }
 finish(){
  if(this.state!=='stopping')return;
  const t=this.finalText.replace(/\s+/g,' ').trim();
  this.cancel(false);
  if(!t||!/[\p{L}\p{N}]/u.test(t)){this.stateTo('error',{reason:'Não consegui confirmar o texto falado. Tente novamente ou escreva.'});return}
  if(t.length>300){this.stateTo('error',{reason:'Sua pergunta é longa demais. Tente uma frase de até 300 caracteres.'});return}
  this.stateTo('ready',{text:t});
 }
}
import {classifyNetwork} from './network-mode.js';
const banner=document.getElementById('pl-portalzinho'),dialog=document.getElementById('plz-dialog');
if(banner&&dialog){
const $=id=>document.getElementById(id);
const stage=$('plz-stage'),still=$('plz-still'),note=$('plz-model-note'),messages=$('plz-messages'),status=$('plz-status'),clock=$('plz-clock'),wave=$('plz-wave'),action=$('plz-action'),cancel=$('plz-cancel'),help=$('plz-help'),form=$('plz-form'),input=$('plz-question'),textSend=$('plz-text-send');
const ctx=wave.getContext('2d');let viewer=null,modelReady=false,loading=null,raf=0,request=0,abort=null,busy=false,pose='idle';
const base=new URL('./',import.meta.url);
function appendFormattedText(root,text){
 const inline=(target,line)=>{for(const part of line.split(/(\*\*[^*\n]+\*\*|__[^_\n]+__)/g)){if(/^\*\*[^*]+\*\*$|^__[^_]+__$/.test(part)){const b=document.createElement('strong');b.textContent=part.slice(2,-2);target.append(b)}else target.append(document.createTextNode(part))}};
 // Safe formatting: all model text remains text nodes; no HTML or model-generated links.
 const lines=String(text).replace(/\r\n?/g,'\n').replace(/[ \t]+(?:[-•])\s+(?=\*\*|[A-ZÁÉÍÓÚÃÕÇ])/g,'\n- ').split('\n');
 let list=null;
 for(const line of lines){const t=line.trim();if(!t){list=null;continue}
  const bullet=t.match(/^([-•*]|\d+[.)])\s+(.+)$/);
  if(bullet){const tag=/^\d/.test(bullet[1])?'ol':'ul';if(!list||list.localName!==tag){list=document.createElement(tag);root.append(list)}const li=document.createElement('li');inline(li,bullet[2]);list.append(li);continue}
  list=null;const heading=t.match(/^#{1,4}\s+(.+)$/)||t.match(/^\*\*([^*]+)\*\*:?$/);
  const p=document.createElement(heading?'strong':'p');if(heading)p.className='plz-answer-heading';const label=!heading&&t.match(/^(Amor|Trabalho e dinheiro|Saúde e sorte|Cor|Número|Bicho|Animal|Temperatura|Vento|Chuva|Local|Horário|Data):\s*(.*)$/i);if(label){const b=document.createElement('strong');b.textContent=label[1]+': ';p.append(b);inline(p,label[2])}else inline(p,heading?heading[1]:t);root.append(p);
 }
}
function msg(text,user=false){const p=document.createElement(user?'p':'div');p.className='plz-msg'+(user?' plz-msg-user':' plz-answer');if(user)p.textContent=text;else appendFormattedText(p,text);messages.append(p);messages.scrollTop=messages.scrollHeight;return p}
const account=$('plz-account'),accountText=$('plz-account-text'),login=$('plz-login'),logout=$('plz-logout'),logoutCsrf=$('plz-logout-csrf');
const loginMessage='Pra conversar comigo, faça o login aqui!';
const quotaMessage='Hoje você esgotou seu limite de perguntas. Volte amanhã! Tchau!';
const instagramMessage='E aí, já seguiu o Portal LivreSom no Instagram? Segue lá, vai, dá uma moral!';
let repliesThisSession=0,promoShown=false,quotaAnnounced=false;
function announceQuota(){if(auth.state==='signedin'&&auth.count>=auth.limit&&!quotaAnnounced){quotaAnnounced=true;msg(quotaMessage)}}
function afterReply(r){repliesThisSession++;announceQuota();if(r?.accepted===true&&r.allowPromo===true&&repliesThisSession>=4&&!promoShown&&allowed()&&navigator.onLine!==false&&!['permission','recording','stopping'].includes(voice.state)){promoShown=true;msg(instagramMessage)}}
let auth={state:'loading',csrf:null,name:null,count:0,limit:25},authSerial=0,authChecking=false,historyRestored=false;
function setAuthChecking(value){authChecking=value;dialog.dataset.authChecking=String(value)}
const voiceUnavailable='Este navegador não oferece reconhecimento de voz. Você pode escrever sua pergunta.';
const voiceInstructions='Segure para falar e solte para enviar, ou toque para começar e toque novamente para enviar. O navegador pode reconhecer a voz online; o Portal recebe só texto.';
function allowed(){return !authChecking&&auth.state==='signedin'&&auth.count<auth.limit}
function voiceAllowed(){return allowed()}
function clearConversation(){messages.replaceChildren();msg('Olá, o que você quer saber?')}
function clearForAccount(){window.PortalzinhoMuse?.resetContext?.();clearConversation();input.value='';historyRestored=false;repliesThisSession=0;promoShown=false;quotaAnnounced=false;}
function restoreHistory(rows){if(historyRestored)return;historyRestored=true;const valid=(Array.isArray(rows)?rows:[]).filter(r=>typeof r?.question==='string'&&typeof r?.response==='string'&&r.question.trim()&&r.response.trim()).slice(0,20).reverse();clearConversation();for(const r of valid){msg((r.kind==='voice'?'🎙 ':'')+r.question,true);msg(r.response);appendInvites(r.invites);appendRelatedAudio(r.media)}window.PortalzinhoMuse?.restoreContext?.(valid);}
function authView(){
 account.dataset.state=authChecking?'loading':auth.state;
 login.hidden=authChecking||auth.state!=='guest';logout.hidden=authChecking||auth.state!=='signedin';logoutCsrf.value=auth.csrf||'';
 if(authChecking){accountText.textContent='Conferindo sua conta…';controls();return}
 if(auth.state==='signedin'){
  accountText.replaceChildren();if(auth.name)accountText.append(document.createTextNode('👤 '+auth.name+' '));if(auth.vip){const badge=document.createElement('span');badge.className='plz-vip-badge';badge.textContent=auth.vipTrial?'VIP TESTE':'VIP';badge.setAttribute('aria-label',auth.vipTrial?'VIP de teste':'Leitor VIP');accountText.append(badge,document.createTextNode(' '))}else if(auth.limit===25){const badge=document.createElement('span');badge.className='plz-free-badge';badge.textContent='🆓 FREE';accountText.append(badge,document.createTextNode(' '))}accountText.append(document.createTextNode((auth.name?'· ':'')+'Hoje: '+auth.count+' de '+auth.limit+' perguntas.'));
 }else accountText.textContent=auth.state==='guest'?loginMessage:auth.state==='loading'?'Conferindo sua conta…':'Não consegui conferir sua conta. Feche e abra para tentar novamente.';
 if(auth.state==='signedin'&&!allowed())help.textContent=quotaMessage;
 else if(auth.state==='signedin'&&!voice.supported)help.textContent='Este navegador não oferece reconhecimento direto. Toque no microfone para abrir o teclado e use a voz dele, se disponível.';
 controls();
}
function setAuth(data){
 if(auth.csrf&&auth.csrf!==data.csrf){++request;abort?.abort();abort=null;busy=false;voice.cancel();stopNoticeSpeech();clearForAccount()}
 auth={state:'signedin',csrf:data.csrf,name:typeof data.name==='string'&&data.name?data.name:null,vip:data.vip===true,vipTrial:data.vip_trial===true,count:Number(data.daily_count)||0,limit:Number(data.daily_limit)||25};
 setAuthChecking(false);restoreHistory(data.history);authView();checkConnection();if(!busy)announceQuota();
}
async function syncAuth(reset=false){
 const serial=++authSerial;
 if(reset){setAuthChecking(true);authView()}
 try{
  const data=await window.PortalzinhoMuse.history();
  if(!dialog.open||serial!==authSerial)return;
  if(data.logged_in!==true||typeof data.csrf!=='string'||!data.csrf)throw Error('Sessão indisponível');
  setAuth(data);
 }catch(e){
  if(!dialog.open||serial!==authSerial)return;
  if(e?.status===401||e?.status===403){++request;abort?.abort();abort=null;busy=false;voice.cancel();stopNoticeSpeech();clearForAccount();auth={state:e.status===401?'guest':'error',csrf:null,count:0,limit:25};setAuthChecking(false)}else{auth={...auth,state:'error'};setAuthChecking(!!auth.csrf);if(authChecking)accountText.textContent='Não consegui conferir sua conta. Feche e abra para tentar novamente.'}
  authView();if(authChecking)accountText.textContent='Não consegui conferir sua conta. Feche e abra para tentar novamente.';
 }
}
function applyQuota(data){if(Number.isFinite(Number(data?.daily_count))){auth.count=Number(data.daily_count);auth.limit=Number(data.daily_limit)||auth.limit;authView()}}
function handleAuthFailure(e){
 if(e?.status===401||e?.status===403){auth={state:e.status===401?'guest':'error',csrf:null,count:0,limit:25};setAuthChecking(false);clearForAccount();authView();return true}
 if(e?.status===429){applyQuota(e.data);announceQuota();visual('reflexivo');return true}
 return false
}

const connection=navigator.connection||navigator.mozConnection||navigator.webkitConnection;
const slowNotice='Percebi que sua conexão está bem lenta. Vou te responder só em texto por enquanto.';
let responseMode='auto',noticePending=false,noticeAnnounced=false,officialAudio=null,slowTransferUntil=0,lipFrame=0,lipActive=null,lipEpoch=0,greetingEpoch=0;
const officialClips=Object.freeze({"saudacao_curta":{"file":"39_saudacao_curta.mp3","text":"Olá, o que você quer saber?"},"saudacao":{"file":"01_saudacao.mp3","text":"Oi… você chegou até mim. Pergunte qualquer coisa da região que eu sei."},"nao_sabe":{"file":"03_nao_sabe.mp3","text":"Isso eu ainda não sei… mas pergunta outra coisa da região que eu sei."},"limite_diario":{"file":"04_limite_diario.mp3","text":"Hoje eu já contei tudo que eu sabia pra você. Amanhã eu sei mais."},"conexao_lenta":{"file":"02_conexao_lenta.mp3","text":"Percebi que sua conexão está bem lenta, vou te responder só em texto por enquanto."},"despedida":{"file":"05_despedida.mp3","text":"Até logo… eu continuo sabendo de tudo por aqui."},"gravacao_encerrada":{"file":"07_gravacao_encerrada.mp3","text":"Entendi! Deixa comigo."},"achou_resposta":{"file":"10_achou_resposta.mp3","text":"Ahá! Achei o que você queria saber!"},"pensando":{"file":"08_pensando.mp3","text":"Hmm… deixa eu pensar um pouquinho."},"pesquisando":{"file":"09_pesquisando.mp3","text":"Peraí! Vou conferir nas notícias do Portal."},"microfone_bloqueado":{"file":"14_microfone_bloqueado.mp3","text":"Opa! Parece que seu microfone está desativado. Autorize o acesso ao microfone nas configurações do navegador pra eu conseguir te ouvir."},"ainda_pesquisando":{"file":"11_ainda_pesquisando.mp3","text":"Só mais um instantinho… já tô chegando lá."},"audio_incompreensivel":{"file":"12_audio_incompreensivel.mp3","text":"Opa! Não consegui entender direitinho. Pode repetir?"},"gravacao_curta":{"file":"13_gravacao_curta.mp3","text":"Ih! Foi rapidinho demais. Segura o botão e fala comigo."},"pedir_clareza":{"file":"18_pedir_clareza.mp3","text":"Hmm… me explica só mais um pouquinho?"},"conexao_restaurada":{"file":"17_conexao_restaurada.mp3","text":"Oba! A conexão voltou!"},"erro_temporario":{"file":"16_erro_temporario.mp3","text":"Ih, deu um probleminha por aqui. Vamos tentar de novo?"},"offline":{"file":"15_offline.mp3","text":"Puxa! Nossa conexão caiu. Assim que voltar, a gente conversa."},"perguntar_cidade":{"file":"19_perguntar_cidade.mp3","text":"De qual cidade da região você quer saber?"},"noticia_urgente":{"file":"22_noticia_urgente.mp3","text":"Atenção! Tenho uma informação importante pra você."},"noticia_delicada":{"file":"21_noticia_delicada.mp3","text":"Poxa… essa notícia merece muita atenção."},"noticia_positiva":{"file":"20_noticia_positiva.mp3","text":"Olha só que notícia boa!"},"voz_restaurada":{"file":"26_voz_restaurada.mp3","text":"Sua conexão melhorou! Posso voltar a falar com você."},"sem_confirmacao":{"file":"23_sem_confirmacao.mp3","text":"Ainda não tenho informação confirmada sobre isso."},"outra_pergunta":{"file":"25_outra_pergunta.mp3","text":"E aí, o que mais você quer saber?"},"agradecimento":{"file":"24_agradecimento.mp3","text":"Imagina! Adorei conversar com você."},"gravacao_cancelada":{"file":"27_gravacao_cancelada.mp3","text":"Tudo bem! Pode gravar de novo quando quiser."},"sem_noticia_nova":{"file":"30_sem_noticia_nova.mp3","text":"Ainda não temos novidades sobre esse assunto hoje."},"audio_silencioso":{"file":"28_audio_silencioso.mp3","text":"Não ouvi nada dessa vez. Vamos tentar novamente?"},"limite_gravacao":{"file":"29_limite_gravacao.mp3","text":"Opa! Chegamos ao limite da gravação. Vou conferir o que você falou."},"brasil_mundo":{"file":"34_brasil_mundo.mp3","text":"Essa notícia é de fora da região, né? Deixa eu conferir se temos alguma matéria sobre isso na seção Brasil e Mundo."},"resposta_interrompida":{"file":"33_resposta_interrompida.mp3","text":"Prontinho, parei de falar. Pode perguntar!"},"noticia_antiga":{"file":"31_noticia_antiga.mp3","text":"Encontrei uma informação de outra edição. Vou te mostrar a data certinha."},"fonte_materia":{"file":"32_fonte_materia.mp3","text":"Quer conferir? Vou te mostrar a matéria completa aqui no Portal."},"login_obrigatorio":{"file":"38_login_obrigatorio.mp3","text":"Pra conversar comigo, é só entrar na sua conta do Portal. Vem, é rapidinho!"},"concorrencia":{"file":"37_concorrencia.mp3","text":"Não preciso falar da concorrência. Eles têm seus méritos e eu tenho os meus. Eu sou o melhor! Pode apostar!"},"retorno_chat":{"file":"35_retorno_chat.mp3","text":"Olha quem voltou! Bora colocar a conversa em dia?"},"melhor_portal":{"file":"36_melhor_portal.mp3","text":"O Portal LivreSom, é claro! Este é o melhor portal de notícias de toda a região! Pode apostar!"},"identidade":{"file":"40_identidade.mp3","text":"Oi! Eu sou o Portalzinho, o mascote microfone do Portal LivreSom. Tô por aqui pra conversar, tirar suas dúvidas e te deixar por dentro das notícias da nossa região no sul de Santa Catarina, principalmente de Sombrio, Balneário Gaivota e região! E aí, o que você tá procurando aqui hoje?"},"resposta_01":{"file":"41_resposta_01.mp3","text":"Escrevi sua resposta aqui embaixo."},"resposta_02":{"file":"42_resposta_02.mp3","text":"Tá aí a resposta!"},"resposta_03":{"file":"43_resposta_03.mp3","text":"Te respondi aqui embaixo."},"resposta_04":{"file":"44_resposta_04.mp3","text":"A resposta é essa aí!"},"resposta_05":{"file":"45_resposta_05.mp3","text":"Claro, respondido!"},"resposta_06":{"file":"46_resposta_06.mp3","text":"Prontinho! Tá logo aqui embaixo."},"resposta_07":{"file":"47_resposta_07.mp3","text":"Olha só, a resposta tá aqui."},"resposta_08":{"file":"48_resposta_08.mp3","text":"Tá na mão! Dá uma olhadinha aqui."},"resposta_09":{"file":"49_resposta_09.mp3","text":"Acabei de escrever pra você."},"resposta_10":{"file":"50_resposta_10.mp3","text":"Dá uma conferida aqui embaixo!"},"resposta_audio_materia":{"file":"51_resposta_audio_materia.mp3","text":"Claro, escrevi a resposta e também te encaminhei o áudio da matéria relacionada pra você ouvir."},"resposta_audio_horoscopo":{"file":"52_resposta_audio_horoscopo.mp3","text":"Ah, sim! Seu horóscopo está aqui, e em áudio também."}});
const normalizeVoice=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
dialog.dataset.responseMode='auto';
function setResponseMode(mode){
 if(responseMode===mode)return;
 responseMode=mode;dialog.dataset.responseMode=mode;if(mode==='text')stopNoticeSpeech();
 window.dispatchEvent(new CustomEvent('portalzinho:response-mode',{detail:{mode,reason:mode==='text'?'slow_connection':'connection_recovered'}}));
}
function endLipSync(restore=true){
 cancelAnimationFrame(lipFrame);lipFrame=0;const previous=lipActive;lipActive=null;
 if(previous&&restore&&modelReady&&dialog.open){
  try{viewer.animationCrossfadeDuration=180;visual(pose)}catch{}
 }
}
function startLipSync(state){
 if(!state||state!==lipActive||!modelReady||!dialog.open||state.audio.paused||state.audio.ended)return;
 stopAmbient();
 const clip='fala_'+state.key;
 if(!viewer.availableAnimations?.includes(clip))return;
 try{
  if(viewer.animationName!==clip){
   viewer.animationCrossfadeDuration=0;viewer.animationName=clip;viewer.timeScale=1;
   viewer.play({repetitions:1});
   if(typeof viewer.appendAnimation==='function'&&viewer.availableAnimations.includes('fala_corpo'))viewer.appendAnimation('fala_corpo',{repetitions:Infinity,time:0,weight:1,fade:false});
  }
  cancelAnimationFrame(lipFrame);
  const tick=()=>{
   if(state!==lipActive||!dialog.open||!modelReady||state.audio.ended||state.audio.paused){lipFrame=0;return}
   try{viewer.currentTime=Math.max(0,Math.min(Number(state.audio.currentTime)||0,viewer.duration||Number(state.audio.duration)||0))}catch{}
   lipFrame=requestAnimationFrame(tick)
  };
  tick();
 }catch(error){console.warn('[Portalzinho] sincronismo:',error?.message||error)}
}
let activeRelatedAudio=null;
function stopNoticeSpeech(pauseRelated=true){
 if(pauseRelated&&activeRelatedAudio){activeRelatedAudio.pause();activeRelatedAudio=null}
 ++lipEpoch;endLipSync();
 if(!officialAudio)return;
 try{officialAudio.onplaying=null;officialAudio.onended=null;officialAudio.onerror=null;officialAudio.pause();officialAudio.removeAttribute('src');officialAudio.load()}catch{}
}
function playOfficial(key,{allowSlow=false}={}){
 const clip=officialClips[key];if(!clip||!dialog.open||navigator.onLine===false||['permission','recording','stopping'].includes(voice.state)||(!allowSlow&&responseMode==='text'))return false;
 try{
  stopNoticeSpeech();const a=officialAudio||(officialAudio=new Audio()),epoch=lipEpoch;const active=()=>epoch===lipEpoch&&lipActive?.audio===a;
  lipActive={key,audio:a};const state=lipActive;
  a.onplaying=()=>{if(active())startLipSync(state)};
  a.onended=a.onerror=()=>{if(active())endLipSync()};
  a.preload='none';a.src=new URL('voz/'+clip.file+'?v=20261226-tibble',base).href;
  const promise=a.play();if(promise?.then)promise.then(()=>{if(active())startLipSync(state)}).catch(()=>{if(active())endLipSync()});return true
 }catch{endLipSync();return false}
}
function announceSlow(){
 if(!dialog.open||auth.state!=='signedin'||!noticePending||noticeAnnounced||['permission','recording','stopping'].includes(voice.state))return;
 noticePending=false;noticeAnnounced=true;msg(slowNotice);playOfficial('conexao_lenta',{allowSlow:true});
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
function visual(next){stopAmbient();pose=next;const recording=next==='gravando';stage.classList.toggle('plz-recording',recording);still.src=new URL(recording?'preview-v8b-escuta-gravando.webp':'preview-v8b-transparente.webp',base).href;
 if(modelReady)try{viewer.variantName=recording?'Gravando':null;if(lipActive&&!lipActive.audio.paused&&!lipActive.audio.ended&&!recording){startLipSync(lipActive);return}viewer.animationCrossfadeDuration=280;viewer.animationName=next;viewer.play();connectBlink();scheduleAmbientForPose(next);}catch(error){console.warn('[Portalzinho] pose:',error?.message||error)}}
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
  stage.prepend(viewer);viewer.src=new URL('./portalzinho-oficial-v8e-midia.glb',base).href;
  try{await Promise.race([loaded,new Promise((_,reject)=>{timeout=setTimeout(()=>reject(new Error('Tempo de carregamento')),35000)})])}finally{clearTimeout(timeout)}
  await viewer.updateComplete;viewer.jumpCameraToGoal();modelReady=true;checkConnection(performance.getEntriesByName(viewer.src).at(-1)||null);viewer.classList.remove('plz-loading');still.hidden=true;note.textContent='3D real · arraste para girar';if(dialog.open)visual(pose);else viewer.pause();
 }catch(error){console.warn('[Portalzinho] Carregamento 3D:',error?.message||error);viewer?.remove();viewer=null;modelReady=false;still.hidden=false;note.textContent='Prévia estática · tentar 3D novamente';note.classList.add('plz-retry');note.setAttribute('role','button');note.setAttribute('tabindex','0')}
 finally{loading=null}})();return loading
}
note.addEventListener('click',()=>{if(!modelReady&&!loading)void model()});
note.addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&!modelReady&&!loading){e.preventDefault();void model()}});
function animate(){if(voice.state!=='recording'||!dialog.open)return;clock.textContent='00:'+String(Math.min(59,Math.floor((performance.now()-voice.startedAt)/1000))).padStart(2,'0');const w=wave.width,h=wave.height;ctx.clearRect(0,0,w,h);ctx.fillStyle='#d7193c';// Browser speech recognition exposes sound/speech events, not a microphone amplitude spectrum.
 const active=voice.speechDetected&&!voice.ended;ctx.fillStyle=active?'#d7193c':'#afbac6';for(let i=0;i<7;i++){const z=active?h*.58:h*.12;ctx.fillRect((i+1)*w/9,h/2-z/2,w/18,z)}
 if(modelReady&&viewer.model){const pulse=.08+.12*(1-Math.cos(performance.now()/300))/2;for(const mat of viewer.model.materials||[])if(mat.name?.includes('| Gravando'))try{mat.setEmissiveFactor([pulse,.005,.009])}catch{}}
 raf=requestAnimationFrame(animate)}
function setAction(label,recording=false){action.dataset.recording=recording?'true':'false';action.setAttribute('aria-label',label);action.title=label;$('plz-action-label').textContent=label.toLowerCase()}
function controls(){dialog.dataset.voiceState=voice.state;dialog.dataset.busy=String(busy);action.disabled=!voiceAllowed()||busy||voice.state==='stopping';textSend.disabled=!allowed()||busy||['permission','recording','stopping'].includes(voice.state);input.disabled=!allowed()}
let hapticTimer=0;
function stopHaptics(){if(hapticTimer){clearInterval(hapticTimer);hapticTimer=0;try{navigator.vibrate?.(0)}catch{}}}
function startHaptics(){stopHaptics();if(typeof navigator.vibrate!=='function'||(window.matchMedia?.('(prefers-reduced-motion: reduce)').matches))return;const pulse=()=>{if(voice.state==='recording'&&!voice.ended&&dialog.open&&(held!==null||tapMode))try{navigator.vibrate([16,360,16,360,16])}catch{}};pulse();hapticTimer=setInterval(pulse,1200)}
function render({state:s,text,reason}){dialog.dataset.extraHelp='false';cancelAnimationFrame(raf);if(s!=='recording')stopHaptics();wave.hidden=s!=='recording';cancel.hidden=!['permission','recording','stopping'].includes(s);controls();
 if(s==='recording'){status.textContent='Escutando sua voz';setAction(tapMode?'Toque para enviar':'Solte para enviar',true);help.textContent=(tapMode?'Toque novamente':'Solte')+' para enviar o texto reconhecido. Limite de 60 segundos.';visual('gravando');startHaptics();raf=requestAnimationFrame(animate)}
 else if(s==='permission'){status.textContent='Preparando microfone…';setAction('Aguarde…',true);clock.textContent='00:00';help.textContent='Se o navegador pedir, permita o microfone. Aguarde o início da escuta.';visual('gravando')}
 else if(s==='stopping'){status.textContent='Finalizando…';setAction('Aguarde…');visual('pensar')}
 else if(s==='ready'){tapMode=false;void dispatch(text)}
 else if(s==='error'){tapMode=false;status.textContent='Microfone desligado';setAction('Gravar novamente');help.textContent=reason;visual('reflexivo');if(/autorize|permissões/i.test(reason||''))playOfficial('microfone_bloqueado');else if(/não consegui ouvir/i.test(reason||''))playOfficial('audio_silencioso')}
 else {tapMode=false;status.textContent='Microfone desligado';setAction('Gravar voz');clock.textContent='00:00';help.textContent=voice.supported?voiceInstructions:voiceUnavailable;if(!busy)visual('idle')}
}
const voice=new BrowserSpeechCapture({Recognition:window.SpeechRecognition||window.webkitSpeechRecognition,onState:render,onPreview:text=>{if(!dialog.open||voice.state!=='recording')return;if(voice.ended){stopHaptics();status.textContent='Escuta concluída';help.textContent=text?(tapMode?'Toque para enviar: ':'Solte para enviar: ')+text:'Nenhuma fala reconhecida. Finalize e tente novamente.';visual('gravando')}else if(text)help.textContent='Reconhecendo: '+text+(tapMode?' · Toque para enviar.':'')}});
// Sem balao de processo — ordem do Maikon 2026-12-26 17:11: a resposta vai direto no balao.
let replyVoiceBag=[],lastReplyVoice='';
const replyVoiceKeys=Object.freeze(["resposta_01","resposta_02","resposta_03","resposta_04","resposta_05","resposta_06","resposta_07","resposta_08","resposta_09","resposta_10"]);
const neutralReplyVoiceKeys=['resposta_01','resposta_03','resposta_09'];
function pickReplyVoice(delicate=false){
 if(delicate){const choices=neutralReplyVoiceKeys.filter(x=>x!==lastReplyVoice);lastReplyVoice=choices[Math.floor(Math.random()*choices.length)];return lastReplyVoice}
 if(!replyVoiceBag.length){replyVoiceBag=[...replyVoiceKeys];for(let i=replyVoiceBag.length-1;i>0;i--){const k=Math.floor(Math.random()*(i+1));[replyVoiceBag[i],replyVoiceBag[k]]=[replyVoiceBag[k],replyVoiceBag[i]]}}
 if(replyVoiceBag.at(-1)===lastReplyVoice&&replyVoiceBag.length>1)[replyVoiceBag[0],replyVoiceBag[replyVoiceBag.length-1]]=[replyVoiceBag[replyVoiceBag.length-1],replyVoiceBag[0]];
 if(replyVoiceBag.at(-1)===lastReplyVoice&&replyVoiceBag.length===1){replyVoiceBag=[];return pickReplyVoice(false)}
 lastReplyVoice=replyVoiceBag.pop();return lastReplyVoice;
}
function appendRelatedAudio(media){
 const items=Array.isArray(media)?media.slice(0,2):[];let count=0;
 for(const entry of items){
  if(!entry||typeof entry.title!=='string'||typeof entry.src!=='string'||!/^\/audios\/[a-zA-Z0-9_/-]+\.mp3$/.test(entry.src))continue;
  const box=document.createElement('div');box.className='plz-msg plz-related-audio';
  const title=document.createElement('strong');title.textContent=entry.kind==='horoscope'?'🎧 '+entry.title+' · Madame Astra':'🎧 Ouvir matéria: '+entry.title;
  const audio=document.createElement('audio');audio.controls=true;audio.preload='none';audio.src=entry.src;audio.setAttribute('aria-label',title.textContent);audio.style.cssText='display:block;width:100%;max-width:100%;height:54px;margin-top:8px';
  audio.addEventListener('play',()=>{if(!dialog.open||['permission','recording','stopping'].includes(voice.state)){audio.pause();return}if(activeRelatedAudio&&activeRelatedAudio!==audio)activeRelatedAudio.pause();stopNoticeSpeech(false);activeRelatedAudio=audio;visual('idle')});
  audio.addEventListener('ended',()=>{if(activeRelatedAudio===audio)activeRelatedAudio=null});
  audio.addEventListener('error',()=>{if(activeRelatedAudio===audio)activeRelatedAudio=null;title.textContent='Áudio temporariamente indisponível: '+entry.title});
  box.append(title,audio);messages.append(box);count++;
 }
 if(count)messages.scrollTop=messages.scrollHeight;return count;
}
let eventTicketLoad=null;
async function openEventTicket(href,button){
 if(!dialog.open||button.disabled)return;
 button.disabled=true;
 try{
  if(!window.LivreSomEventTicket){
   if(!eventTicketLoad)eventTicketLoad=new Promise((resolve,reject)=>{
    const script=document.createElement('script');script.src='/portal-shows-ingresso.js?v=20261226-dialog-plz';
    script.onload=()=>{if(window.LivreSomEventTicket)resolve();else{script.remove();reject(new Error('Gerador indisponível'))}};
    script.onerror=()=>{script.remove();reject(new Error('Gerador indisponível'))};
    document.head.append(script);
   }).catch(error=>{eventTicketLoad=null;throw error});
   await eventTicketLoad;
  }
  if(dialog.open&&button.isConnected){button.disabled=false;await window.LivreSomEventTicket.open(href,button)}
 }catch{if(dialog.open&&button.isConnected)msg('Não consegui abrir o convite agora. Tente novamente.')}
 finally{button.disabled=false}
}
function appendInvites(items){
 if(!Array.isArray(items))return;
 const box=document.createElement('section');box.className='plz-event-list';box.setAttribute('aria-label','Shows relacionados');
 const heading=document.createElement('strong');heading.className='plz-event-heading';heading.textContent='🎵 Shows na agenda';box.append(heading);
 let count=0;
 for(const item of items.slice(0,4)){
  if(!item||typeof item.title!=='string'||typeof item.href!=='string'||!/^\/shows\.html\?convite=1#evento-[a-z0-9-]+$/.test(item.href))continue;
  const card=document.createElement('article');card.className='plz-event-card';
  const top=document.createElement('div');top.className='plz-event-top';
  if(typeof item.date==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(item.date)){const date=document.createElement('time');date.className='plz-event-date';date.dateTime=item.date;const [y,m,d]=item.date.split('-');date.textContent=d+'/'+m;date.title=d+'/'+m+'/'+y;top.append(date)}
  const city=document.createElement('span');city.textContent=item.city||'Agenda regional';top.append(city);
  const title=document.createElement('h4');title.textContent=item.title;
  card.append(top,title);
  if(item.details){const p=document.createElement('p');p.className='plz-event-details';p.textContent=item.details;card.append(p)}
  const footer=document.createElement('div');footer.className='plz-event-footer';
  if(item.price){const price=document.createElement('span');price.className='plz-event-price';price.textContent=item.price;footer.append(price)}
  const link=document.createElement('button');link.type='button';link.className='plz-primary';link.textContent='Convite';link.setAttribute('aria-label','Convite: '+item.title);link.setAttribute('aria-haspopup','dialog');link.addEventListener('click',()=>openEventTicket(item.href,link));footer.append(link);card.append(footer);box.append(card);count++;
 }
 if(count){const hint=document.createElement('p');hint.className='plz-event-hint';hint.textContent='Que tal convidar alguém?';box.append(hint);messages.append(box);messages.scrollTop=messages.scrollHeight}
}
function deliverAnswer(reply){
 const text=reply.text;
 msg(text);
 appendInvites(reply.invites);
 const related=appendRelatedAudio(reply.media);
 if(related&&reply.media.some(x=>x?.kind==='news')){msg('Claro, escrevi a resposta e também te encaminhei o áudio da matéria relacionada pra você ouvir.');if(!playOfficial('resposta_audio_materia'))playOfficial('resposta_01');return}
 if(related&&reply.media.some(x=>x?.kind==='horoscope')){msg('Ah, sim! Seu horóscopo está aqui, e em áudio também.');playOfficial('resposta_audio_horoscopo');return}
 // Existing approved Tibble Tink recordings only. Do not substitute a generic TTS voice.
 const fixed=reply.fixedPhrase, normalized=normalizeVoice(text);
 if(fixed&&officialClips[fixed]&&normalizeVoice(officialClips[fixed].text)===normalized){playOfficial(fixed);return}
 for(const [key,clip] of Object.entries(officialClips))if(normalized===normalizeVoice(clip.text)){playOfficial(key);return}
 if(fixed)return; // A new fixed phrase without its exact official recording stays textual.
 // A IA escreveu a resposta. O áudio só aponta para o balão; não substitui o conteúdo.
 const delicate=/\b(?:morte|mortes|falec|luto|tragedia|tragédia|vítima|vitima|feridos|violência|violencia)\b/i.test(text);
 playOfficial(pickReplyVoice(delicate));
}
async function dispatch(text){
 if(busy||!dialog.open||!allowed())return;
 if(!text||text.length>300||typeof window.PortalzinhoMuse?.sendText!=='function'){msg('Não consegui enviar o texto. Escreva sua pergunta.');return}
 checkConnection();announceSlow();busy=true;controls();
 const id=++request,signal=(abort=new AbortController()).signal;
 status.textContent='Pergunta transcrita';setAction('Aguarde…');visual('pensar');
 msg('🎙 '+text,true);help.textContent='Enviando somente o texto reconhecido pelo navegador.';
 try{
  const r=await window.PortalzinhoMuse.sendText({text,signal,responseMode,csrf:auth.csrf});
  if(id!==request||signal.aborted||!dialog.open)return;
  if(r?.accepted!==true)throw Error('Sem confirmação');
  if(r.text)deliverAnswer(r);applyQuota(r);afterReply(r);void syncAuth();visual('apresentar');
  status.textContent='Pergunta transcrita e respondida';if(allowed())help.textContent='Foi enviado somente o texto. '+voiceInstructions;
 }catch(e){
  if(id===request&&dialog.open&&!signal.aborted&&!handleAuthFailure(e)){
   status.textContent='Resposta indisponível';applyQuota(e?.data);help.textContent=e?.data?.code==='model_unavailable'?e.data.text:'Não consegui enviar o texto reconhecido. Você pode tentar novamente por escrito.';
   msg(help.textContent);input.value=text;visual('reflexivo');void syncAuth()
  }
 }finally{
  if(id===request){abort=null;busy=false;voice.cancel(false);controls();setAction('Gravar voz');clock.textContent='00:00';wave.hidden=true;cancel.hidden=true;authView()}
 }
}
function open(){if(dialog.open)return;dialog.dataset.extraHelp='false';setAuthChecking(true);dialog.showModal();void syncAuth(true);if(modelReady&&viewer){viewer.cameraOrbit='0deg 75deg 140%';viewer.cameraTarget='auto auto auto';viewer.jumpCameraToGoal()}voice.cancel(false);status.textContent='Microfone desligado';setAction('Gravar voz');clock.textContent='00:00';wave.hidden=true;cancel.hidden=true;help.textContent=voice.supported?voiceInstructions:voiceUnavailable;visual('idle');controls();checkConnection();const welcome=++greetingEpoch;void model().then(()=>{if(welcome===greetingEpoch&&dialog.open&&!busy&&!['permission','recording','stopping'].includes(voice.state))playOfficial('saudacao_curta')})}
banner.querySelectorAll('button').forEach(b=>b.addEventListener('click',open));
// Amplia o mesmo diálogo sem fechar, reiniciar a sessão ou tocar no microfone.
const expand=$('plz-expand');
function setExpanded(value){
 if(!expand)return;
 const atBottom=messages.scrollHeight-messages.scrollTop-messages.clientHeight<32;
 dialog.classList.toggle('plz-expanded',value);
 expand.setAttribute('aria-pressed',String(value));
 expand.setAttribute('aria-label',value?'Restaurar janela do Portalzinho':'Ampliar Portalzinho para tela cheia');
 expand.title=value?'Restaurar janela':'Tela cheia';
 if(atBottom)requestAnimationFrame(()=>{messages.scrollTop=messages.scrollHeight});
}
if(expand){
 expand.addEventListener('click',()=>setExpanded(!dialog.classList.contains('plz-expanded')));
 dialog.addEventListener('close',()=>setExpanded(false));
}
$('plz-close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('close',()=>{stopAmbient();clearMotionOffsets();++greetingEpoch;++authSerial;setAuthChecking(true);stopNoticeSpeech();held=null;++request;if(busy)historyRestored=false;abort?.abort();abort=null;busy=false;voice.cancel();cancelAnimationFrame(raf);viewer?.pause();controls()});
 logout.addEventListener('submit',()=>{++authSerial;clearForAccount();stopNoticeSpeech();setAuthChecking(true)});
let held=null,lastPointerEnd=0,heldAt=0,tapMode=false,tapFinish=false;
function fallbackKeyboard(){
 dialog.dataset.extraHelp='true';help.textContent='O navegador não oferece reconhecimento direto. Use o microfone do teclado, se disponível, ou escreva sua pergunta.';
 visual('ouvir');input.focus();
}
function beginHold(id){
 if(!dialog.open||!voiceAllowed()||busy||held!==null||voice.state==='stopping')return false;
 if(!voice.supported){fallbackKeyboard();return false}
 if(tapMode&&['permission','recording'].includes(voice.state)){held=id;heldAt=performance.now();tapFinish=true;return true}
 if(['permission','recording'].includes(voice.state))return false;
 held=id;heldAt=performance.now();tapMode=false;tapFinish=false;++greetingEpoch;stopNoticeSpeech();void voice.start();return true
}
function endHold(id,send=true,canTap=false){
 if(held!==id)return;const isTap=canTap&&performance.now()-heldAt<350;held=null;stopHaptics();
 if(!send){tapMode=false;tapFinish=false;voice.cancel();return}
 if(tapFinish){tapFinish=false;tapMode=false;if(voice.state==='recording')voice.stop();else if(voice.state==='permission')voice.cancel();return}
 if(isTap&&['permission','recording'].includes(voice.state)){
  tapMode=true;
  if(voice.state==='recording'){setAction('Toque para enviar',true);help.textContent='Toque novamente para enviar o texto reconhecido.';startHaptics()}
  else{setAction('Aguarde…',true);help.textContent='Permita o microfone, se solicitado. Depois, fale e toque novamente para enviar.'}
  return;
 }
 tapMode=false;
 if(voice.state==='recording')voice.stop();
 else if(voice.state==='permission'){voice.cancel();dialog.dataset.extraHelp='true';help.textContent='Após autorizar o microfone, toque para começar ou segure para falar.'}
}
action.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'&&e.button!==0)return;e.preventDefault();const id='p'+e.pointerId;if(beginHold(id)){try{action.setPointerCapture(e.pointerId)}catch{}}});
action.addEventListener('pointerup',e=>{e.preventDefault();lastPointerEnd=performance.now();endHold('p'+e.pointerId,true,true)});
action.addEventListener('pointercancel',e=>endHold('p'+e.pointerId,false));
window.addEventListener('pointerup',e=>{if(held==='p'+e.pointerId){lastPointerEnd=performance.now();endHold(held,true,true)}});
window.addEventListener('pointercancel',e=>endHold('p'+e.pointerId,false));
action.addEventListener('lostpointercapture',e=>endHold('p'+e.pointerId,false));
action.addEventListener('contextmenu',e=>e.preventDefault());
action.addEventListener('keydown',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();if(!e.repeat)beginHold('k'+e.key)}});
action.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();endHold('k'+e.key,true)}});
action.addEventListener('blur',()=>{if(held?.startsWith('k'))endHold(held,false)});
// Virtual clicks provide an accessible start/stop alternative.
action.addEventListener('click',e=>{if(!voiceAllowed()||e.detail!==0||held!==null||busy||performance.now()-lastPointerEnd<700)return;if(!voice.supported){fallbackKeyboard();return}if(voice.state==='recording'){tapMode=false;voice.stop();return}if(voice.state==='idle'||voice.state==='error'){tapMode=true;++greetingEpoch;stopNoticeSpeech();void voice.start()}});
cancel.addEventListener('click',()=>{held=null;voice.cancel()});
form.addEventListener('submit',async e=>{e.preventDefault();const q=input.value.trim();if(!q||!allowed()||busy||['permission','recording','stopping'].includes(voice.state))return;msg(q,true);input.value='';if(typeof window.PortalzinhoMuse?.sendText!=='function'){msg('A API da Muse ainda será conectada. Por enquanto, não posso consultar notícias por pergunta.');visual('reflexivo');return}
 ++greetingEpoch;stopNoticeSpeech();checkConnection();busy=true;controls();const id=++request;const signal=(abort=new AbortController()).signal;visual('pensar');try{const r=await window.PortalzinhoMuse.sendText({text:q,signal,responseMode,csrf:auth.csrf});if(id!==request||signal.aborted||!dialog.open)return;if(r?.accepted!==true)throw Error('Sem confirmação');if(r.text)deliverAnswer(r);applyQuota(r);afterReply(r);void syncAuth();visual('apresentar')}catch(e){if(id===request&&dialog.open&&!signal.aborted&&!handleAuthFailure(e)){applyQuota(e?.data);msg(e?.data?.code==='model_unavailable'?e.data.text:'Não consegui consultar o Portal. Tente novamente.');input.value=q;visual('reflexivo');void syncAuth()}}finally{if(id===request){busy=false;abort=null;controls()}}});
document.addEventListener('visibilitychange',()=>{if(document.hidden){stopAmbient();clearMotionOffsets();stopNoticeSpeech();if(['recording','permission','stopping'].includes(voice.state)){held=null;voice.cancel()}if(dialog.open){++authSerial;setAuthChecking(true);authView()}}else if(dialog.open){void syncAuth(true);if(modelReady)visual(pose)}});
window.addEventListener('pagehide',()=>{stopAmbient();clearMotionOffsets();window.PortalzinhoMuse?.resetContext?.();++authSerial;auth={state:'loading',csrf:null,count:0,limit:25};clearConversation();stopNoticeSpeech();held=null;abort?.abort();voice.cancel()});

// Movimento decorativo independente do áudio: o painel mantém o GLB real.
const reducedMotion=window.matchMedia?.('(prefers-reduced-motion: reduce)');
const bannerImg=banner.querySelector('.plz-art img');
const bannerOpen=bannerImg?.getAttribute('src');
const bannerBlink=new URL('./capa-piscando.webp',base).href;
const closedEyes=new Image(),openEyes=new Image();
if(bannerImg){closedEyes.src=bannerBlink;openEyes.src=bannerOpen;closedEyes.decode?.().catch(()=>{});openEyes.decode?.().catch(()=>{})}
let blinkBag=[],blinkTimer=0,bannerVisible=true,lastBlinkDelay=0;
let blinkScene=null,blinkMeshes=[],blinkValue=0,blinkUntil=0,blinkRAF=0;
// Vida do rig em espera. Gestos reais existentes, apenas quando livre;
// ação do leitor, gravação, consulta e fala sempre têm prioridade absoluta.
let ambientTimer=0,ambientReturn=0,ambientGesture=null,ambientIndex=0;
let motionBones=new Map(),motionOffsets=new Map();
const ambientClips=['acenar','apresentar','acenar','ouvir'];
function stopAmbient(){clearTimeout(ambientTimer);clearTimeout(ambientReturn);ambientTimer=0;ambientReturn=0;ambientGesture=null}
function ambientAllowed(){return dialog.open&&modelReady&&!document.hidden&&!reducedMotion?.matches&&!busy&&!lipActive&&voice.state==='idle'&&pose==='idle'}
function scheduleAmbientForPose(next){
 if(reducedMotion?.matches||document.hidden||!dialog.open)return;
 if(next==='idle'){
  ambientTimer=setTimeout(async()=>{
   if(!ambientAllowed()){if(dialog.open&&pose==='idle'&&!lipActive)scheduleAmbientForPose('idle');return}
   const clip=ambientClips[ambientIndex++%ambientClips.length];if(!viewer.availableAnimations?.includes(clip)){scheduleAmbientForPose('idle');return}
   const token={clip};ambientGesture=token;
   try{
    viewer.animationCrossfadeDuration=400;viewer.animationName=clip;
    await viewer.updateComplete;
    if(ambientGesture!==token||!ambientAllowed())return;
    viewer.play({repetitions:1});const duration=Math.max(1.7,Math.min(5,Number(viewer.duration)||3));
    ambientReturn=setTimeout(()=>{if(ambientGesture===token&&ambientAllowed())visual('idle')},duration*1000+300);
   }catch{if(ambientGesture===token&&ambientAllowed())visual('idle')}
  },4200+Math.random()*4200);
 }else if(next==='apresentar'||next==='reflexivo'){
  ambientReturn=setTimeout(()=>{if(dialog.open&&modelReady&&!document.hidden&&!busy&&!lipActive&&voice.state==='idle'&&pose===next)visual('idle')},next==='reflexivo'?6500:3400)
 }
}
function clearMotionOffsets(){
 for(const [bone,record] of motionOffsets){
  // Se outro mixer já reescreveu a transformação, não desfazemos o novo valor.
  if(Math.abs(bone.quaternion.dot(record.applied))>.9999999)bone.quaternion.copy(record.base);
 }
 motionOffsets.clear();
}
function overlayRigMotion(){
 if(!dialog.open||!modelReady||document.hidden||reducedMotion?.matches||pose==='gravando')return;
 const t=performance.now()/1000,activeSpeech=!!lipActive&&!lipActive.audio.paused&&!lipActive.audio.ended;
 const subtle=pose==='reflexivo'||pose==='pensar',gesture=!!ambientGesture;
 const strength=subtle?.35:gesture?.35:activeSpeech?.85:1;
 const breathe=Math.sin(t*2.05),sway=Math.sin(t*1.16),look=Math.sin(t*.62),accent=Math.sin(t*2.75+.9);
 const rad=Math.PI/180;
 function boneMotion(name,x,y,z){
  const b=motionBones.get(name);if(!b)return;
  const q=b.quaternion,base=q.clone(),Q=q.constructor;
  q.multiply(new Q(Math.sin(x*strength*rad/2),0,0,Math.cos(x*strength*rad/2)));
  q.multiply(new Q(0,Math.sin(y*strength*rad/2),0,Math.cos(y*strength*rad/2)));
  q.multiply(new Q(0,0,Math.sin(z*strength*rad/2),Math.cos(z*strength*rad/2)));
  q.normalize();motionOffsets.set(b,{base,applied:q.clone()});
 }
 // Microgestos amplificados em repouso, sem deslocar os pés, mudar o
 // enquadramento, alterar os visemas ou competir com a pose de escuta.
 boneMotion('Body_Pivot',1.8*breathe,1.6*sway,3.2*sway);
 boneMotion('Head_Trunk',3.0*accent,7.0*look,4.5*Math.sin(t*1.03+.4));
 boneMotion('Shoulder_R',2.6*breathe,2.2*look,5.5*Math.sin(t*1.31));
 boneMotion('Elbow_R',4.1*Math.sin(t*1.9+.5),0,2.1*sway);
 boneMotion('Wrist_R',4.5*accent,3.0*look,7.0*Math.sin(t*1.72+.7));
 boneMotion('Shoulder_L',2.5*Math.sin(t*1.7),1.8*sway,4.1*Math.sin(t*1.19+.8));
 boneMotion('Elbow_L',3.6*Math.sin(t*1.48+.3),0,2.0*sway);
 boneMotion('Wrist_L',3.8*breathe,2.2*look,5.0*Math.sin(t*1.87+.5));
}

function nextBlinkDelay(){
 if(!blinkBag.length){blinkBag=[3000,4000,5000];for(let i=blinkBag.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[blinkBag[i],blinkBag[j]]=[blinkBag[j],blinkBag[i]]}
  if(blinkBag[blinkBag.length-1]===lastBlinkDelay)[blinkBag[0],blinkBag[blinkBag.length-1]]=[blinkBag[blinkBag.length-1],blinkBag[0]]}
 lastBlinkDelay=blinkBag.pop();return lastBlinkDelay;
}
function applyBlink(){
 for(const m of blinkMeshes)m.morphTargetInfluences[m.morphTargetDictionary.piscando]=blinkValue;
}
function connectBlink(){
 if(!viewer)return false;
 // A versão fixa do model-viewer usa um mixer Three.js que reescreve os morphs
 // a cada frame. O override somente da pálpebra acontece DEPOIS do mixer.
 const key=Object.getOwnPropertySymbols(viewer).find(s=>s.description==='scene');
 const scene=key&&viewer[key];
 if(!scene||typeof scene.updateAnimation!=='function')return false;
 if(scene===blinkScene&&blinkMeshes.length)return true;
 const meshes=[];clearMotionOffsets();motionBones=new Map();(scene.model||scene).traverse?.(o=>{if(o.morphTargetDictionary&&'piscando' in o.morphTargetDictionary&&o.morphTargetInfluences)meshes.push(o);if(o.isBone&&o.name)motionBones.set(o.name,o)});
 if(!meshes.length)return false;
 blinkScene=scene;blinkMeshes=meshes;
 if(!scene.__plzBlinkHook){
  const original=scene.updateAnimation;
  scene.updateAnimation=function(...args){if(blinkScene===this)clearMotionOffsets();const result=original.apply(this,args);if(blinkScene===this){if(blinkUntil)applyBlink();overlayRigMotion();}return result};
  scene.__plzBlinkHook=true;
 }
 return true;
}
function stopBlink3d(){cancelAnimationFrame(blinkRAF);blinkRAF=0;if(blinkUntil){blinkValue=0;applyBlink();blinkScene?.queueRender?.()}blinkUntil=0}
function blink3d(){
 if(!connectBlink())return;
 stopBlink3d();const start=performance.now(),dur=240;blinkUntil=start+dur;
 function frame(t){
  if(!dialog.open||document.hidden||reducedMotion?.matches){stopBlink3d();return}
  const p=Math.min(1,Math.max(0,(t-start)/dur));
  blinkValue=p<.33?p/.33:p<.67?1:(1-p)/.33;
  applyBlink();blinkScene.queueRender?.();
  if(p<1)blinkRAF=requestAnimationFrame(frame);else stopBlink3d();
 }
 blinkRAF=requestAnimationFrame(frame);
}
// Um único canvas visível depois de carregar a arte: nunca empilhar duas
// figuras ou duas sombras. A piscada modifica só a região das pálpebras.
let waveCanvas=null,waveRAF=0,waveTimer=0,waving=false,bannerEyesClosed=false,bannerCloseTimer=0,lastWaveAmount=0;
function ensureBannerCanvas(){
 if(!bannerImg||!openEyes.complete||!openEyes.naturalWidth)return false;
 if(!waveCanvas){waveCanvas=document.createElement('canvas');waveCanvas.width=512;waveCanvas.height=512;waveCanvas.className='plz-wave-canvas';waveCanvas.setAttribute('aria-hidden','true');bannerImg.parentElement.appendChild(waveCanvas);bannerImg.style.visibility='hidden'}
 return true;
}
let baseFrame=null,blinkFrame=null;
function prepareBannerFrames(context){
 if(!baseFrame){
  context.clearRect(0,0,512,512);context.drawImage(openEyes,0,0,512,512);
  baseFrame=context.getImageData(0,0,512,512);
 }
 if(!blinkFrame&&closedEyes.complete&&closedEyes.naturalWidth){
  // Pixel-level isolation: preserve the original alpha and all pixels beyond the eyes.
  const patch=document.createElement('canvas');patch.width=118;patch.height=82;
  const pc=patch.getContext('2d');pc.drawImage(closedEyes,179,102,118,82,0,0,118,82);
  const pd=pc.getImageData(0,0,118,82).data;
  const out=new Uint8ClampedArray(baseFrame.data);
  for(let y=0;y<82;y++)for(let x=0;x<118;x++){
   const si=(y*118+x)*4,di=((y+102)*512+x+179)*4;
   const blend=Math.min(1,Math.min(x,y,117-x,81-y)/6)*pd[si+3]/255;
   for(let k=0;k<3;k++)out[di+k]=Math.round(out[di+k]*(1-blend)+pd[si+k]*blend);
  }
  blinkFrame=new ImageData(out,512,512);
 }
}
function drawWave(amount){
 if(!ensureBannerCanvas())return;
 lastWaveAmount=amount;const c=waveCanvas.getContext('2d'),im=openEyes;
 prepareBannerFrames(c);
 const blinking=!!(bannerEyesClosed&&blinkFrame);
 c.putImageData(blinking?blinkFrame:baseFrame,0,0);
 if(amount!==0){
  c.clearRect(0,108,174,112);
  for(let y=108;y<220;y++){const strength=Math.min(1,Math.max(0,(220-y)/85));const shift=amount*strength*strength;c.drawImage(im,0,y,174,1,shift,y,174,1)}
 }
 waveCanvas.dataset.blink=blinking?'true':'false';
 waveCanvas.dataset.wave=waving?'true':'false';
}
function setBannerEyes(closed){bannerEyesClosed=closed;drawWave(waving?lastWaveAmount:0)}
function endWave(){cancelAnimationFrame(waveRAF);waveRAF=0;waving=false;drawWave(0)}
function startWave(){
 if(!bannerImg||!bannerVisible||dialog.open||document.hidden||reducedMotion?.matches||!ensureBannerCanvas())return;
 waving=true;drawWave(0);
 const start=performance.now(),dur=1800;
 function frame(t){
  if(dialog.open||document.hidden||!bannerVisible||reducedMotion?.matches){endWave();return}
  const p=Math.min(1,(t-start)/dur);const envelope=Math.sin(Math.PI*p);drawWave(13*envelope*Math.sin(5*Math.PI*p));
  if(p<1)waveRAF=requestAnimationFrame(frame);else endWave();
 }
 waveRAF=requestAnimationFrame(frame);
}
if(bannerImg){openEyes.addEventListener('load',()=>drawWave(0),{once:true});if(openEyes.complete&&openEyes.naturalWidth)drawWave(0)}
function doBlink(){
 if(document.hidden)return;
 if(dialog.open){if(modelReady&&!reducedMotion?.matches)blink3d()}
 else if(bannerVisible&&bannerImg&&bannerOpen&&closedEyes.complete&&closedEyes.naturalWidth){
  setBannerEyes(true);
  clearTimeout(bannerCloseTimer);bannerCloseTimer=setTimeout(()=>setBannerEyes(false),260);
 }
}
function scheduleBlink(){clearTimeout(blinkTimer);blinkTimer=setTimeout(()=>{doBlink();scheduleBlink()},nextBlinkDelay())}
function scheduleWave(first=false){clearTimeout(waveTimer);waveTimer=setTimeout(()=>{startWave();scheduleWave()},first?7000:12000+Math.random()*6000)}
if('IntersectionObserver' in window)new IntersectionObserver(es=>{bannerVisible=es[0].isIntersecting;banner.classList.toggle('plz-motion-paused',!bannerVisible||dialog.open||document.hidden);if(!bannerVisible){endWave();clearTimeout(bannerCloseTimer);setBannerEyes(false)}}).observe(banner);
dialog.addEventListener('close',()=>{stopBlink3d();banner.classList.toggle('plz-motion-paused',!bannerVisible||document.hidden);scheduleWave(true)});
banner.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{endWave();banner.classList.add('plz-motion-paused')}));
document.addEventListener('visibilitychange',()=>{banner.classList.toggle('plz-motion-paused',document.hidden||dialog.open||!bannerVisible);if(document.hidden){endWave();clearTimeout(bannerCloseTimer);setBannerEyes(false);stopBlink3d()}});
scheduleBlink();scheduleWave(true);
}




