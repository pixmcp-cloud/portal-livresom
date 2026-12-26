/** One automatic handoff of the original captured Blob; no playback or storage.
 * Muse must install a same-origin, authenticated backend adapter. The adapter receives
 * {audio: Blob, mimeType, signal} and resolves only after the backend accepts the audio.
 * In QA no backend is configured: return not_connected and never pretend it was sent.
 */
export async function sendVoiceDirect(audio,{transport,signal}={}){
  if(!(audio instanceof Blob)||!audio.size||!audio.type.startsWith('audio/'))throw new Error('Áudio inválido');
  if(signal?.aborted)return {status:'cancelled'};
  if(typeof transport!=='function')return {status:'not_connected'};
  const reply=await transport({audio,mimeType:audio.type,signal});
  if(signal?.aborted)return {status:'cancelled'};
  if(reply?.accepted!==true) throw new Error('API não confirmou recebimento');
  return {status:'sent',reply};
}
