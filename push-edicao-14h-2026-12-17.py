#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slugs = ["sao-joao-do-sul-muda-programacao-fim-de-semana-centro-comunitario-frei-adercide",
         "turvo-formatura-eja-45-estudantes-ensino-fundamental-medio",
         "jacinto-machado-2-fejam-mais-80-criancas-adolescentes-voleibol-futsal"]
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"].startswith("telemensagem-alpha") and artigos[0].get("fixado") is True
assert [a["slug"] for a in artigos[1:4]] == slugs and len(artigos) == 345
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "publicar-edicao-14h-2026-12-17.py", "push-edicao-14h-2026-12-17.py",
            "LOG-MESTRE-PORTAL.md", "instagram/rotina-log.md"]
for s in slugs:
    arquivos += [f"images/{s}.webp", f"noticias/{s}.html", f"audios/{s}.mp3"]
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
assert head.startswith("09d5fc3d3859"), "main mudou desde a sincronização — reconciliar antes de publicar"
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Edição 14h 17/12/2026: São João do Sul muda programação do fim de semana para o Centro Comunitário Frei Adercide, EJA de Turvo forma 45 estudantes e 2ª FEJAM reúne mais de 80 jovens em Jacinto Machado, RSS atualizado, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd_ref = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd_ref["object"]["sha"][:12]); print("PUBLICADO")
