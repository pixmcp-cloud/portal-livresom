import hashlib, sys, urllib.request
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
BASE=Path.home()/"workspace/portal-livresom"
def api(path):
 r=urllib.request.Request("https://api.github.com"+path); r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
 add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
 with urllib.request.build_opener().open(r,timeout=60) as resp: return read_json_response(resp)
ref=api("/repos/pixmcp-cloud/portal-livresom/git/ref/heads/main"); sha=ref["object"]["sha"]; print("main",sha)
commit=api(f"/repos/pixmcp-cloud/portal-livresom/git/commits/{sha}"); print(commit.get("message","")[:220])
tree=api(f"/repos/pixmcp-cloud/portal-livresom/git/trees/{commit['tree']['sha']}?recursive=1")
remote={e["path"]:e["sha"] for e in tree["tree"] if e["type"]=="blob"}
def gitsha(d): return hashlib.sha1(b"blob "+str(len(d)).encode()+b"\0"+d).hexdigest()
for rel in ["noticias.json","feed.xml","sitemap.xml","sitemap-news.xml","fontes-links.json","home-audio.json","LOG-MESTRE-PORTAL.md","LOG-REGRAS-PORTAL.md","index.html","AGENTS.md"]:
 p=BASE/rel; print(rel, "IGUAL" if p.exists() and gitsha(p.read_bytes())==remote.get(rel) else "DIFERE")
