/* Shared catalog for home, city pages, search and editorial labels. */
(function(root){
'use strict';
let pending=null, cached=null, loadedAt=0;
const ttl=60000;
function validate(d){
 const rows=Array.isArray(d)?d:d?.noticias;
 if(!Array.isArray(rows)||!rows.length||rows.some(r=>!r||typeof r.titulo!=='string'||!/^[a-z0-9-]+$/.test(r.slug)||!/^\d{4}-\d{2}-\d{2}$/.test(r.data))||new Set(rows.map(r=>r.slug)).size!==rows.length)throw Error('Catálogo inválido');
 return rows;
}
async function request(url){
 const res=await fetch(url,{cache:'no-cache',signal:AbortSignal.timeout(12000)});
 if(!res.ok)throw Error('Catálogo HTTP '+res.status);
 return validate(await res.json());
}
function load(){
 if(pending)return pending;
 if(cached&&Date.now()-loadedAt<ttl)return Promise.resolve(cached);
 pending=request('/noticias-feed.json').catch(()=>request('/noticias.json')).then(rows=>{cached=rows;loadedAt=Date.now();return rows}).finally(()=>{pending=null});
 return pending;
}
root.PortalNewsCatalog={load};
})(window);
