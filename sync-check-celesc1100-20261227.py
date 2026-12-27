import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
FILES = ["noticias.json", "LOG-MESTRE-PORTAL.md", "LOG-REGRAS-PORTAL.md", "AGENTS.md",
         "fontes-links.json", "home-audio.json", "feed.xml", "sitemap-news.xml",
         "sitemap.xml", "index.html",
         "noticias/sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro.html",
         "cidades/criciuma.html", "cidades/sombrio.html", "cidades/gaivota.html",
         "cidades/ararangua.html", "cidades/arroio-do-silva.html"]
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data:
        r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=180) as x:
            return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try:
            return e.code, read_json_response(e)
        except Exception:
            return e.code, {}
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}")
    assert st == 200, (f, st, c)
    if c.get("content"):
        return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}")
    assert st == 200, (f, st)
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main")
assert st == 200, ref
head = ref["object"]["sha"]
print("main", head)
out = BASE / ".tmp-celesc1100-20261227"
out.mkdir(exist_ok=True)
(out / "base-sha.txt").write_text(head + "\n")
for f in FILES:
    remote = fetch(f, head)
    p = BASE / f
    local = p.read_bytes() if p.exists() else b""
    print(f, len(remote), hashlib.md5(remote).hexdigest()[:10],
          "IGUAL" if remote == local else f"DIFERE local={len(local)} md5={hashlib.md5(local).hexdigest()[:10]}")
    if remote != local:
        (out / ("remote-" + f.replace("/", "__"))).write_bytes(remote)
d = json.loads(fetch("noticias.json", head))
art = next(x for x in d if x["slug"].startswith("sombrio-7125"))
print("registros", len(d), "alpha", d[0]["slug"])
print("celesc", art["titulo"], "|", art["label"], "| corpo", len(art["corpo"]),
      "| fonte", art["fontes"][0]["slug_curto"], "| audio", art["audio"])
