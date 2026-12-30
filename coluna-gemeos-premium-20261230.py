#!/usr/bin/env python3
# Coluna 05 gêmeos premium: timeline + cards prefeitos azul Gaivota / verde Arroio
import base64,json,subprocess,sys,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
BASE=Path.home()/"workspace/portal-livresom"
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m,u,data=None):
 r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json");r.add_header("X-GitHub-Api-Version","2022-11-28")
 if data:r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
 try:
  with urllib.request.build_opener().open(r,timeout=300) as x:return x.status,read_json_response(x)
 except urllib.error.HTTPError as e:
  try:return e.code,read_json_response(e)
  except Exception:return e.code,{}
def fetch(f,ref):
 st,c=req("GET",f"{API}/contents/{f}?ref={ref}");assert st==200,(f,st)
 if c.get("content"):return base64.b64decode(c["content"])
 st,b=req("GET",f"{API}/git/blobs/{c['sha']}");assert st==200
 return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main");HEAD=ref["object"]["sha"];print("main",HEAD)
html=fetch("maikon/coluna-05-aniversario-dos-balnearios-gemeos.html",HEAD).decode()
fontes=json.loads(fetch("fontes-links.json",HEAD))
log=fetch("LOG-MESTRE-PORTAL.md",HEAD).decode()
Path("/tmp/gemeos-HEAD.txt").write_text(HEAD)

CSS="""<style>
.gm-tl{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:16px 0 26px}
.gm-tl div{border-radius:16px;padding:16px;color:#fff;box-shadow:0 10px 24px rgba(0,0,0,.25)}
.gm-tl b{display:block;font-size:1.3rem;margin-bottom:6px}
.gm-azul{background:linear-gradient(145deg,#0b3d91,#1d6fd1)} .gm-verde{background:linear-gradient(145deg,#065f46,#16a34a)}
.gm-ouro{background:linear-gradient(145deg,#92400e,#d4af37);color:#1a1200!important}
.gm-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:14px 0 28px}
.gm-card{border-radius:18px;overflow:hidden;color:#fff;box-shadow:0 12px 28px rgba(0,0,0,.28)}
.gm-card img{width:100%;height:250px;object-fit:cover;object-position:top center;display:block;background:#111}
.gm-semfoto{height:250px;display:flex;align-items:center;justify-content:center;font-size:4rem;font-weight:900;background:rgba(0,0,0,.35)}
.gm-card .gm-in{padding:14px 16px 16px}
.gm-mandato{display:inline-block;background:rgba(255,255,255,.92);color:#111;font-weight:900;border-radius:999px;padding:3px 12px;font-size:.92rem;margin-bottom:8px}
.gm-card h3{margin:0 0 4px;font-size:1.22rem;line-height:1.2;color:#fff}
.gm-card p{margin:0;font-size:.95rem;opacity:.94}
.gm-cred{font-size:.78rem;opacity:.8;margin-top:8px!important}
.gm-h{font-size:clamp(24px,4vw,34px);margin:34px 0 4px}
@media(max-width:640px){.gm-grid,.gm-tl{grid-template-columns:1fr}.gm-card img,.gm-semfoto{height:290px}}
</style>"""
def card(nome,mandato,partido,img,cred,cls):
 foto=f'<img src="/images/prefeitos-gemeos/{img}" alt="{nome}" loading="lazy">' if img else f'<div class="gm-semfoto">{nome[0]}</div>'
 return f'<article class="gm-card {cls}">{foto}<div class="gm-in"><span class="gm-mandato">{mandato}</span><h3>{nome}</h3><p>{partido}</p><p class="gm-cred">Foto: {cred}</p></div></article>'
gaivota=[
 ("Everaldo João Ferreira","1997–2000 · 1º prefeito","PDT — eleito em 3 de outubro de 1996","gaivota-everaldo-joao-ferreira.jpg","Os Corretores Podcast/divulgação"),
 ("Valcir Ferreira Pereira","2001–2004","PFL","gaivota-valcir-ferreira-pereira.jpg","TSE/divulgação"),
 ("Adroaldo Tiscoski","2005–2008","PP","gaivota-adroaldo-tiscoski.jpg","TSE/divulgação"),
 ("João Alberto Bonamigo","2009–2012","PMDB","gaivota-joao-alberto-bonamigo.jpg","TSE/divulgação"),
 ("Ronaldo Pereira da Silva","2013–2016 e 2017–2020","PP — dois mandatos seguidos","gaivota-ronaldo-pereira-da-silva.jpg","Prefeitura de Balneário Gaivota/divulgação"),
 ("Everaldo dos Santos, o Kekinha","2021–2024 e 2025–2028","PSDB — reeleito, prefeito atual","gaivota-everaldo-dos-santos-kekinha.jpg","Prefeitura de Balneário Gaivota/ASSECOM"),
]
arroio=[
 ("José Hélio Borges, o Juca","1997–2000 · 1º prefeito","PPB — o Centro Administrativo leva o nome dele","arroio-jose-helio-borges.jpg","TSE/divulgação"),
 ("Paulo Pedroso Vitor","2001–2004 e 2005–2008","PMDB — dois mandatos seguidos","arroio-paulo-pedroso-vitor.jpg","TSE/divulgação"),
 ("Evandro Scaini","2009–2012, 2013–2016, 2021–2024 e 2025–2026","Quatro vezes eleito; renunciou em 31 de março de 2026","arroio-evandro-scaini.jpg","Prefeitura de Balneário Arroio do Silva/divulgação"),
 ("Juscelino da Silva Guimarães, o Mineiro","2017–2020","PSD","arroio-juscelino-guimaraes-mineiro.jpg","TSE/divulgação"),
 ("Jorge Luiz Freitas","desde 31/03/2026","Vice eleito em 2024, assumiu com a renúncia de Scaini — prefeito atual","arroio-jorge-luiz-freitas.jpg","Prefeitura de Balneário Arroio do Silva/divulgação"),
]
# só usa foto se arquivo existe
def prep(lista):
 out=[]
 for n,m,p,img,c in lista:
  exists=(BASE/"images/prefeitos-gemeos"/img).exists()
  out.append((n,m,p,img if exists else None,c if exists else "arquivo da Prefeitura"))
 return out
