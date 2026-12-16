(()=>{'use strict';
const form=document.querySelector('#ls-profile-form');if(!form)return;
const theme=form.querySelector('[name=theme]'),saved=form.dataset.savedTheme;
let local='light';try{local=localStorage.getItem('portal-livresom-theme')||'light'}catch{}
const valid=v=>['light','dark','diversity'].includes(v);
function apply(v){if(valid(v))document.documentElement.dataset.portalTheme=v}
theme.value=valid(saved)?saved:(valid(local)?local:'light');apply(theme.value);
if(form.dataset.saved==='1'){try{localStorage.setItem('portal-livresom-theme',theme.value)}catch{}}
theme.addEventListener('change',()=>apply(theme.value));
const file=form.querySelector('[name=photo]'),data=form.querySelector('[name=photo_data]'),preview=document.getElementById('ls-profile-photo'),msg=document.getElementById('ls-photo-message'),submit=form.querySelector('[type=submit]');
let pending=0;
file.addEventListener('change',async()=>{const seq=++pending;data.value='';msg.textContent='';const f=file.files[0];if(!f){submit.disabled=false;return}
submit.disabled=true;let url;
try{if(f.size>20000000)throw Error();url=URL.createObjectURL(f);const img=new Image();img.src=url;await img.decode();if(seq!==pending)return;const c=document.createElement('canvas');const scale=Math.min(1,320/Math.max(img.width,img.height));c.width=Math.max(1,Math.round(img.width*scale));c.height=Math.max(1,Math.round(img.height*scale));const ctx=c.getContext('2d');ctx.fillStyle='#fff';ctx.fillRect(0,0,c.width,c.height);ctx.drawImage(img,0,0,c.width,c.height);const jpeg=c.toDataURL('image/jpeg',0.84);data.value=jpeg.split(',')[1];file.value='';preview.src=jpeg;preview.hidden=false;msg.textContent='Foto pronta para salvar.';}catch{if(seq===pending){file.value='';msg.textContent='Não foi possível preparar essa imagem. Escolha uma foto válida.'}}finally{if(url)URL.revokeObjectURL(url);if(seq===pending)submit.disabled=false}
});
})();