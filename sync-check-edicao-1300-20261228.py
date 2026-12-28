import hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u):
    r = urllib.request.Request(u, method=m)
    r.add_header("Accept", "application/vnd.github+json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(r, timeout=120) as x:
        return read_json_response(x)
head = req("GET", API + "/git/ref/heads/main")["object"]["sha"]
print("main", head)
for f in ["noticias.json","LOG-MESTRE-PORTAL.md","LOG-REGRAS-PORTAL.md","fontes-links.json","home-audio.json","feed.xml","sitemap.xml","sitemap-news.xml","index.html"]:
    c = req("GET", f"{API}/contents/{f}?ref={head}")
    data = (BASE / f).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    print(f, "OK" if blob == c["sha"] else f"DIVERGE local={blob[:12]} remoto={c['sha'][:12]}")
