#!/usr/bin/env python3
# Publica rotacao de 3s dos banners (ordem Maikon 14/12/2026 23:48) via
# Git API, sem force push. Travas: aborta se a main avancar do head
# conferido; paginas comuns so sobem se a unica diferenca for a versao
# do portal-extras.js (carrossel1/logo1 -> carrossel3s).
import base64, hashlib, json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
HEAD_ESPERADO = Path("/tmp/main-head.txt").read_text().strip()
core = ['portal-extras.js', 'publicidade.json', 'gerar-portal.py',
        'LOG-MESTRE-PORTAL.md', 'push-carrossel-3s-2026-12-14.py']
pages = sorted(str(p.relative_to(BASE)) for pat in
               ('*.html', 'noticias/*.html', 'brasil-e-mundo/*.html',
                'cidades/*.html')
               for p in BASE.glob(pat)
               if '/portal-extras.js?v=20261214-carrossel3s' in p.read_text(errors='replace'))
arquivos = core + [p for p in pages if p not in core]

def call(method, path, payload=None):
    req = urllib.request.Request(API + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if payload is not None:
        req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req, timeout=120) as r:
        return read_json_response(r)

head = call("GET", "/git/ref/heads/main")["object"]["sha"]
print("main atual:", head[:12], flush=True)
if head != HEAD_ESPERADO:
    print("ABORTA: main avancou desde a conferencia", HEAD_ESPERADO[:12]); sys.exit(2)
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
remote = {i["path"]: i["sha"] for i in call("GET", f"/git/trees/{base_tree}?recursive=1").get("tree", []) if i["type"] == "blob"}

def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

skipped = []
def upload(rel):
    data = (BASE / rel).read_bytes()
    if remote.get(rel) == blob_sha(data):
        return None
    if rel not in core:
        ok = any(remote.get(rel) == blob_sha(data.replace(
            b"/portal-extras.js?v=20261214-carrossel3s",
            b"/portal-extras.js?v=" + v))
            for v in (b"20261214-carrossel1", b"20261213-logo1"))
        if not ok:
            skipped.append(rel)
            return None
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    return {"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]}

with ThreadPoolExecutor(max_workers=10) as ex:
    results = list(ex.map(upload, arquivos))
tree = [r for r in results if r]
print(f"blobs novos: {len(tree)} | pulados por divergencia: {skipped}", flush=True)
if skipped:
    print("ABORTA: divergencia em paginas comuns"); sys.exit(3)
if not tree:
    print("NADA A PUBLICAR"); sys.exit(0)
head2 = call("GET", "/git/ref/heads/main")["object"]["sha"]
if head2 != head:
    print("ABORTA: main avancou", head2[:12]); sys.exit(2)
new_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})["sha"]
commit = call("POST", "/git/commits", {
    "message": "Publicidade: banners do carrossel trocam a cada 3 segundos (ordem Maikon 14/12 23:48)",
    "tree": new_tree, "parents": [head]})["sha"]
call("PATCH", "/git/refs/heads/main", {"sha": commit, "force": False})
print("PUBLICADO", commit[:12], len(tree), "arquivos")
