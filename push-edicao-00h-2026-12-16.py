#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
novas = ["tempo-quarta-16-sol-entre-nuvens-chuva-isolada-litoral-sombrio-gaivota",
         "agricultura-sombrio-5160-horas-maquinas-2026-balanco",
         "meio-ambiente-sombrio-mil-castracoes-gratuitas-2026-balanco",
         "casa-da-cultura-sombrio-850-alunos-21-oficinas-2026-balanco"]
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and artigos[0].get("fixado") is True
assert [a["slug"] for a in artigos[1:5]] == novas and len(artigos) == 280
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "LOG-MESTRE-PORTAL.md", "instagram/rotina-log.md", "agenda.html",
            "horoscopo.html", "horoscopo.json", "horoscopo-audio.json",
            "cidades/sombrio.html", "cidades/gaivota.html",
            "publicar-edicao-00h-2026-12-16.py", "push-edicao-00h-2026-12-16.py",
            "images/tempo-quarta-16-sol-entre-nuvens-praia-litoral-sul-20261216.webp",
            "images/agricultura-sombrio-trator-lavoura-balanco-2026-20261216.webp",
            "images/meio-ambiente-sombrio-castracao-veterinaria-2026-20261216.webp",
            "images/casa-da-cultura-sombrio-aula-violao-alunos-2026-20261216.webp"]
for s in novas:
    arquivos += [f"noticias/{s}.html", f"audios/{s}.mp3"]
for signo in ["aries","touro","gemeos","cancer","leao","virgem","libra","escorpiao",
              "sagitario","capricornio","aquario","peixes"]:
    arquivos.append(f"audios/horoscopo/2026-12-16/{signo}.mp3")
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
assert head.startswith("93fe36d7a1c2"), f"main mudou: {head}"
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Edição 00h 16/12/2026: tempo de quarta em Sombrio e Gaivota, balanços 2026 de Sombrio (Agricultura 5.160h de máquinas, Meio Ambiente mil castrações, Casa da Cultura 850 alunos), horóscopo de 16/12 renovado, RSS atualizado, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
