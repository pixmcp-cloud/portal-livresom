#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
SLUG="balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica"
MSG = "23/12: IPTU Gaivota atualizado com texto oficial da Prefeitura (50/40/30, sem 55/60)"
ARQUIVOS=["LOG-MESTRE-PORTAL.md","noticias.json","feed.xml","sitemap.xml","sitemap-news.xml","home-audio.json",
 "cidades/gaivota.html","atualizar-iptu-oficial-20261223.py","push-iptu-oficial-20261223.py",
 f"noticias/{SLUG}.html",f"audios/{SLUG}-v4.mp3"]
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
status,ref=api("GET",f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}"); assert status==200
atual=ref["object"]["sha"]; print("main atual:",atual[:12])
status,commit=api("GET",f"/repos/{OWNER}/{REPO}/git/commits/{atual}"); tree_atual=commit["tree"]["sha"]
status,tree=api("GET",f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote={e["path"]:e["sha"] for e in tree["tree"] if e["type"]=="blob"}
assert gitsha((BASE/"index.html").read_bytes())==remote.get("index.html"),"index divergiu - reconciliar antes"
# log: adotar remoto + nossa entrada se faltar
status,conteudo=api("GET",f"/repos/{OWNER}/{REPO}/contents/LOG-MESTRE-PORTAL.md?ref=main")
log_remoto=base64.b64decode(conteudo["content"]).decode("utf-8")
log_local=(BASE/"LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
if "IPTU Gaivota atualizado com texto oficial" not in log_remoto:
    entrada=log_local[log_local.index("\n## 2026-12-23 16:56"):]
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
