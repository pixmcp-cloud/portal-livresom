#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slugs = ["inmet-aviso-amarelo-tempestade-sabado-19-sombrio-gaivota",
         "epagri-dia-campo-arroz-turvo-maior-produtor-sc-104-mil-toneladas"]
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and artigos[0].get("fixado") is True
assert [a["slug"] for a in artigos[1:3]] == slugs and len(artigos) == 263
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "LOG-MESTRE-PORTAL.md", "instagram/rotina-log.md",
            "cidades/sombrio.html", "cidades/gaivota.html", "cidades/passo-de-torres.html",
            "cidades/praia-grande.html", "cidades/santa-rosa-do-sul.html",
            "cidades/sao-joao-do-sul.html", "cidades/torres.html", "cidades/turvo.html",
            "publicar-edicao-13h-2026-12-15.py", "push-edicao-13h-2026-12-15.py",
            "images/inmet-aviso-amarelo-tempestade-sabado-19-sombrio-gaivota-20261215.webp",
            "images/epagri-dia-campo-arroz-turvo-lavoura-20261215.webp"]
for s in slugs:
    arquivos += [f"noticias/{s}.html", f"audios/{s}.mp3"]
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
assert head.startswith("ed81a41b022a"), f"main mudou: {head}"
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Edição 13h 15/12/2026: aviso amarelo INMET sábado (19) com Sombrio e Balneário Gaivota na área + Dia de Campo do arroz da Epagri em Turvo, capas foto-realistas inéditas, áudios padrão, RSS atualizado, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
