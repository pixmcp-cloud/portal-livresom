import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json"); r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x: return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
def blob_sha(data): return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
for f in ["noticias.json","LOG-MESTRE-PORTAL.md","LOG-REGRAS-PORTAL.md","fontes-links.json","home-audio.json","feed.xml","sitemap.xml","sitemap-news.xml","index.html","AGENTS.md"]:
    st, c = req("GET", f"{API}/contents/{f}?ref={head}")
    local = (BASE/f).read_bytes() if (BASE/f).exists() else b""
    print(f, "remote", c.get("sha","?")[:12], "local", blob_sha(local)[:12], "IGUAL" if c.get("sha")==blob_sha(local) else "DIFERE")
remote = None
st, c = req("GET", f"{API}/contents/noticias.json?ref={head}")
if c.get("content"): remote = json.loads(base64.b64decode(c["content"]))
else:
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); remote = json.loads(base64.b64decode(b["content"]))
print("remote catalogo", len(remote), "primeiro", remote[0]["slug"], "segundo", remote[1]["slug"])
print("bombeiros sombrio remoto?", [d["slug"] for d in remote if "mae-luzia" in d["slug"]])
