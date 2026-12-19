/* Acabamento visual interno. Preserva o leitor, favoritos e MP3 originais. */
(() => {
  'use strict';
  if (!/^\/(?:noticias|brasil-e-mundo|maikon|colunistas|franco|pimentel|[a-z0-9-]+)\/[a-z0-9-]+\.html$/.test(location.pathname)) return;
  const box = document.querySelector('main[data-pl-column-audio] #pl-audio, main article.artigo #pl-audio');
  const recorded = box?.querySelector('.pl-recorded');
  if (!recorded || box.classList.contains('pl-player-editorial')) return;
  const q = sel => recorded.querySelector(sel);
  const head = q('.pl-recorded-heading'), audio = q('audio'), speed = q('.pl-recorded-controls select');
  const restart = q('.pl-recorded-restart'), fallback = q('.pl-recorded-fallback');
  const clock = q('.pl-time'), seek = q('.pl-seek'), mute = q('.pl-mute'), status = q('.pl-recorded-status');
  const badge = head?.querySelector('strong'), byline = head?.querySelector('p');
  if (![head,audio,speed,restart,fallback,clock,seek,mute,status,badge,byline].every(Boolean)) return;
  const make = (tag, cls, txt) => {
    const e = document.createElement(tag); e.className = cls;
    if (txt) e.textContent = txt;
    return e;
  };
  const visibleBadge = make('span','pl-premium-badge',box.closest('[data-pl-column-audio]') ? 'Ouça esta coluna' : 'Ouça esta notícia');
  badge.classList.add('pl-premium-legacy-title');
  const credit = byline.textContent.match(/^Narração:\s*(.+)$/u);
  if (credit) byline.replaceChildren('Narração: ', make('b','pl-premium-credit',credit[1]));
  speed.setAttribute('aria-label','Velocidade da narração');
  for (const value of ['1','1.25','1.5','2']) {
    if (![...speed.options].some(o=>o.value===value)) {
      const option = document.createElement('option'); option.value = value; speed.add(option);
    }
  }
  const selected = speed.value;
  const rateLabel = v => String(Number(v)).replace('.',',')+'×';
  [...speed.options].sort((a,b)=>Number(a.value)-Number(b.value)).forEach(o=>{
    o.textContent=rateLabel(o.value); speed.append(o);
  });
  speed.value=selected;
  const speedWrap = make('div','pl-premium-speed');
  const details = make('details','pl-premium-menu');
  const summary = make('summary','pl-premium-menu-label');
  const rate = make('span','pl-premium-rate');
  const updateRate=()=>{
    rate.textContent=rateLabel(speed.value);
    summary.setAttribute('aria-label','Velocidade '+rate.textContent+' e opções de áudio');
  };
  updateRate(); speed.addEventListener('change',updateRate); summary.append(rate);
  const menu = make('div','pl-premium-menu-content');
  const rewind = make('button','pl-premium-rewind','↶ Voltar 15 s'); rewind.type='button';
  const durationReady=()=>{rewind.disabled=!Number.isFinite(audio.duration)||audio.duration<=0;};
  durationReady();audio.addEventListener('durationchange',durationReady);
  rewind.addEventListener('click',()=>{if(!rewind.disabled)audio.currentTime=Math.max(0,audio.currentTime-15);});
  menu.append(speed,rewind,mute);details.append(summary,menu);speedWrap.append(details);
  details.addEventListener('keydown',event=>{
    if(event.key==='Escape' && details.open){event.preventDefault();details.open=false;summary.focus();}
  });
  document.addEventListener('pointerdown',event=>{
    if(details.open && !details.contains(event.target))details.open=false;
  });
  head.replaceChildren(badge,visibleBadge,speedWrap,byline);
  const controls=make('div','pl-premium-tools');
  restart.textContent='↻ Recomeçar';
  controls.append(restart,fallback);
  q('.pl-recorded-controls')?.remove();recorded.append(controls);
  const elapsed=make('span','pl-premium-elapsed'),total=make('span','pl-premium-duration');
  for(const t of [elapsed,total])t.setAttribute('aria-hidden','true');
  seek.before(elapsed);seek.after(total);
  function updateTime(){
    const [left='0:00',right='—:—']=clock.textContent.split(' / ');
    if(elapsed.textContent!==left)elapsed.textContent=left;
    if(total.textContent!==right)total.textContent=right;
  }
  updateTime();new MutationObserver(updateTime).observe(clock,{childList:true});
  const quiet=()=>status.classList.toggle('pl-visually-quiet',!/(não foi possível|indisponível|carregando)/i.test(status.textContent));
  quiet();new MutationObserver(quiet).observe(status,{childList:true,characterData:true,subtree:true});
  box.classList.add('pl-player-editorial');
})();
