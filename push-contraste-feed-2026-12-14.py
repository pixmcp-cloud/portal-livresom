#!/usr/bin/env python3
# Feed sem colunista (so Seja colunista) + contraste anuncios rodape (Maikon 23:57)
import base64, hashlib, json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path(__file__).resolve().parent
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
core=['publicidade.json','portal-extras.js','gerar-portal.py','LOG-MESTRE-PORTAL.md',
 'patrocinador/fulano-exemplo.html','patrocinador/ciclano-exemplo.html','patrocinador/beltrano-exemplo.html',
 'push-contraste-feed-2026-12-14.py']+[f'banner-{s}-exemplo-20261214-v2{suf}.webp' for s in('fulano','ciclano','beltrano') for suf in('','-1200','-800')]
pages=sorted(str(p.relative_to(BASE)) for pat in('*.html','noticias/*.html','brasil-e-mundo/*.html','cidades/*.html','patrocinador/*.html') for p in BASE.glob(pat) if '/portal-extras.js?v=20261214-contraste1' in p.read_text(errors='replace'))
arquivos=core+[p for p in pages if p not in core]
def call(m,path,payload=None):
    req=urllib.request.Request(API+path,method=m,data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept","application/vnd.github+json");req.add_header("X-GitHub-Api-Version","2022-11-28")
    if payload is not None:req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github",allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req,timeout=120) as r:return read_json_response(r)
head=call("GET","/git/ref/heads/main")["object"]["sha"];print("main",head[:12],flush=True)
base_tree=call("GET",f"/git/commits/{head}")["tree"]["sha"]
remote={i["path"]:i["sha"] for i in call("GET",f"/git/trees/{base_tree}?recursive=1").get("tree",[]) if i["type"]=="blob"}
def blob_sha(d):return hashlib.sha1(b"blob "+str(len(d)).encode()+b"\0"+d).hexdigest()
skipped=[]
def upload(rel):
    data=(BASE/rel).read_bytes()
    if remote.get(rel)==blob_sha(data):return None
    if rel not in core:
        ok=remote.get(rel)==blob_sha(data.replace(b"/portal-extras.js?v=20261214-contraste1",b"/portal-extras.js?v=20261214-carrossel3sv2"))
        if not ok:skipped.append(rel);return None
    blob=call("POST","/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    return {"path":rel,"mode":"100644","type":"blob","sha":blob["sha"]}
with ThreadPoolExecutor(max_workers=10) as ex:results=list(ex.map(upload,arquivos))
tree=[r for r in results if r];print("blobs",len(tree),"pulados",skipped,flush=True)
if skipped:print("ABORTA divergencia");sys.exit(3)
if not tree:print("NADA");sys.exit(0)
if call("GET","/git/ref/heads/main")["object"]["sha"]!=head:print("ABORTA main avancou");sys.exit(2)
nt=call("POST","/git/trees",{"base_tree":base_tree,"tree":tree})["sha"]
commit=call("POST","/git/commits",{"message":"Publicidade: feed so Seja colunista + anuncios modelo do rodape com contraste alto","tree":nt,"parents":[head]})["sha"]
call("PATCH","/git/refs/heads/main",{"sha":commit,"force":False})
print("PUBLICADO",commit[:12],len(tree),"arquivos")
