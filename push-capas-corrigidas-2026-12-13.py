#!/usr/bin/env python3
import base64, glob, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
items = []
for f in sorted(glob.glob(str(BASE / "imagens-capas-corrigidas-20261213" / "lote*.json"))):
    items += json.load(open(f, encoding="utf-8"))
assert len(items) == 62
arquivos = ["noticias.json", "feed.xml", "LOG-MESTRE-PORTAL.md",
            "ORDEM-MESTRE-EDITORIAL.md", "ORDEM-MESTRE-MUSE.md",
            "publicar-capas-corrigidas-2026-12-13.py",
            "push-capas-corrigidas-2026-12-13.py"] + \
           [f"images/{i['arquivo']}" for i in items] + \
           [f"noticias/{i['slug']}.html" for i in items]
def call(m, p, payload=None):
    req = urllib.request.Request(API + p, method=m,
        data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if payload is not None: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req, timeout=120) as r: return read_json_response(r)
head = call("GET", "/git/ref/heads/main")["object"]["sha"]; print("main", head[:12])
assert head.startswith("c78f48772b2d"), "main divergiu, reconciliar antes de publicar"
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Correção de capas 13/12: 62 capas foto-realistas inéditas (duplicadas/desenho), trava de capas e padrão premium nas Ordens Mestres, Alpha fixada",
    "tree": nova["sha"], "parents": [head]})
print("commit", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12], "PUBLICADO")
