import base64,json,sys,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"; API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m,u,data=None):
    r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,timeout=300) as x: return x.status,read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code,read_json_response(e)
        except Exception: return e.code,{}
def fetch(f,ref):
    st,c=req("GET",f"{API}/contents/{f}?ref={ref}"); assert st==200
    if c.get("content"): return base64.b64decode(c["content"])
    st,b=req("GET",f"{API}/git/blobs/{c['sha']}"); assert st==200
    return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main"); head=ref["object"]["sha"]; print("main",head)
remote=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2027-01-01 06:45 (Brasília) — Auditoria diária: conferência ao vivo das correções (Muse)"
assert marker not in remote
entry=f"""{marker}
- Commit da auditoria: f8d5de36de2e sobre a main sincronizada 7beb4b2f1d6b (sem force push). Conferência ao vivo com cache furado e user-agent mobile, após a sincronização normal da Hostinger: agenda.html e shows.html 200 com MD5 igual ao local; agenda com validade 01/01/2027 e sem o card de 31/12; shows com grade conferida em 01/01/2027, aviso de sexta-feira (1º) e sem os eventos vencidos de 31/12. Auditoria encerrada sem erro novo conhecido dentro do escopo editorial. Sem gastos.
"""
merged=(remote.rstrip("\n")+"\n\n"+entry).encode("utf-8")
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged)
files={"LOG-MESTRE-PORTAL.md":merged,"push-log-auditoria-20270101.py":Path(__file__).read_bytes()}
st,ci=req("GET",f"{API}/git/commits/{head}"); tree=[]
for path,data in files.items():
    st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert st in (200,201); tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]})
st,nt=req("POST",API+"/git/trees",{"base_tree":ci["tree"]["sha"],"tree":tree}); assert st in (200,201)
st,commit=req("POST",API+"/git/commits",{"message":"Auditoria 06:45 01/01/2027: conferência ao vivo das correções","tree":nt["sha"],"parents":[head]})
assert st in (200,201); print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False}); assert st==200
print("main",upd["object"]["sha"],"OK")
