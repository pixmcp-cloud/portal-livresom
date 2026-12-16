#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slugs = ["alesc-praia-grande-capital-canyons-balonismo-morro-grande-paleotocas",
         "direito-ulbra-torres-21-por-cento-melhores-enade-2025-18-rs",
         "santa-rosa-do-sul-ponto-facultativo-24-31-dezembro-decreto-188"]
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and artigos[0].get("fixado") is True
assert [a["slug"] for a in artigos[1:4]] == slugs and len(artigos) == 306
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "LOG-MESTRE-PORTAL.md", "instagram/rotina-log.md",
            "cidades/praia-grande.html", "cidades/morro-grande.html", "cidades/torres.html", "cidades/santa-rosa-do-sul.html",
            "publicar-edicao-17h-2026-12-16.py", "push-edicao-17h-2026-12-16.py",
            "images/canion-balao-amanhecer-praia-grande-20261216.webp",
            "images/estudantes-direito-livros-universidade-torres-20261216.webp",
            "images/prefeitura-decoracao-natal-entardecer-20261216.webp"]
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
assert head.startswith("5bd28670b2aa"), f"main mudou: {head} — reconciliar antes de publicar"
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Edição 17h 16/12/2026: Alesc aprova Praia Grande Capital dos Canyons e do Balonismo e Morro Grande Capital das Paleotocas, Direito da Ulbra Torres entre os 21% melhores no Enade 2025 e ponto facultativo em Santa Rosa do Sul em 24 e 31/12; RSS atualizado, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
