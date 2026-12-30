import hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(u):
    r = urllib.request.Request(u, method="GET")
    r.add_header("Accept", "application/vnd.github+json"); r.add_header("X-GitHub-Api-Version", "2022-11-28")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(r, timeout=120) as x:
        return x.status, read_json_response(x)
def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
st, ref = req(API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
files = ["noticias.json","feed.xml","index.html","LOG-MESTRE-PORTAL.md","LOG-REGRAS-PORTAL.md",
         "sitemap.xml","sitemap-news.xml","home-audio.json","fontes-links.json",
         "noticias/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo.html",
         "noticias/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis.html"]
for f in files:
    st, c = req(f"{API}/contents/{f}?ref={head}")
    local = (BASE / f).read_bytes()
    print(f, "remote", c["sha"][:12], "local", blob_sha(local)[:12], "IGUAL" if c["sha"] == blob_sha(local) else "DIVERGE", len(local))
