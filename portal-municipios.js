/* Contrato único municipal A03.1. Associações secundárias são editoriais explícitas; não inferir por palavras do título. */
(function(root){'use strict';
const api=(function municipalFactory(slugs) {
 const allowed=new Set(slugs);
 function key(s){let k=String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim().replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"");k=({"balneario-gaivota":"gaivota","balneario-arroio-do-silva":"arroio-do-silva","torres-rs":"torres"})[k]||k;return allowed.has(k)?k:""}
 function keys(r){return [...new Set([r.cidade_key,r.cidade,r.data_city,...(Array.isArray(r.cidades_keys)?r.cidades_keys:[])].map(key).filter(Boolean))]}
 function belongs(r,k){return k==="todas"||keys(r).includes(key(k))}
 function url(r){return (r.pagina_raiz?"/":"/noticias/")+r.slug+".html"}
 function related(a,records){let own=keys(a),shared=x=>keys(x).some(k=>own.includes(k)),cat=x=>!!a.categoria_key&&x.categoria_key===a.categoria_key;return records.filter(x=>x.slug!==a.slug&&!x.pagina_raiz).slice().sort((x,y)=>((shared(y)?2:0)+(cat(y)?1:0))-((shared(x)?2:0)+(cat(x)?1:0))||((y.data+" "+(y.hora||"00:00")).localeCompare(x.data+" "+(x.hora||"00:00")))||x.slug.localeCompare(y.slug)).slice(0,3)}
 return {key,keys,belongs,url,related};
})(["ararangua","arroio-do-silva","gaivota","criciuma","ermo","jacinto-machado","maracaja","meleiro","morro-grande","passo-de-torres","praia-grande","santa-rosa-do-sul","sao-joao-do-sul","sombrio","timbe-do-sul","torres","turvo"]);
if(typeof module==='object'&&module.exports)module.exports=api;else root.PortalMunicipios=api;
})(typeof globalThis==='object'?globalThis:this);
