#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slugs = ["sombrio-agua-pressao-reduzida-bairros-quinta-sexta-melhorias-rede",
         "posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro",
         "dic-ararangua-falsos-roubos-fraudes-bancos-seguradoras-arroio-do-silva",
         "policia-civil-ararangua-incinera-1-5-tonelada-drogas-sangao"]
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and artigos[0].get("fixado") is True
assert [a["slug"] for a in artigos[1:5]] == slugs and len(artigos) == 315
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "LOG-MESTRE-PORTAL.md", "instagram/rotina-log.md",
            "cidades/sombrio.html", "cidades/gaivota.html",
            "cidades/arroio-do-silva.html", "cidades/ararangua.html",
            "publicar-edicao-20h-2026-12-16.py", "push-edicao-20h-2026-12-16.py",
            "images/equipe-saneamento-obra-noturna-rede-agua-20261216.webp",
            "images/posto-guarda-vidas-beira-mar-amanhecer-20261216.webp",
            "images/operacao-policial-busca-rua-residencial-20261216.webp",
            "images/incineracao-drogas-forno-ceramica-policia-20261216.webp"]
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
def blob_sha(data): return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
ref = call("GET", "/git/ref/heads/main"); head = ref["object"]["sha"]
print("main atual:", head[:12])
tree_remota = call("GET", f"/git/trees/{head}?recursive=1")
remote = {t["path"]: t["sha"] for t in tree_remota["tree"] if t["type"] == "blob"}
# Base editorial não pode ter mudado sob a edição (só logs podem avançar)
d = call("GET", "/contents/noticias.json?ref=main")
remoto = json.loads(base64.b64decode(d["content"]))
print("noticias.json main:", len(remoto), "registros")
assert len(remoto) == 311 and remoto[1]["slug"] == "secretario-meio-ambiente-gaivota-registra-bo-ameacas-notificacao-dunas", \
    "noticias.json da main mudou desde a base da edição — reconciliar antes de publicar"
# Fusão de logs: se a main avançou no log, reaplica só a entrada desta edição
for rel, marcador in [("LOG-MESTRE-PORTAL.md", "\n## 2026-12-16 20:00 (Brasília) — Edição das 20h"),
                      ("instagram/rotina-log.md", "- 2026-12-16 20h — Edição 20h")]:
    local = (BASE / rel).read_bytes()
    if blob_sha(local) == remote.get(rel):
        continue
    d = call("GET", f"/contents/{rel}?ref=main")
    main_data = base64.b64decode(d["content"])
    if local.startswith(main_data):
        print(rel, "local já contém a main + entrada da edição")
        continue
    idx = local.decode("utf-8").find(marcador)
    assert idx >= 0, rel
    entrada = local.decode("utf-8")[idx:]
    if entrada.strip() in main_data.decode("utf-8"):
        (BASE / rel).write_bytes(main_data)
        print(rel, "entrada já estava na main; usando a main")
    else:
        (BASE / rel).write_bytes(main_data.rstrip(b"\n") + b"\n" + entrada.encode("utf-8"))
        print(rel, "fundido sobre a main atual")
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Edição 20h 16/12/2026: água reduzida em quatro bairros de Sombrio quinta à noite, entrega do Posto de Guarda-Vidas Central da Gaivota dia 22, esquema de falsos roubos acima de R$ 500 mil no Arroio do Silva e incineração de 1,5 tonelada de drogas em Araranguá; RSS atualizado, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
