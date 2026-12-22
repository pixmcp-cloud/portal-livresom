const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert'),path=require('path');
const source=fs.readFileSync(path.join(__dirname,'..','portal-comentarios-qa','reaction-picker.js'),'utf8');
const css=fs.readFileSync(path.join(__dirname,'..','portal-comentarios-qa','thread.css'),'utf8');
async function run(){
 const b=await chromium.launch({...(process.env.CHROMIUM_BIN?{executablePath:process.env.CHROMIUM_BIN}:{}),headless:true,args:['--no-sandbox']});
 for(const prior of [true,false]){
  const context=await b.newContext({viewport:{width:360,height:780},hasTouch:true,isMobile:true,reducedMotion:'reduce'});
  await context.addInitScript(prior=>{
   window.__vibes=[];window.__clicks=[];window.__reaction='';window.__allowVibration=prior;
   Object.defineProperty(navigator,'vibrate',{configurable:true,value:ms=>{
     const ok=window.__allowVibration&&navigator.userActivation.hasBeenActive;window.__vibes.push({ms,ok});return ok;
   }});
   class FakeAudio {constructor(){this.state='running';this.sampleRate=48000;this.destination={};}
     resume(){this.state='running';return Promise.resolve();}
     createBuffer(c,n,r){let data=new Float32Array(n);return {data,getChannelData:()=>data};}
     createBufferSource(){const o={buffer:null,connect(){},start(){window.__clicks.push({peak:Math.max(...o.buffer.data.map(Math.abs)),length:o.buffer.data.length})}};return o;}
   }
   window.AudioContext=FakeAudio;
  },prior);
  const page=await context.newPage();await page.goto('about:blank');await page.setContent('<meta name="viewport" content="width=device-width, initial-scale=1"><style>body{height:200vh}#like{position:absolute;top:360px;left:18px;width:44px;height:44px}</style><button id="other">Ativar</button><button id="like">Curtir</button>');
  await page.evaluate(()=>{window.addEventListener('touchend',()=>{setTimeout(()=>window.__allowVibration=true,5)},{capture:true});});await page.addStyleTag({content:css});await page.addScriptTag({content:source});
  await page.evaluate(()=>window.LivreSomReactions.bind(document.querySelector('#like'),()=>window.__reaction,v=>window.__reaction=v));
  const cdp=await context.newCDPSession(page);
  if(prior)await page.touchscreen.tap(25,18);
  const rect=await page.locator('#like').boundingBox();const x=rect.x+rect.width/2,y=rect.y+rect.height/2;
  await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
  await page.waitForTimeout(530);
  assert(await page.locator('.plc-reaction-picker').isVisible(),'picker not visible');
  const before=await page.evaluate(()=>window.scrollY);
  for(const dx of [48,92,136,180,224,275]){
    await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:Math.min(355,x+dx),y:y-15}]});
    await page.waitForTimeout(75);
  }
  await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await page.waitForTimeout(130);
  const res=await page.evaluate(()=>({vibes:window.__vibes,clicks:window.__clicks,reaction:window.__reaction,scroll:window.scrollY}));
  console.log(JSON.stringify({prior,...res}));
  assert.equal(res.reaction,'angry'); assert.equal(res.scroll,before);assert(res.vibes.some(v=>v.ok&&v.ms>=48),'no accepted haptic');assert(res.clicks.length>0&&res.clicks.every(x=>x.peak>0.2&&x.peak<0.35),'audio too quiet or clipping');
  if(prior){assert(res.vibes.filter(v=>v.ok).length>=5,'missing pulses across icons');assert(res.clicks.length>=5,'missing clicks');}
  else {assert(res.vibes.some(v=>!v.ok),'missing forced denied-before-release coverage');assert(res.vibes.at(-1).ok&&res.vibes.at(-1).ms===55,'first release haptic not accepted');}
  await context.close();
 }
 await b.close();console.log('PASS haptic per icon, first-gesture retry, click amplitude, reduced motion, no scroll or early commit');
}
run().catch(e=>{console.error(e);process.exit(1)})
