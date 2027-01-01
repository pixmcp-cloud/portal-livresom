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
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
local_log=(BASE/"LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
marker="- Conferência ao vivo financeiro 19h 01/01"
if marker in remote_log:
    print("JA REGISTRADO"); sys.exit(0)
entry=local_log[local_log.index(marker):]
merged_log=(remote_log.rstrip("\n")+"\n"+entry).encode("utf-8")
commit=req("GET",f"{API}/git/commits/{head}"); tree_sha=commit["tree"]["sha"]
files={"LOG-MESTRE-PORTAL.md":merged_log,
 "instagram/fila-publicacao.md":(BASE/"instagram/fila-publicacao.md").read_bytes(),
 "instagram/financeiro-20270101-19h/legenda.txt":(BASE/"instagram/financeiro-20270101-19h/legenda.txt").read_bytes(),
 "instagram/financeiro-20270101-19h/facebook.txt":(BASE/"instagram/financeiro-20270101-19h/facebook.txt").read_bytes(),
 "push-log-financeiro-20270101.py":(BASE/"push-log-financeiro-20270101.py").read_bytes()}
tree=[]
for f,data in files.items():
    blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    tree.append({"path":f,"mode":"100644","type":"blob","sha":blob["sha"]}); print(f,len(data))
newtree=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree})
newcommit=req("POST",API+"/git/commits",{"message":"Log financeiro 19h 01/01/2027: conferência ao vivo, Instagram pelo site após 429, Facebook publicado e story na fila","tree":newtree["sha"],"parents":[head]})
print("commit",newcommit["sha"])
upd=req("PATCH",API+"/git/refs/heads/main",{"sha":newcommit["sha"],"force":False})
print("ref",upd["object"]["sha"])
