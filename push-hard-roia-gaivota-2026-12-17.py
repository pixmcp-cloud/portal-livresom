#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slug = "balneario-gaivota-2-hard-roia-enduro-19-20-dezembro-estadio-domingos-silva"
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"].startswith("telemensagem-alpha") and artigos[0].get("fixado") is True
assert artigos[1]["slug"] == slug and len(artigos) == 338
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "cidades/gaivota.html", "publicar-hard-roia-gaivota-2026-12-17.py",
            "push-hard-roia-gaivota-2026-12-17.py",
            f"images/{slug}.webp", "images/hard-roia-gaivota-estadio-domingos-silva-20261217.webp",
            "images/hard-roia-gaivota-piloto-trilha-20261217.webp",
            f"noticias/{slug}.html", f"audios/{slug}.mp3"]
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
# Log: main atual + só a entrada desta matéria (não antecipar entrada do GA4 ainda não publicada)
log_main = base64.b64decode(call("GET", f"/contents/LOG-MESTRE-PORTAL.md?ref={head}")["content"]).decode()
log_local = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
entrada = log_local[log_local.index("\n## 2026-12-17 11:37 (Brasília) — Esporte/Gaivota"):]
assert "Hard Roía" not in log_main
log_push = log_main.rstrip("\n") + "\n" + entrada
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
blob = call("POST", "/git/blobs", {"content": base64.b64encode(log_push.encode()).decode(), "encoding": "base64"})
tree.append({"path": "LOG-MESTRE-PORTAL.md", "mode": "100644", "type": "blob", "sha": blob["sha"]})
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Esporte Gaivota 17/12/2026: 2º Hard Roía nos dias 19 e 20 de dezembro no Estádio Domingos da Silva, matéria de Jorge Pimentel no feed, RSS atualizado, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
