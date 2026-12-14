#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
arquivos = [
    "brasil-e-mundo.html", "index.html",
    "brasil-e-mundo/stf-escala-5x2-tres-votos-transicao-quarta-feira.html",
    "brasil-e-mundo/lula-g20-miami-critica-tarifas-discurso-cupula.html",
    "brasil-e-mundo/terremoto-china-62-mortos-resgate-neve-gansu.html",
    "BRASIL-E-MUNDO.md", "ORDEM-MESTRE-MUSE.md", "LOG-MESTRE-PORTAL.md",
    "push-responsivo-brasil-e-mundo-2026-12-14.py",
]
def call(method, path, payload=None):
    req = urllib.request.Request(API + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if payload is not None: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req, timeout=120) as r:
        return read_json_response(r)
head = call("GET", "/git/ref/heads/main")["object"]["sha"]
print("main atual:", head[:12])
print("publicando sobre", head[:12])
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Brasil e Mundo responsivo PC/tablet/mobile: capa inteira, card abaixo da arte, grade por breakpoint, menu em uma linha no PC/tablet + regra permanente de auditoria visual nos tres tamanhos (ordem Maikon 19:33)",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
