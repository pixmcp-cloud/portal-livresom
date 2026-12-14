#!/usr/bin/env python3
# Publica a rádio persistente (ordem Maikon 14/12/2026 20:31) via Git API, sem force push.
# Trava: se a main avançar durante o upload, aborta antes do PATCH para não reverter trabalho simultâneo.
import base64, hashlib, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"

core = ['portal-radio.js', 'portal-nav.js', 'home-audio.js', 'index.html',
        'tools/portal_identity.py', 'tools/test_portal_identity.py',
        'tools/gerar-seo-municipal.cjs', 'tools/portal-baseline.json',
        'LOG-MESTRE-PORTAL.md', 'push-radio-persistente-2026-12-14.py']
pages = [l.strip().lstrip('./') for l in open('/tmp/paginas-nav.txt') if l.strip()]
# horoscopo.html: outra rotina está renovando o conteúdo; publica só a troca de versão
# sobre o conteúdo vigente (staging), sem tocar no trabalho em andamento.
staging = {'horoscopo.html': BASE / 'radio-persistente-20261214/horoscopo-v9.html'}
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

# Árvore remota para pular arquivos já idênticos e detectar divergência inesperada nas páginas.
remote = {}
tree_resp = call("GET", f"/git/trees/{base_tree}?recursive=1")
for item in tree_resp.get("tree", []):
    if item["type"] == "blob":
        remote[item["path"]] = item["sha"]
print("arquivos na main:", len(remote), "truncado:", tree_resp.get("truncated"), flush=True)

def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

from concurrent.futures import ThreadPoolExecutor
def upload(rel):
    data = (staging.get(rel) or (BASE / rel)).read_bytes()
    if remote.get(rel) == blob_sha(data):
        return None
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    return {"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]}
with ThreadPoolExecutor(max_workers=10) as ex:
    results = list(ex.map(upload, arquivos))
tree = [r for r in results if r]
skipped = len(results) - len(tree)
print(f"blobs novos: {len(tree)} | já iguais: {skipped}", flush=True)
if not tree:
    print("NADA A PUBLICAR"); sys.exit(0)

head2 = call("GET", "/git/ref/heads/main")["object"]["sha"]
if head2 != head:
    print("ABORTA: main avançou durante o upload", head[:12], "->", head2[:12], "— reconciliar e rodar de novo")
    sys.exit(2)

nova = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Radio 100,7 persistente entre paginas + segundo plano + pausa mutua com outros audios (ordem Maikon 20:31): portal-radio.js em todas as paginas via portal-nav v9, mini-player, MediaSession, retomada automatica",
    "tree": nova["sha"], "parents": [head]})
print("commit:", commit["sha"], flush=True)
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12])
print("PUBLICADO")
