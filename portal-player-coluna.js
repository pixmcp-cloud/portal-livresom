/* Camada editorial: reaproveita o player, o MP3, a sessão e o coração reais. */
(() => {
  'use strict';
  const box = document.querySelector('main[data-pl-column-audio] #pl-audio');
  const recorded = box?.querySelector('.pl-recorded');
  if (!recorded || box.classList.contains('pl-player-editorial')) return;
  const head = recorded.querySelector('.pl-recorded-heading');
  const audio = recorded.querySelector('audio');
  const speed = recorded.querySelector('.pl-recorded-controls select');
  const restart = recorded.querySelector('.pl-recorded-restart');
  const fallback = recorded.querySelector('.pl-recorded-fallback');
  const clock = recorded.querySelector('.pl-time');
  const status = recorded.querySelector('.pl-recorded-status');
  if (![head,audio,speed,restart,fallback,clock,status].every(Boolean)) return;
  const el = (tag, className, text) => {
    const element = document.createElement(tag); element.className = className;
    if (text) element.textContent = text;
    return element;
  };
  const badge = head.querySelector('strong');
  const byline = head.querySelector('p');
  const speedWrap = el('div','pl-premium-speed');
  speed.setAttribute('aria-label','Velocidade da narração');
  const selected = speed.value;
  for (const [value,label] of [['1','1×'],['1.25','1,25×'],['1.5','1,5×'],['2','2×']]) {
    let option = Array.from(speed.options).find(o => o.value === value);
    if (!option) { option = document.createElement('option'); option.value=value; speed.add(option); }
    option.textContent=label;
  }
  for (const o of speed.options) {
    if (o.value === '0.85') o.textContent='0,85×';
    if (o.value === '1.2') o.textContent='1,2×';
  }
  [...speed.options].sort((a,b)=>Number(a.value)-Number(b.value)).forEach(o=>speed.append(o));
  speed.value=selected;
  speedWrap.append(speed); head.replaceChildren(badge,speedWrap,byline);
  const tools = el('div','pl-premium-tools');
  const rewind = el('button','pl-premium-rewind','↶ 15 s');
  rewind.type='button'; rewind.setAttribute('aria-label','Voltar 15 segundos');
  const durationReady=()=>{rewind.disabled=!Number.isFinite(audio.duration)||audio.duration<=0};
  durationReady(); audio.addEventListener('durationchange',durationReady);
  rewind.addEventListener('click',()=>{if(!rewind.disabled) audio.currentTime=Math.max(0,audio.currentTime-15)});
  restart.textContent='↻ Reiniciar'; restart.setAttribute('aria-label','Recomeçar narração');
  tools.append(rewind,restart,fallback);
  recorded.querySelector('.pl-recorded-controls')?.remove(); recorded.append(tools);
  const times=el('div','pl-premium-time');
  times.setAttribute('aria-hidden','true');
  const elapsed=el('span','pl-premium-elapsed'),total=el('span','pl-premium-duration');
  times.append(elapsed,total); clock.after(times);
  function clockUpdate(){
    const [left='0:00',right='—:—']=clock.textContent.split(' / ');
    if(elapsed.textContent!==left)elapsed.textContent=left;
    if(total.textContent!==right)total.textContent=right;
  }
  clockUpdate(); new MutationObserver(clockUpdate).observe(clock,{childList:true});
  const quiet=()=>status.classList.toggle('pl-visually-quiet',!/(não foi possível|indisponível|carregando)/i.test(status.textContent));
  quiet(); new MutationObserver(quiet).observe(status,{childList:true,characterData:true,subtree:true});
  box.classList.add('pl-player-editorial');
})();
