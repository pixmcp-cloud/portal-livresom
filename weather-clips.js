'use strict';
(()=>{
const hero=document.getElementById('wx-hero'),video=document.getElementById('wx-clip'),button=document.getElementById('wx-clip-toggle');
if(!hero||!video||!button)return;
const valid=new Set(['sun','partly','night','partly-night','cloud','drizzle','rain','storm','fog','wind','snow','sleet']);
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let key='',visible=true,userPaused=false;
function state(){button.textContent=video.paused?'Animar':'Pausar';button.setAttribute('aria-pressed',String(!video.paused));}
function play(){if(visible&&!document.hidden&&!reduced.matches&&!userPaused&&valid.has(key))video.play().catch(()=>state());}
function sync(){const next=hero.dataset.sky||'';if(next===key)return;key=next;hero.classList.remove('wx-clip-ready');video.pause();if(!valid.has(key)||reduced.matches){video.removeAttribute('src');video.load();button.hidden=true;return}button.hidden=false;video.src='/weather-clips/'+key+'.mp4';video.load();play();state()}
video.addEventListener('playing',()=>{hero.classList.add('wx-clip-ready');state()});
video.addEventListener('pause',state);video.addEventListener('error',()=>{hero.classList.remove('wx-clip-ready');button.hidden=true});
button.addEventListener('click',()=>{if(video.paused){userPaused=false;play()}else{userPaused=true;video.pause()}state()});
document.addEventListener('visibilitychange',()=>{if(document.hidden)video.pause();else play()});
reduced.addEventListener('change',()=>{key='';sync()});
if('IntersectionObserver'in window){new IntersectionObserver(es=>{visible=es[0].isIntersecting;if(visible)play();else video.pause()}).observe(hero)}
new MutationObserver(sync).observe(hero,{attributes:true,attributeFilter:['data-sky']});
sync();
})();
