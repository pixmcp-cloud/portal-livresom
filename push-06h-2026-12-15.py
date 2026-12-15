#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and artigos[0].get("fixado") is True
assert artigos[1]["slug"] == "bom-dia-amesc-2026-12-15" and len(artigos) == 260
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "LOG-MESTRE-PORTAL.md", "cidades/sombrio.html", "cidades/gaivota.html",
            "publicar-06h-2026-12-15.py", "finalizar-06h-2026-12-15.py", "push-06h-2026-12-15.py",
            "instagram/rotina-log.md",
            "noticias/bom-dia-amesc-2026-12-15.html",
            "audios/bom-dia-amesc-2026-12-15.mp3",
            "images/bom-dia-amesc-2026-12-15.webp",
            "noticias/inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota.html",
            "audios/inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota-v5.mp3"]
print(len(arquivos), "arquivos")
def call(method, path, payload=None):
    req = urllib.request.Request(API + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if payload is not None: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req, timeout=120) as r:
        return read_json_response(r)
ref = call("GET", "/git/ref/heads/main"); head = ref["object"]["sha"]
print("main atual:", head[:12])
assert head.startswith("252557ba49ac"), f"main mudou: {head}"
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Edição 06h 15/12/2026: Bom dia AMESC de terça (Defesa Civil 349/2026, risco baixo no sul, SC-447, agenda Sombrio/Gaivota) e atualização do alerta INMET de terça com áudio -v5, capa premium do programa, RSS, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
