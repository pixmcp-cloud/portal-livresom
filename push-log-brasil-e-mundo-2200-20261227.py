import sys,urllib.request,json,base64
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
BASE=Path.home()/"workspace/portal-livresom"; API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m,u,data=None):
 r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
 if data: r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
 with urllib.request.build_opener().open(r,timeout=180) as x: return read_json_response(x)
def fetch(f,ref):
 c=req("GET",f"{API}/contents/{f}?ref={ref}")
 return base64.b64decode(c["content"]) if c.get("content") else base64.b64decode(req("GET",f"{API}/git/blobs/{c['sha']}")["content"])
head=req("GET",API+"/git/ref/heads/main")["object"]["sha"]; print("main",head)
remote=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="- Conferência ao vivo da rodada das 22h (commit `5d135dd26e77`"
if marker in remote: print("JA REGISTRADO"); sys.exit(0)
local=(BASE/"LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
entry=local[local.index(marker):].strip("\n")
merged=(remote.rstrip("\n")+"\n"+entry+"\n").encode("utf-8")
tree_sha=req("GET",f"{API}/git/commits/{head}")["tree"]["sha"]
blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(merged).decode(),"encoding":"base64"})
blob2=req("POST",API+"/git/blobs",{"content":base64.b64encode(Path(__file__).read_bytes()).decode(),"encoding":"base64"})
newtree=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":[{"path":"LOG-MESTRE-PORTAL.md","mode":"100644","type":"blob","sha":blob["sha"]},{"path":"push-log-brasil-e-mundo-2200-20261227.py","mode":"100644","type":"blob","sha":blob2["sha"]}]})
commit=req("POST",API+"/git/commits",{"message":"Log Mestre: conferência ao vivo Brasil e Mundo 22h 27/12/2026","tree":newtree["sha"],"parents":[head]})
print("commit",commit["sha"]); print(req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})["object"]["sha"])