bloco=CSS+"""
<h2 class="gm-h">A linha do tempo dos gêmeos</h2>
<div class="gm-tl">
<div class="gm-verde"><b>20/09/1988</b>Arroio do Silva vira distrito de Araranguá (Lei Municipal 1.128).</div>
<div class="gm-azul"><b>30/08/1990</b>Gaivota vira distrito de Sombrio (Lei Municipal 770).</div>
<div class="gm-verde"><b>Dezembro de 1995</b>Plebiscito no Arroio: comissão de 14 moradores e a comunidade vota “sim”.</div>
<div class="gm-ouro"><b>29/12/1995</b>Nascem os gêmeos: Gaivota pela Lei 10.054 e Arroio pela Lei 10.055.</div>
<div class="gm-ouro"><b>01/01/1997</b>Os dois municípios são instalados, com prefeitura e Câmara próprias.</div>
<div class="gm-azul"><b>29/12/2026</b>31 anos: bolo de 31 metros na Gaivota e bolo-barco no Arroio.</div>
</div>
<h2 class="gm-h">🔵 Quem governou Balneário Gaivota</h2>
<p>Seis prefeitos desde a emancipação, em azul:</p>
<div class="gm-grid">"""+"".join(card(*x,"gm-azul") for x in prep(gaivota))+"""</div>
<h2 class="gm-h">🟢 Quem governou Balneário Arroio do Silva</h2>
<p>Cinco prefeitos desde a emancipação, em verde:</p>
<div class="gm-grid">"""+"".join(card(*x,"gm-verde") for x in prep(arroio))+"""</div>
<p>Repare na coincidência: os dois primeiros prefeitos, os dois primeiros mandatos, as duas primeiras Câmaras — tudo começou no mesmo dia. E quase três décadas depois, os gêmeos seguem vizinhos de areia, dividindo a mesma data de aniversário e a mesma história de luta para virar cidade.</p>
"""
assert "gm-grid" not in html
html=html.replace('<p class="cl-assina">',bloco+'<p class="cl-assina">',1)
# fontes novas
novas={
 "GEMEOS2026-05":("Prefeitura de Balneário Gaivota — Ex-Prefeitos","https://balneariogaivota.sc.gov.br/a-prefeitura/ex-prefeitos/"),
 "GEMEOS2026-06":("Prefeitura de Balneário Arroio do Silva — Jubileu de Prata e gestores","https://arroiodosilva.sc.gov.br/noticia-643458/"),
 "GEMEOS2026-07":("Diário Oficial dos Municípios — posse de Jorge Luiz Freitas em 31/03/2026","https://diariomunicipal.sc.gov.br/?r=site/portal&q=%2A%3A%2A+entidade%3A%22C%C3%A2mara+de+Vereadores+de+Balne%C3%A1rio+Arroio+do+Silva%22+&id=&categoria=&dataInicial=&dataFinal=&excluiTermos=&codigoEntidade=6700&AtoASolrDocument_page=3"),
}
lis=""
for k,(t,u) in novas.items():
 if k not in fontes["links"]:
  fontes["links"][k]={"criado":"2026-12-30","materia":"coluna-05-aniversario-dos-balnearios-gemeos","titulo":t,"url":u}
 lis+=f'<li><span class="pl-fonte-titulo">{t}</span><br><a href="https://fonte.livresom.com/{k}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{k}</a></li>'
html=html.replace("</ul></section>",lis+"</ul></section>",1)
for marca in ("&lt;style","&lt;div","inteligência artificial","Jorge Luiz\""):
 assert marca not in html,marca
assert html.count('name="portal:audio"')==1
(BASE/"maikon/coluna-05-aniversario-dos-balnearios-gemeos.html").write_text(html)
Path("/tmp/gemeos-fontes.json").write_text(json.dumps(fontes,ensure_ascii=False,indent=2)+"\n")
Path("/tmp/gemeos-log-remoto.md").write_text(log)
print("html",len(html),"cards",html.count("gm-card gm-"))
