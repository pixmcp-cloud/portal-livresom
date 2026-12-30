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
  with urllib.request.build_opener().open(r,timeout=600) as x: return x.status,read_json_response(x)
 except urllib.error.HTTPError as e:
  try: return e.code,read_json_response(e)
  except Exception: return e.code,{}
st,ref=req("GET",API+"/git/ref/heads/main"); head=ref["object"]["sha"]; print("main",head)
assert head.startswith("33edb7fc6642"),"main avancou: reconciliar"
files=["noticias/balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro.html","noticias.json","cidades/gaivota.html","sitemap.xml","LOG-MESTRE-PORTAL.md","gaivota-31-dj-cardoso-20261229.py","push-gaivota-31-dj-cardoso-20261229.py","audios/balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro-v6.mp3","images/balneario-gaivota-31-anos-multidao-dj-cardoso-20261229-limpo.webp","images/balneario-gaivota-31-anos-dj-cardoso-capa-20261229-limpo.jpg","videos/balneario-gaivota-31-anos-dj-cardoso-primeira-atracao-20261229.mp4"]
st,ci=req("GET",f"{API}/git/commits/{head}"); tree=[]
for path in files:
 data=(BASE/path).read_bytes()
 st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 assert st in (200,201),(path,st)
 tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":ci["tree"]["sha"],"tree":tree}); assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"21h30 29/12/2026: Gaivota 31 anos DJ Cardoso primeira atracao video Pimentel mesma URL","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st; print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd); print("main atualizada",upd["object"]["sha"])
