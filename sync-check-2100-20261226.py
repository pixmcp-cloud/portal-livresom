#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slug = "ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil"
FILES = ["noticias.json","LOG-MESTRE-PORTAL.md","LOG-REGRAS-PORTAL.md","fontes-links.json",
 "home-audio.json","feed.xml","sitemap-news.xml","sitemap.xml","index.html",
 f"noticias/{slug}.html"]
def req(method, url, data=None):
    r = urllib.request.Request(url, method=method, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,timeout=180) as resp: return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
def fetch(f, ref):
    st,c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st==200,(f,st)
    if c.get("content"): return base64.b64decode(c["content"])
    st,b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st==200,(f,st)
    return base64.b64decode(b["content"])
st,ref = req("GET", API+"/git/ref/heads/main"); assert st==200
head = ref["object"]["sha"]; print("main",head)
out = BASE/".tmp-2100-20261226"; out.mkdir(exist_ok=True)
(out/"base-sha.txt").write_text(head+"\n")
for f in FILES:
    remote = fetch(f, head)
    local_p = BASE/f
    local = local_p.read_bytes() if local_p.exists() else b""
    same = remote==local
    print(f, len(remote), hashlib.md5(remote).hexdigest(), "IGUAL" if same else f"DIFERE local={len(local)} {hashlib.md5(local).hexdigest()}")
    if not same:
        dest = out/("remote-"+f.replace("/","__")); dest.write_bytes(remote)
