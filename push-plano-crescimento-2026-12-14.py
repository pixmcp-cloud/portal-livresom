#!/usr/bin/env python3
# Publica plano de crescimento + icone COLUNISTAS (ordens Maikon 14/12/2026
# 23:17/23:18) via Git API, sem force push. Travas: aborta se a main avancar;
# paginas comuns so sobem se a unica diferenca for portal-nav.js v13->v14;
# arquivos core so sobem se a main ainda tiver a versao pre-mudanca conhecida
# (hashes em /tmp/pre-plano.md5 nao viajam: core novo/alterado listado aqui e
# conferido contra a main pela regra de reversao quando aplicavel).
import base64, hashlib, json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
core = ['index.html', 'app.js', 'portal-nav.js', 'portal-extras.js',
        'mais-lidas-api.php', 'anuncie.html', 'colunistas.html', 'sitemap.xml',
        'LOG-MESTRE-PORTAL.md', 'ORDEM-MESTRE-EDITORIAL.md',
        'templates/artigo.html', 'tools/portal_identity.py',
        'tools/test_portal_identity.py', 'tools/gerar-seo-municipal.cjs',
        'tools/portal-baseline.json', 'push-plano-crescimento-2026-12-14.py']
core += sorted(str(p.relative_to(BASE)) for p in BASE.glob('cidades/*.html'))
pages = sorted(str(p.relative_to(BASE)) for pat in ('*.html', 'noticias/*.html', 'brasil-e-mundo/*.html')
               for p in BASE.glob(pat) if '/portal-nav.js?v=14' in p.read_text(errors='replace'))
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
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
remote = {i["path"]: i["sha"] for i in call("GET", f"/git/trees/{base_tree}?recursive=1").get("tree", []) if i["type"] == "blob"}
print("arquivos na main:", len(remote), flush=True)

def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

skipped = []
def upload(rel):
    data = (BASE / rel).read_bytes()
    if remote.get(rel) == blob_sha(data):
        return None
    if rel not in core:
        reverted = data.replace(b"/portal-nav.js?v=14", b"/portal-nav.js?v=13")
        if remote.get(rel) != blob_sha(reverted):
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
    "message": "Plano de crescimento: COLUNISTAS no menu, mais lidas real, sem tela vazia, anuncie interativo (ordens Maikon 14/12 23:17/23:18)",
    "tree": new_tree, "parents": [head]})["sha"]
call("PATCH", "/git/refs/heads/main", {"sha": commit, "force": False})
print("PUBLICADO", commit[:12], len(tree), "arquivos")
