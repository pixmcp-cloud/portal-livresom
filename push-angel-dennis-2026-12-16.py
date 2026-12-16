#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "angel-dennis-emociona-seminario-internacional-desporto-escolar-meleiro"
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and artigos[0].get("fixado") is True
assert artigos[1]["slug"] == SLUG and len(artigos) == 300
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "cidades/meleiro.html", "LOG-MESTRE-PORTAL.md",
            "publicar-angel-dennis-2026-12-16.py", "push-angel-dennis-2026-12-16.py",
            "images/angel-dennis-seminario-desporto-escolar-20261216.webp",
            "images/angel-dennis-premiados-palco-seminario-20261216.webp",
            "images/angel-dennis-trofeus-global-sports-20261216.webp",
            "images/angel-dennis-global-sports-experience-20261216.webp",
            "images/angel-dennis-trofeu-seminario-escolar-20261216.webp",
            f"noticias/{SLUG}.html", f"audios/{SLUG}.mp3"]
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
assert head.startswith("4ee35954ce20"), f"main mudou: {head} — reconciliar antes de publicar"
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Esporte 16/12/2026 (Jorge Pimentel): Angel Dennis emociona público em Seminário Internacional do Desporto Escolar em Foz do Iguaçu, treinador da APAV de Meleiro; capa e galeria de fotos enviadas, áudio voz Esporte, RSS atualizado, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
