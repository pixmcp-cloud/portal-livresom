#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "23/12: Arroio 31 anos IRA, Lira Celeste Ararangua, Maracaja TCE contas 2025"
S1="balneario-arroio-silva-31-anos-29-dezembro-show-ira-praca-central"
S2="ararangua-lira-celeste-encerra-natal-das-avenidas-praca-hercilio-luz"
S3="maracaja-tce-recomenda-aprovacao-contas-2025-parecer-previo-220-2026"
ARQUIVOS=["LOG-MESTRE-PORTAL.md","noticias.json","feed.xml","sitemap.xml","sitemap-news.xml","home-audio.json","fontes-links.json","shows.html","agenda.html",
 "publicar-arroio-lira-20261223.py","publicar-maracaja-tce-20261223.py","push-arroio-lira-maracaja-20261223.py",
 "cidades/arroio-do-silva.html","cidades/ararangua.html","cidades/maracaja.html",
 f"noticias/{S1}.html",f"images/{S1}-20261223.webp",f"images/{S1}-aerea-20261223.webp",f"images/{S1}-20261223-og.jpg",f"audios/{S1}.mp3",
 f"noticias/{S2}.html",f"images/{S2}-20261223.webp",f"images/{S2}-20261223-og.jpg",f"images/{S2}-poster-20261223.jpg",f"audios/{S2}.mp3",
 "videos/lira-celeste-natal-avenidas-ararangua-20261223.mp4",
 f"noticias/{S3}.html",f"images/{S3}-20261223.webp",f"images/{S3}-20261223-og.jpg",f"audios/{S3}.mp3",
 "instagram/arroio-31-anos-ira-20261223/feed-arroio-31-anos-ira-20261223-limpo.jpg",
 "instagram/arroio-31-anos-ira-20261223/story-arroio-31-anos-ira-20261223-limpo.jpg",
 "instagram/arroio-31-anos-ira-20261223/legenda.txt",
 "instagram/lira-celeste-ararangua-20261223/feed-lira-celeste-ararangua-20261223-limpo.jpg",
 "instagram/lira-celeste-ararangua-20261223/story-lira-celeste-ararangua-20261223-limpo.jpg",
 "instagram/lira-celeste-ararangua-20261223/reel-lira-celeste-ararangua-20261223-limpo.mp4",
 "instagram/lira-celeste-ararangua-20261223/legenda.txt",
 "instagram/maracaja-tce-contas-20261223/feed-maracaja-tce-contas-20261223-limpo.jpg",
 "instagram/maracaja-tce-contas-20261223/story-maracaja-tce-contas-20261223-limpo.jpg",
 "instagram/maracaja-tce-contas-20261223/legenda.txt"]
def api(method,path,body=None):
    r=urllib.request.Request("https://api.github.com"+path,method=method)
    r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
    data=json.dumps(body).encode() if body is not None else None
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,data=data,timeout=300) as resp: return resp.status,read_json_response(resp)
    except urllib.error.HTTPError as e:
        try: return e.code,read_json_response(e)
        except Exception: return e.code,{}
def gitsha(d): return hashlib.sha1(b"blob "+str(len(d)).encode()+b"\0"+d).hexdigest()
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert len(dados)==530 and dados[1]["slug"]==S3 and dados[2]["slug"]==S2 and dados[3]["slug"]==S1
status,ref=api("GET",f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}"); assert status==200
atual=ref["object"]["sha"]; print("main atual:",atual[:12])
status,commit=api("GET",f"/repos/{OWNER}/{REPO}/git/commits/{atual}"); tree_atual=commit["tree"]["sha"]
status,tree=api("GET",f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote={e["path"]:e["sha"] for e in tree["tree"] if e["type"]=="blob"}
assert gitsha((BASE/"index.html").read_bytes())==remote.get("index.html"),"index divergiu"
# reconciliar Log: adotar remoto e anexar nossa entrada se faltar
status,conteudo=api("GET",f"/repos/{OWNER}/{REPO}/contents/LOG-MESTRE-PORTAL.md?ref=main")
log_remoto=base64.b64decode(conteudo["content"]).decode("utf-8")
log_local=(BASE/"LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
if "Arroio 31 anos/IRA!" not in log_remoto:
    entrada=log_local[log_local.index("\n## 2026-12-23 16:45"):]
    (BASE/"LOG-MESTRE-PORTAL.md").write_text(log_remoto.rstrip()+"\n"+entrada,encoding="utf-8")
    print("log reconciliado sobre remoto")
entries=[]
for rel in ARQUIVOS:
    p=BASE/rel; assert p.exists(),f"faltando {rel}"
    data=p.read_bytes()
    if gitsha(data)==remote.get(rel): print("sem mudança:",rel); continue
    status,blob=api("POST",f"/repos/{OWNER}/{REPO}/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert status==201,(rel,status,blob)
    entries.append({"path":rel,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob ok:",rel,len(data))
assert entries
status,nova=api("POST",f"/repos/{OWNER}/{REPO}/git/trees",{"base_tree":tree_atual,"tree":entries}); assert status==201,nova
status,novo=api("POST",f"/repos/{OWNER}/{REPO}/git/commits",{"message":MSG,"tree":nova["sha"],"parents":[atual]}); assert status==201,novo
status,_=api("PATCH",f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}",{"sha":novo["sha"]}); assert status==200,status
print("main atualizada para",novo["sha"])
