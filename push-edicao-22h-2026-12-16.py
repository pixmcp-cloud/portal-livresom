#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slugs = ["cine-mais-arte-sombrio-programacao-semana-17-23-dezembro-vingadores",
         "santa-rosa-do-sul-entrega-distribuidor-adubo-sementes-plaina-agrisul",
         "timbe-do-sul-vigilancia-sanitaria-fiscaliza-terrenos-mato-alto-prazo-30-dias"]
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and artigos[0].get("fixado") is True
assert [a["slug"] for a in artigos[1:4]] == slugs and len(artigos) == 323
arquivos = ["noticias.json", "home-audio.json", "sitemap.xml", "sitemap-news.xml", "feed.xml",
            "LOG-MESTRE-PORTAL.md", "instagram/rotina-log.md",
            "cidades/sombrio.html", "cidades/santa-rosa-do-sul.html", "cidades/timbe-do-sul.html",
            "publicar-edicao-22h-2026-12-16.py", "push-edicao-22h-2026-12-16.py",
            "images/sala-cinema-familias-pipoca-tela-azul-20261216.webp",
            "images/trator-distribuidor-adubo-plaina-entrega-20261216.webp",
            "images/terreno-baldio-mato-alto-fiscalizacao-20261216.webp"]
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
d = call("GET", "/contents/noticias.json?ref=main")
remoto = json.loads(base64.b64decode(d["content"]))
print("noticias.json main:", len(remoto), "registros")
assert len(remoto) == 320 and remoto[1]["slug"] == "balneario-gaivota-cidade-multiplica-verao-100-mil-inverno-15-mil", \
    "noticias.json da main mudou desde a base da edição — reconciliar antes de publicar"
for rel, marcador in [("LOG-MESTRE-PORTAL.md", "\n## 2026-12-16 22:00 (Brasília) — Edição das 22h"),
                      ("instagram/rotina-log.md", "- 2026-12-16 22h — Edição 22h")]:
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
    "message": "Edição 22h 16/12/2026: Cine Mais Arte de Sombrio divulga programação de 17 a 23/12 com Vingadores em cartaz, Santa Rosa do Sul entrega distribuidor de adubo e sementes e plaina agrícola à Agrisul e Vigilância Sanitária de Timbé do Sul fiscaliza terrenos com mato alto com prazo de 30 dias; RSS atualizado, Alpha fixada no topo",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
