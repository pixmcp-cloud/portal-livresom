#!/usr/bin/env python3
"""Publica a tag GA4 (G-RJLD45385F) sobre a main atual, sem force push.
Blobs já enviados; sobe em lotes de 150 (limite da API de trees).
Só arquivos da tag; confere que cada HTML difere da main só pelo snippet."""
import base64, hashlib, json, sys, urllib.error, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dynamic_credentials import add_surrogate_to_request, read_json_response
from tools.portal_identity import GA_SNIPPET
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def call(method, path, payload=None):
    req = urllib.request.Request(API + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if payload is not None: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(req, timeout=120) as r:
            return read_json_response(r)
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:500]); raise
def gitsha(data): return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
head = call("GET", "/git/ref/heads/main")["object"]["sha"]
print("main atual:", head[:12], flush=True)
tree_main = {i["path"]: i["sha"] for i in call("GET", f"/git/trees/{head}?recursive=1")["tree"] if i["type"] == "blob"}
alterados = Path("/tmp/ga-alterados.txt").read_text().splitlines()
alterados.append("brasil-e-mundo/google-pagara-1-bilhao-acordo-ftc-escolas-sem-ia-busca.html")
alterados.append("noticias/balneario-gaivota-2-hard-roia-enduro-19-20-dezembro-estadio-domingos-silva.html")
alterados.append("cidades/gaivota.html")
arquivos = []
for rel in alterados:
    data = (BASE / rel).read_bytes()
    if gitsha(data) == tree_main.get(rel):
        continue  # já publicado
    sem = data.decode("utf-8").replace(GA_SNIPPET, "", 1).encode("utf-8")
    if gitsha(sem) != tree_main.get(rel):
        print("PULADO (difere da main além da tag):", rel); continue
    arquivos.append(rel)
extras = ["tools/portal_identity.py", "LOG-MESTRE-PORTAL.md", "push-ga4-2026-12-17.py"]
for rel in extras:
    if gitsha((BASE / rel).read_bytes()) != tree_main.get(rel):
        arquivos.append(rel)
print(len(arquivos), "arquivos para publicar", flush=True)
log_local = (BASE / "LOG-MESTRE-PORTAL.md").read_bytes()
marca = b"\n## 2026-12-17 11:40 (Bras\xc3\xadlia) \xe2\x80\x94 GA4 instalado"
if "LOG-MESTRE-PORTAL.md" in arquivos:
    assert marca in log_local
    if gitsha(log_local.split(marca)[0]) != tree_main.get("LOG-MESTRE-PORTAL.md"):
        print("Log difere da main antes da entrada GA4; abortando"); sys.exit(2)
parent = head
lotes = [arquivos[i:i+150] for i in range(0, len(arquivos), 150)]
for n, lote in enumerate(lotes, 1):
    base_tree = call("GET", f"/git/commits/{parent}")["tree"]["sha"]
    tree = []
    for rel in lote:
        data = (BASE / rel).read_bytes()
        if rel in extras or "hard-roia" in rel or rel == "cidades/gaivota.html":
            blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
            sha = blob["sha"]
        else:
            sha = gitsha(data)
        tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": sha})
    nova = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
    commit = call("POST", "/git/commits", {
        "message": f"GA4 instalado ({n}/{len(lotes)}): tag G-RJLD45385F no head das páginas públicas, identidade preservada",
        "tree": nova["sha"], "parents": [parent]})
    parent = commit["sha"]
    print(f"lote {n}/{len(lotes)} commit {parent[:12]}", flush=True)
upd = call("PATCH", "/git/refs/heads/main", {"sha": parent, "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO", parent)
