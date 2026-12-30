import sys,urllib.request,json,base64,re
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
BASE=Path.home()/"workspace/portal-livresom";API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m,u,data=None):
 r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json");r.add_header("X-GitHub-Api-Version","2022-11-28")
 if data:r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
 with urllib.request.build_opener().open(r,timeout=300) as x:return read_json_response(x)
def fetch(f,ref):
 c=req("GET",f"{API}/contents/{f}?ref={ref}")
 return base64.b64decode(c["content"]) if c.get("content") else base64.b64decode(req("GET",f"{API}/git/blobs/{c['sha']}")["content"])
slug="whatsapp-animacoes-ano-novo-2027-confetes-neve-android-iphone"
head=req("GET",API+"/git/ref/heads/main")["object"]["sha"];print("main",head)
remote_bm=fetch("brasil-mundo.json",head).decode()
if slug in remote_bm:print("JA PUBLICADO");sys.exit(3)
local_bm=json.loads((BASE/"brasil-mundo.json").read_text());remote_items=json.loads(remote_bm)
assert [x["slug"] for x in local_bm[1:]]==[x["slug"] for x in remote_items],"catalogo diverge"
remote_area=fetch("brasil-e-mundo.html",head).decode();local_area=(BASE/"brasil-e-mundo.html").read_text()
stripped=re.sub(r'      <article class="bm-card" data-cat="mundo" data-dia="2026-12-30" data-slug="'+slug+r'">.*?</article>\n?','',local_area,flags=re.S)
assert stripped==remote_area,"area diverge"
sm=fetch("sitemap.xml",head).decode();u=f"https://portal.livresom.com/brasil-e-mundo/{slug}.html"
if u not in sm:sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
merged={"sitemap.xml":sm.encode()}
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode();local_log=(BASE/"LOG-MESTRE-PORTAL.md").read_text()
marker="## 2026-12-30 00:59 (Brasília) — Brasil e Mundo Tecnologia: WhatsApp animações de Ano Novo 2027 (Muse)"
if marker not in remote_log:
 seg=local_log[local_log.index("\n"+marker):];nxt=seg.find("\n## ",10);entry=seg if nxt<0 else seg[:nxt]
 merged["LOG-MESTRE-PORTAL.md"]=(remote_log.rstrip("\n")+"\n"+entry).encode()
else:merged["LOG-MESTRE-PORTAL.md"]=remote_log.encode()
remote_fontes=json.loads(fetch("fontes-links.json",head));local_fontes=json.loads((BASE/"fontes-links.json").read_text())
def links(d):return d.get("links",d)
for k in ["WHATSAPP2026-01","WHATSAPP2026-02"]:links(remote_fontes)[k]=links(local_fontes)[k]
merged["fontes-links.json"]=(json.dumps(remote_fontes,ensure_ascii=False,indent=2)+"\n").encode()
# coluna05 GA4: só se remoto ainda sem gtag
remote_col=fetch("maikon/coluna-05-aniversario-dos-balnearios-gemeos.html",head)
files=[f"brasil-e-mundo/{slug}.html","images/brasil-mundo-whatsapp-animacoes-ano-novo-2027-20261230-limpo.webp",f"audios/{slug}.mp3","brasil-mundo.json","brasil-e-mundo.html","sitemap.xml","LOG-MESTRE-PORTAL.md","fontes-links.json","whatsapp-ano-novo-20261230.py","whatsapp-ano-novo-20261230-dados.py","push-whatsapp-ano-novo-20261230.py","instagram/whatsapp-ano-novo-20261230/gerar-cards.py","instagram/whatsapp-ano-novo-20261230/legenda.txt","instagram/whatsapp-ano-novo-20261230/card-01-capa-limpo.jpg","instagram/whatsapp-ano-novo-20261230/card-02-limpo.jpg","instagram/whatsapp-ano-novo-20261230/card-03-limpo.jpg","instagram/whatsapp-ano-novo-20261230/story-limpo.jpg"]
if b"gtag" not in remote_col:files.append("maikon/coluna-05-aniversario-dos-balnearios-gemeos.html")
commit=req("GET",f"{API}/git/commits/{head}");tree=[]
for f in files:
 data=merged.get(f) or (BASE/f).read_bytes()
 blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 tree.append({"path":f,"mode":"100644","type":"blob","sha":blob["sha"]});print(f,len(data))
newtree=req("POST",API+"/git/trees",{"base_tree":commit["tree"]["sha"],"tree":tree})
newcommit=req("POST",API+"/git/commits",{"message":"Brasil e Mundo Tecnologia 30/12/2026 00:59: WhatsApp libera animações festivas de Ano Novo 2027 para Android e iPhone (confetes ao reagir com emoji, neve ao enviar floco, lotes pelo servidor, temporário) + reparo GA4 Coluna 05","tree":newtree["sha"],"parents":[head]})
print("commit",newcommit["sha"])
upd=req("PATCH",API+"/git/refs/heads/main",{"sha":newcommit["sha"],"force":False});print("ref",upd["object"]["sha"])
