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
# reconcile: remote shows/agenda must match pre-edit base or stop
import hashlib
BASE_MD5={"shows.html":"6bf4d878ee","agenda.html":"028a4e568d"}
for f in ["shows.html","agenda.html"]:
 remote=fetch(f,head); md5=hashlib.md5(remote).hexdigest()[:10]
 print(f,"remoto",len(remote),md5)
 assert md5==BASE_MD5[f], f"main avancou em {f}: {md5} != base {BASE_MD5[f]} - reconciliar manualmente"
# log merge: append only audit entry to remote log
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2026-12-28 06:45 (Brasília) — Auditoria diária completa (Muse)"
if marker in remote_log: print("JA REGISTRADO"); sys.exit(0)
local_log=(BASE/"LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
entry=local_log[local_log.index(marker):].strip("\n")
merged=(remote_log.rstrip("\n")+"\n\n"+entry+"\n").encode("utf-8")
files={"shows.html":(BASE/"shows.html").read_bytes(),"agenda.html":(BASE/"agenda.html").read_bytes(),"LOG-MESTRE-PORTAL.md":merged,
"sync-check-auditoria-20261228.py":(BASE/"sync-check-auditoria-20261228.py").read_bytes(),
"auditoria-20261228-checks.py":(BASE/"auditoria-20261228-checks.py").read_bytes(),
"push-auditoria-20261228.py":Path(__file__).read_bytes()}
tree_sha=req("GET",f"{API}/git/commits/{head}")["tree"]["sha"]
tree=[]
for path,data in files.items():
 blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]})
newtree=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree})
commit=req("POST",API+"/git/commits",{"message":"Auditoria diária 28/12/2026: shows/agenda atualizados para segunda (28), eventos de 27/12 removidos, Log Mestre","tree":newtree["sha"],"parents":[head]})
print("commit",commit["sha"]); print(req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged)
