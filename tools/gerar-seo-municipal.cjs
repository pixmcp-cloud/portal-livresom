'use strict';
// Geração incremental explícita: não publica, não toca artigos, feeds ou layout da home.
const fs=require('node:fs'),path=require('node:path'),root=path.join(__dirname,'..'),M=require('../portal-municipios.js');
const read=p=>fs.readFileSync(path.join(root,p),'utf8').replace(/\r\n/g,'\n');
const cities=JSON.parse(read('cidades.json')).cidades,data=JSON.parse(read('noticias.json'));
const cityHtml=read('cidades.html');
// Reuse the official tracking block; fail closed if the parent lost it.
const gaBlocks=[...cityHtml.matchAll(/<!-- Google tag \(gtag\.js\) -->\n<script async src="https:\/\/www\.googletagmanager\.com\/gtag\/js\?id=(G-[A-Z0-9]+)"><\/script>\n<script>[^<]*<\/script>\n/g)];
if(gaBlocks.length!==1 || !gaBlocks[0][0].includes("gtag('config', '"+gaBlocks[0][1]+"');"))throw Error('Bloco GA4 oficial de Cidades ausente, duplicado ou inconsistente');
const ga=gaBlocks[0][0];

const header=cityHtml.match(/<header class="masthead">[\s\S]*?<\/header>/)?.[0];
if(!header)throw Error('Cabeçalho de cidades ausente');
const footer=cityHtml.match(/<footer class="footer">[\s\S]*?<\/footer>/)?.[0]||"<footer class=\"footer\"><div class=\"logo-row\"><p class=\"footer-logo\"><img src=\"/logo-portal.webp?v=20261210-identidade-final2\" alt=\"Portal LivreSom\" style=\"display:block;width:min(440px,85vw);height:auto;margin:auto\"></p></div></footer>";
const esc=s=>String(s??"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;");
function page(c,records){let list=records.filter(r=>!r.fixado&&M.belongs(r,c.slug)) /* fixada só no feed principal (Maikon 14/12/2026 21:17) */.sort((a,b)=>(b.data+" "+(b.hora||"00:00")).localeCompare(a.data+" "+(a.hora||"00:00"))||a.slug.localeCompare(b.slug));let title=`Notícias de ${c.nome} | Portal LivreSom`,desc=`Notícias de ${c.nome}, ${c.uf}: ${list.length} reportagens do Portal LivreSom sobre a cidade, os balneários do litoral sul e a região da AMESC, atualizadas em edições ao longo do dia.`,url=`https://portal.livresom.com/cidades/${c.slug}.html`;let ld=JSON.stringify({"@context":"https://schema.org","@type":"CollectionPage",name:title,description:desc,url:url,isPartOf:{"@type":"WebSite",name:"Portal LivreSom",url:"https://portal.livresom.com/"},about:{"@type":"City",name:c.nome,address:{"@type":"PostalAddress",addressRegion:c.uf,addressCountry:"BR"}}});let rows=list.map(r=>`<li><a href="${esc(M.url(r))}">${esc(r.titulo)}</a> · <time datetime="${esc(r.data)}">${esc(r.data.split("-").reverse().join("/"))}</time></li>`).join("\n");return `<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title)}</title><meta name="description" content="${esc(desc)}"><link rel="canonical" href="${url}"><meta name="robots" content="${list.length?"max-image-preview:large":"noindex,follow"}"><meta property="og:type" content="website"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:url" content="${url}"><meta property="og:image" content="https://portal.livresom.com/portal-compartilhar.jpg"><script type="application/ld+json">${ld}</script><link rel="icon" href="/favicon.png"><link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/cidades.css?v=1"><link rel="stylesheet" href="/portal-nav.css?v=1"><link rel="stylesheet" href="/portal-identidade.css?v=20261214-cabecalho1"><script src="/portal-identidade.js?v=20261214-cabecalho1"></script>${ga}</head><body>\n${header}\n<main class="cid-main"><section class="cid-panel"><p><a href="/">Início</a> / <a href="/cidades.html">Cidades</a></p><h1>Notícias de ${esc(c.nome)}</h1><p>${esc(desc)}</p><p><a href="/cidades.html?cidade=${c.slug}">Dados oficiais e filtro interativo de ${esc(c.nome)}</a></p><h2>Reportagens publicadas</h2>${list.length?`<ul>\n${rows}\n</ul>`:"<p>Não há reportagens diretamente associadas a este município no acervo atual.</p>"}</section></main>\n${footer}\n<script src="/portal-nav.js?v=15" defer></script></body></html>\n`}
function patchSitemap(site,cities,records){
 const wanted=new Set(cities.filter(c=>records.some(r=>M.belongs(r,c.slug))).map(c=>c.slug));
 const found=new Set();
 // Keep unrelated URLs, editorial ordering, and metadata byte-for-byte.
 const clean=site.replace(/^[ \t]*<url>\s*<loc>https:\/\/portal\.livresom\.com\/cidades\/([a-z-]+)\.html<\/loc>[\s\S]*?<\/url>[ \t]*\r?\n/gm,(entry,slug)=>{
  if(!wanted.has(slug)||found.has(slug))return '';
  found.add(slug);
  return entry;
 });
 const missing=[...wanted].filter(slug=>!found.has(slug)).sort();
 if(!missing.length)return clean;
 const extra=missing.map(slug=>`  <url>\n    <loc>https://portal.livresom.com/cidades/${slug}.html</loc>\n  </url>\n`).join("");
 if(!clean.includes('</urlset>'))throw Error('Sitemap principal sem fechamento urlset');
 return clean.replace('</urlset>',extra+'</urlset>');
}
const files=new Map(cities.map(c=>['cidades/'+c.slug+'.html',page(c,data)]));files.set('sitemap.xml',patchSitemap(read('sitemap.xml'),cities,data));
if(process.argv.includes('--check')){for(const [p,v] of files){if(read(p)!==v)throw Error('Desatualizado: '+p);}console.log('PASS arquivos municipais atualizados');}else{fs.mkdirSync(path.join(root,'cidades'),{recursive:true});for(const [p,v] of files)fs.writeFileSync(path.join(root,p),v);console.log('Arquivos municipais atualizados localmente; nenhuma publicação.');}
