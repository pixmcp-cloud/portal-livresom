import sys, urllib.request, json, base64
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(method,url,data=None):
    r=urllib.request.Request(url,method=method,data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(r,timeout=180) as resp: return read_json_response(resp)
def fetch(f,ref):
    c=req("GET",f"{API}/contents/{f}?ref={ref}")
    if c.get("content"): return base64.b64decode(c["content"])
    return base64.b64decode(req("GET",f"{API}/git/blobs/{c['sha']}")["content"])
head=req("GET",API+"/git/ref/heads/main")["object"]["sha"]; print("main",head)
slug="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
remote_art=fetch(f"noticias/{slug}.html",head).decode()
if "hr10:00" in remote_art: print("JA PUBLICADO"); sys.exit(3)
merged={}
# log merge
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode(); local_log=(BASE/"LOG-MESTRE-PORTAL.md").read_text()
marker="## 2027-01-02 10:00 (Brasília) — Edição das 10h"
if marker not in remote_log:
    seg=local_log[local_log.index("\n"+marker):]; merged["LOG-MESTRE-PORTAL.md"]=(remote_log.rstrip("\n")+"\n"+seg).encode()
# fontes merge
rf=json.loads(fetch("fontes-links.json",head)); lf=json.loads((BASE/"fontes-links.json").read_text())
def links(d): return d.get("links",d)
links(rf)["TEMPO2027-06"]=links(lf)["TEMPO2027-06"]
merged["fontes-links.json"]=(json.dumps(rf,ensure_ascii=False,indent=2)+"\n").encode()
# noticias: abort if remote differs from base except our slug fields - compare slugs order
rn=json.loads(fetch("noticias.json",head)); ln=json.loads((BASE/"noticias.json").read_text())
if [x["slug"] for x in rn]!=[x["slug"] for x in ln]: print("CATALOGO DIVERGE"); sys.exit(2)
commit=req("GET",f"{API}/git/commits/{head}"); tree_sha=commit["tree"]["sha"]
files=[f"noticias/{slug}.html",f"audios/{slug}-v24.mp3","noticias.json","feed.xml","home-audio.json","fontes-links.json","LOG-MESTRE-PORTAL.md","edicao-1000-20270102.py","push-edicao-1000-20270102.py","sitemap.xml"]+[f"cidades/{x.name}" for x in sorted((BASE/"cidades").glob("*.html"))]
# cidades derivados podem ter mudado com editorial_municipal
import subprocess
tree=[]
for f in files:
    data=merged.get(f) or (BASE/f).read_bytes()
    blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    tree.append({"path":f,"mode":"100644","type":"blob","sha":blob["sha"]}); print(f,len(data))
newtree=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree})
newcommit=req("POST",API+"/git/commits",{"message":"Edição 10h 02/01/2027: tempo atualizado, aviso amarelo do INMET até 23h59 em Sombrio e Balneário Gaivota (mesma URL)","tree":newtree["sha"],"parents":[head]})
print("commit",newcommit["sha"])
upd=req("PATCH",API+"/git/refs/heads/main",{"sha":newcommit["sha"],"force":False})
print("ref",upd["object"]["sha"])
