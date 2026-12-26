/** Browser SpeechRecognition push-to-talk. Never records, stores, or uploads an audio Blob to the Portal. */
export class BrowserSpeechCapture {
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
