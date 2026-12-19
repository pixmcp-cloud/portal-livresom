/* Acabamento de Shows, sem criar outro áudio ou interferir em botões externos. */
(() => {
  'use strict';
  if (location.pathname !== '/shows.html') return;
  const main = document.querySelector('main[data-pl-service-audio]');
  if (!main) return;
  const init = () => {
    const box = main.querySelector('#pl-audio');
    const originalTitle = box?.querySelector('.pl-recorded-heading strong');
    const seek = box?.querySelector('.pl-seek'), clock = box?.querySelector('.pl-time');
    const status = box?.querySelector('.pl-recorded-status'), play = box?.querySelector('.pl-recorded-play');
    if (![box,originalTitle,seek,clock,status,play].every(Boolean)) return false;
    if (box.hasAttribute('data-pl-summary-compact')) return true;
    const text = document.createElement('span');
    text.className = 'pl-summary-title';
    const icon = document.createElementNS('http://www.w3.org/2000/svg','svg');
    icon.setAttribute('viewBox','0 0 24 24');icon.setAttribute('aria-hidden','true');
    const path = document.createElementNS(icon.namespaceURI,'path');
    for (const [key,val] of Object.entries({d:'M3 15v-3a9 9 0 0 1 18 0v3M3 13h3v7H4a1 1 0 0 1-1-1zm18 0h-3v7h2a1 1 0 0 0 1-1z',fill:'none',stroke:'currentColor','stroke-width':'2','stroke-linejoin':'round'})) path.setAttribute(key,val);
    icon.append(path);text.append(icon,'Ouça o resumo');
    originalTitle.classList.add('pl-summary-native-title');originalTitle.after(text);
    const time = () => {
      const p = document.createElement('span');
      p.className='pl-summary-time';p.setAttribute('aria-hidden','true');return p;
    };
    const elapsed=time(), total=time();seek.before(elapsed);seek.after(total);
    const update = () => {
      const [current='0:00',end='—:—'] = clock.textContent.split(' / ');
      if (elapsed.textContent !== current) elapsed.textContent=current;
      if (total.textContent !== end) total.textContent=end;
      seek.setAttribute('aria-valuetext',end==='—:—'?current:current+' de '+end);
    };
    const statusUpdate = () => status.toggleAttribute('data-pl-quiet',!/(não foi possível|indisponível|erro)/i.test(status.textContent));
    update();statusUpdate();
    new MutationObserver(update).observe(clock,{childList:true,characterData:true,subtree:true});
    new MutationObserver(statusUpdate).observe(status,{childList:true,characterData:true,subtree:true});
    box.setAttribute('data-pl-summary-compact','');
    return true;
  };
  if (!init()) {
    const pending=new MutationObserver(()=>{if(init())pending.disconnect();});
    pending.observe(main,{childList:true,subtree:true});
    setTimeout(()=>pending.disconnect(),8000);
  }
})();
