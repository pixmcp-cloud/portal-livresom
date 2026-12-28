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
slugs=["lele-villar-volta-brasil-russia-seis-brasileiros-russo-extraditado","paraguai-enchentes-28-mortos-51-mil-evacuados-rio-recorde-1983","dolar-sobe-567-ibovespa-cai-1-por-cento-focus-piora-inflacao-pib"]
imgs=["brasil-mundo-lele-villar-volta-russia-futebol-areia-20261228-1200.webp","brasil-mundo-paraguai-enchentes-rio-paraguai-assuncao-20261228-1200.webp","brasil-mundo-dolar-sobe-567-ibovespa-focus-20261228-1200.webp"]
head=req("GET",API+"/git/ref/heads/main")["object"]["sha"]; print("main",head)
# Reconciliação com avanço simultâneo: brasil-mundo/área não podem ter mudado;
# sitemap e Log são fundidos sobre a versão remota atual.
remote_bm=fetch("brasil-mundo.json",head).decode("utf-8")
if any(s in remote_bm for s in slugs): print("JA PUBLICADO"); sys.exit(3)
local_bm=json.loads((BASE/"brasil-mundo.json").read_text(encoding="utf-8"))
remote_items=json.loads(remote_bm)
if [x["slug"] for x in local_bm[3:]] != [x["slug"] for x in remote_items]:
    print("CATALOGO REMOTO DIVERGE - reconciliar manualmente"); sys.exit(2)
remote_area=fetch("brasil-e-mundo.html",head).decode("utf-8")
local_area=(BASE/"brasil-e-mundo.html").read_text(encoding="utf-8")
# área local = remota + 3 cards no topo da lista; se o restante divergir, aborta
import re
stripped=re.sub(r'      <article class="bm-card" data-cat="(?:brasil|mundo|economia)" data-dia="2026-12-28" data-slug="(?:'+'|'.join(slugs)+r')">.*?</article>\n?', '', local_area, flags=re.S)
if stripped != remote_area:
    print("AREA REMOTA DIVERGE - reconciliar manualmente"); sys.exit(2)
# sitemap: remoto atual + minhas 3 URLs (se ainda não estiverem)
sm=fetch("sitemap.xml",head).decode("utf-8"); add=""
for s in slugs:
    u=f"https://portal.livresom.com/brasil-e-mundo/{s}.html"
    if u not in sm:
        add+=(f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n"
              f"    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n")
if add: sm=sm.replace("</urlset>",add+"</urlset>",1)
merged={"sitemap.xml":sm.encode("utf-8")}
# Log: remoto atual + minha entrada (se ainda não estiver)
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
local_log=(BASE/"LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
marker="## 2026-12-28 12:00 (Brasília) — Brasil e Mundo: 3 matérias novas (Muse)"
if marker not in remote_log:
    _seg=local_log[local_log.index("\n"+marker):]
    _nxt=_seg.find("\n## ",10)
    entry=_seg if _nxt<0 else _seg[:_nxt]
    merged["LOG-MESTRE-PORTAL.md"]=(remote_log.rstrip("\n")+"\n"+entry).encode("utf-8")
else:
    merged["LOG-MESTRE-PORTAL.md"]=remote_log.encode("utf-8")
# fontes-links: fundir sobre remoto (minhas 3 chaves novas)
remote_fontes=json.loads(fetch("fontes-links.json",head).decode("utf-8"))
local_fontes=json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8"))
def _links(d): return d.get("links",d) if isinstance(d,dict) else d
rl, ll = _links(remote_fontes), _links(local_fontes)
if isinstance(rl,dict) and isinstance(ll,dict):
    for k in ["LELE2026-01","LELE2026-02","PARAGUAI2026-04","PARAGUAI2026-05","DOLAR2026-01","FOCUS2026-01"]: rl[k]=ll[k]
    merged["fontes-links.json"]=(json.dumps(remote_fontes,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
print("reconciliado sobre",head)
commit=req("GET",f"{API}/git/commits/{head}"); tree_sha=commit["tree"]["sha"]
files=[f"brasil-e-mundo/{s}.html" for s in slugs]+[f"images/{i}" for i in imgs]+[f"audios/{s}.mp3" for s in slugs]+["brasil-mundo.json","brasil-e-mundo.html","sitemap.xml","LOG-MESTRE-PORTAL.md","fontes-links.json","artigos-1200-20261228.py","artigos-1200-20261228-dados.py","sync-check-brasil-mundo-1200-20261228.py","push-brasil-e-mundo-1200-20261228.py"]
tree=[]
for f in files:
    data=merged.get(f) or (BASE/f).read_bytes()
    blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    tree.append({"path":f,"mode":"100644","type":"blob","sha":blob["sha"]})
    print(f,len(data),blob["sha"][:10])
newtree=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree})
newcommit=req("POST",API+"/git/commits",{"message":"Brasil e Mundo 12h 28/12/2026: 3 matérias novas (Lelê Villar volta ao Brasil após 17 meses presa na Rússia, enchentes no Paraguai deixam 28 mortos e mais de 51 mil evacuados, dólar sobe a R$ 5,67 e Ibovespa cai mais de 1% com Focus piorando inflação e PIB)","tree":newtree["sha"],"parents":[head]})
print("commit",newcommit["sha"])
upd=req("PATCH",API+"/git/refs/heads/main",{"sha":newcommit["sha"],"force":False})
print("ref",upd["object"]["sha"])
(BASE/".tmp-brasil-mundo-1200-20261228/commit-sha.txt").write_text(newcommit["sha"])
