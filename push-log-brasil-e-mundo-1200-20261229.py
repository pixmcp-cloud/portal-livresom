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
marker="## 2026-12-29 12:00 (Brasília) — Brasil e Mundo: 3 matérias novas (Muse)"
assert marker in remote_log and marker in local_log
# local = remoto + linha de conferência ao vivo no fim da minha entrada; fundir só essa linha
line=[l for l in local_log.splitlines() if l.startswith("- Conferência ao vivo da rodada das 12h") and "02af0714f2be" in l]
assert len(line)==1
if line[0] in remote_log:
    print("JA REGISTRADO"); sys.exit(3)
merged=(remote_log.rstrip("\n")+"\n"+line[0]+"\n").encode("utf-8")
commit=req("GET",f"{API}/git/commits/{head}"); tree_sha=commit["tree"]["sha"]
tree=[]
for f,data in [("LOG-MESTRE-PORTAL.md",merged),("push-log-brasil-e-mundo-1200-20261229.py",(BASE/"push-log-brasil-e-mundo-1200-20261229.py").read_bytes())]:
    blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    tree.append({"path":f,"mode":"100644","type":"blob","sha":blob["sha"]}); print(f,len(data))
newtree=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree})
newcommit=req("POST",API+"/git/commits",{"message":"Log Mestre: conferencia ao vivo Brasil e Mundo 12h 29/12/2026 (3 paginas 200 iguais ao local, zero vazamento, IndexNow 200)","tree":newtree["sha"],"parents":[head]})
print("commit",newcommit["sha"])
upd=req("PATCH",API+"/git/refs/heads/main",{"sha":newcommit["sha"],"force":False})
print("ref",upd["object"]["sha"])
