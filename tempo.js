'use strict';
(()=>{
const zone='America/Sao_Paulo', H=3600000;
const fmt=(date,opts)=>new Intl.DateTimeFormat('pt-BR',{timeZone:zone,...opts}).format(new Date(date));
const num=(v,d=0)=>Number.isFinite(v)?v.toLocaleString('pt-BR',{maximumFractionDigits:d}):'—';
const symbols={sun:['Sol','☀️'],partly:['Sol entre nuvens','⛅'],night:['Céu limpo à noite','🌙'],'partly-night':['Parcialmente nublado à noite','☁️'],cloud:['Nublado','☁️'],drizzle:['Garoa','🌦️'],rain:['Chuva','🌧️'],storm:['Tempestade com raios','⛈️'],fog:['Neblina','🌫️'],wind:['Vento forte','💨'],snow:['Neve','🌨️'],sleet:['Chuva com neve','🌨️'],unknown:['Condição não informada','—']};
function condition(code,wind){
 let c=String(code||'');
 if(c.includes('thunder'))return 'storm';
 if(c.includes('sleet'))return 'sleet';
 if(c.includes('snow'))return 'snow';
 if(c.includes('fog'))return 'fog';
 if(c.includes('lightrain'))return 'drizzle';
 if(c.includes('rain'))return 'rain';
 if(Number.isFinite(wind)&&wind>=13.9)return 'wind';
 if(c.includes('clearsky'))return c.includes('night')?'night':'sun';
 if(c.includes('fair')||c.includes('partlycloudy'))return c.includes('night')?'partly-night':'partly';
 return c==='cloudy'?'cloud':'unknown';
}
function forecastRows(data,now){
 const ts=data?.properties?.timeseries;
 if(!Array.isArray(ts))throw Error('Formato de previsão inválido');
 const floor=Math.floor(now/H)*H;
 const rows=ts.filter(x=>Number.isFinite(Date.parse(x.time))&&Date.parse(x.time)>=floor);
 if(!rows.length||Date.parse(rows[0].time)>floor+6*H)throw Error('Sem previsão válida para as próximas horas');
 return rows;
}
function daily(rows){
 const days=new Map();
 const key=t=>fmt(t,{year:'numeric',month:'2-digit',day:'2-digit'});
 function get(t){let k=key(t);if(!days.has(k))days.set(k,{date:t,temps:[],rain:0,known:false,covered:0,estimated:false,codes:[]});return days.get(k)}
 for(let i=0;i<rows.length;i++){
   const row=rows[i],t=Date.parse(row.time),a=row.data.instant.details,d=get(t);
   if(Number.isFinite(a.air_temperature))d.temps.push(a.air_temperature);
   const next=rows[i+1],delta=next?(Date.parse(next.time)-t)/H:0;
   // Choose only one matching period; never add overlapping 1h and 6h amounts.
   const p=delta===1?row.data.next_1_hours:delta===6?row.data.next_6_hours:null;
   const code=(p||row.data.next_1_hours||row.data.next_6_hours)?.summary?.symbol_code;
   if(code)d.codes.push(condition(code,a.wind_speed));
   const mm=p?.details?.precipitation_amount;
   if(!Number.isFinite(mm)||mm<0)continue;
   // For intervals spanning local midnight, split evenly; this is an estimate, not an observation.
   for(let j=0;j<delta;j++){let bucket=get(t+j*H);bucket.rain+=mm/delta;bucket.known=true;bucket.covered++;if(delta>1)bucket.estimated=true;}
 }
 return [...days.values()].slice(0,7);
}
if(typeof module!=='undefined'&&module.exports&&typeof document==='undefined'){module.exports={condition,forecastRows,daily};return;}
const $=id=>document.getElementById(id),city=$('wx-city'),scene=$('wx-hero'),notice=$('wx-notice'),status=$('wx-status'),picker=$('wx-demo'),mode=$('wx-mode'),hourList=$('wx-hours'),dayList=$('wx-days');
function el(tag,cls,txt){let e=document.createElement(tag);if(cls)e.className=cls;if(txt!==undefined)e.textContent=txt;return e}
function quantity(v,unit,d=0){return Number.isFinite(v)?num(v,d)+unit:'—'}
function render(data,demo=false){
 const now=Date.now(),series=forecastRows(data,now),first=series[0],det=first.data.instant.details,next=first.data.next_1_hours||first.data.next_6_hours||{},k=demo?picker.value:condition(next.summary?.symbol_code,det.wind_speed);
 scene.dataset.sky=k;$('wx-name').textContent=city.selectedOptions[0].textContent;$('wx-temp').textContent=quantity(det.air_temperature,'°');$('wx-condition').textContent=symbols[k][0];
 $('wx-time').textContent=(demo?'Simulação • ':'Previsão para ')+fmt(first.time,{hour:'2-digit',minute:'2-digit',day:'2-digit',month:'2-digit'});
 $('wx-humidity').textContent=quantity(det.relative_humidity,'%');$('wx-wind').textContent=quantity(Number.isFinite(det.wind_speed)?det.wind_speed*3.6:null,' km/h');$('wx-pressure').textContent=quantity(det.air_pressure_at_sea_level,' hPa');
 $('wx-rain').textContent=quantity(next.details?.precipitation_amount,' mm',1);$('wx-rain').previousElementSibling.textContent=first.data.next_1_hours?'Chuva na próxima hora':first.data.next_6_hours?'Chuva nas próximas 6h':'Precipitação prevista';
 const hrs=series.filter(x=>Date.parse(x.time)<Math.floor(now/H)*H+24*H),max=Math.max(1,...hrs.map(x=>x.data.next_1_hours?.details?.precipitation_amount||0));
 hourList.replaceChildren();
 for(const row of hrs){const a=row.data.instant.details,h=row.data.next_1_hours,mm=h?.details?.precipitation_amount;const card=el('div','wx-hour');card.append(el('span','',fmt(row.time,{hour:'2-digit',minute:'2-digit'})),el('span','wx-icon',symbols[condition(h?.summary?.symbol_code||row.data.next_6_hours?.summary?.symbol_code,a.wind_speed)][1]),el('strong','',quantity(a.air_temperature,'°')));const box=el('div','wx-barbox'),bar=el('div','wx-bar');bar.style.height=(Number.isFinite(mm)?Math.min(100,100*mm/max):0)+'%';if(!Number.isFinite(mm))box.setAttribute('aria-label','Dado horário indisponível');box.append(bar);card.append(box,el('small','',quantity(mm,' mm',1)));hourList.append(card)}
 dayList.replaceChildren();
 for(const d of daily(series)){const row=el('div','wx-day'),sky=d.codes.includes('storm')?'storm':d.codes.includes('rain')?'rain':d.codes.includes('drizzle')?'drizzle':d.codes[Math.floor(d.codes.length/2)]||'unknown';let today=fmt(d.date,{day:'2-digit',month:'2-digit'})===fmt(now,{day:'2-digit',month:'2-digit'});row.append(el('span','',today?'Hoje (restante)':fmt(d.date,{weekday:'short',day:'2-digit',month:'2-digit'})),el('span','wx-icon',symbols[sky][1]),el('strong','',d.temps.length?num(Math.min(...d.temps))+'° / '+num(Math.max(...d.temps))+'°':'—'),el('small','',d.known?(d.estimated||d.covered<24?'~ ':'')+num(d.rain,1)+' mm':'—'));dayList.append(row)}
 status.textContent=demo?'Dados fictícios para testar a interface.':'Modelo atualizado: '+fmt(data.properties.meta.updated_at,{day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'})+' • horários locais'+(data.portal_retrieved_at?' • consulta: '+fmt(data.portal_retrieved_at,{hour:'2-digit',minute:'2-digit'}):'');
}
function demo(){let start=Math.floor(Date.now()/H)*H,k=picker.value,codes={sun:'clearsky_day',partly:'partlycloudy_day',night:'clearsky_night',cloud:'cloudy',rain:'rain',drizzle:'lightrain',storm:'rainandthunder',fog:'fog',wind:'cloudy',snow:'snow','partly-night':'partlycloudy_night',sleet:'sleet'};let ts=Array.from({length:168},(_,i)=>({time:new Date(start+i*H).toISOString(),data:{instant:{details:{air_temperature:k==='snow'?0:23+Math.sin(i/5)*4,relative_humidity:78,wind_speed:k==='wind'?18:4.5,air_pressure_at_sea_level:1012}},next_1_hours:{summary:{symbol_code:codes[k]},details:{precipitation_amount:['rain','storm','drizzle','snow','sleet'].includes(k)?Math.max(0,Math.sin(i/4)+.6)*(k==='storm'?4:k==='drizzle'?.3:1):0}}}}));render({properties:{timeseries:ts,meta:{updated_at:new Date().toISOString()}}},true)}
let seq=0;async function refresh(){let id=++seq;if(mode.value==='demo'){notice.textContent='MODO DEMONSTRAÇÃO — valores fictícios, não utilize para decisões meteorológicas.';demo();return}notice.textContent='Consultando previsão…';status.textContent='Carregando';$('wx-temp').textContent='—';$('wx-condition').textContent='Carregando';$('wx-time').textContent='';$('wx-name').textContent=city.selectedOptions[0].textContent;scene.dataset.sky='unknown';for(const k of ['wx-humidity','wx-wind','wx-pressure','wx-rain'])$(k).textContent='—';hourList.replaceChildren();dayList.replaceChildren();try{let res=await fetch('/tempo-api.php?city='+encodeURIComponent(city.value),{signal:AbortSignal.timeout(15000),cache:'no-store'});let data=await res.json();if(id!==seq)return;if(!res.ok)throw Error(data.message||'Previsão indisponível');render(data);notice.textContent=(data.portal_stale?'Dados em cache; atualização indisponível. Confira o horário. ': '')+(data.portal_deprecated?'Versão da fonte em descontinuação. ': '')+'Previsão por modelo regional (~9 km), não radar em tempo real.'}catch(e){if(id!==seq)return;notice.textContent='Previsão real indisponível: '+e.message+' Você pode testar o modo demonstração.';status.textContent='Sem dados atuais';$('wx-condition').textContent='Indisponível';}}
city.addEventListener('change',refresh);picker.addEventListener('change',()=>{mode.value='demo';refresh()});mode.addEventListener('change',refresh);$('wx-refresh').addEventListener('click',refresh);const q=new URLSearchParams(location.search).get('cidade');if(q&&[...city.options].some(o=>o.value===q))city.value=q;refresh();
})();
