#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
REG = "natal-sombrio-gaivota-contratos-decoracao-shows-brusque-capivara"
BM = "brusque-capivara-bambu-69-mil-casa-papai-noel-198-mil-natal-alugado"
artigos = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert artigos[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and artigos[0].get("fixado") is True
assert artigos[1]["slug"] == REG and len(artigos) == 316, (artigos[1]["slug"], len(artigos))
bm = json.loads((BASE / "brasil-mundo.json").read_text(encoding="utf-8"))
assert bm[0]["slug"] == BM and len(bm) == 314, (bm[0]["slug"], len(bm))
arquivos = ["noticias.json", "brasil-mundo.json", "brasil-e-mundo.html", "home-audio.json",
            "sitemap.xml", "sitemap-news.xml", "feed.xml", "LOG-MESTRE-PORTAL.md",
            "cidades/sombrio.html", "cidades/gaivota.html",
            "publicar-natal-gastos-sombrio-gaivota-2026-12-16.py",
            "artigos-natal-brusque-marica-20261216.py",
            "artigos-natal-brusque-marica-20261216-dados.py",
            "push-natal-gastos-2026-12-16.py",
            "images/rua-coberta-decoracao-natal-enfeites-reaproveitados-20261216.webp",
            "images/brasil-mundo-brusque-capivara-bambu-casa-papai-noel-20261216.webp",
            f"noticias/{REG}.html", f"audios/{REG}.mp3",
            f"brasil-e-mundo/{BM}.html", f"audios/{BM}.mp3"]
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
for rel, esperado, primeiro in [("noticias.json", 315, "sombrio-agua-pressao-reduzida-bairros-quinta-sexta-melhorias-rede"),
                                ("brasil-mundo.json", 313, "shakira-balneario-camboriu-impasse-producao-alugueis-temporada")]:
    d = call("GET", f"/contents/{rel}?ref=main")
    remoto = json.loads(base64.b64decode(d["content"]))
    print(rel, "main:", len(remoto), "registros")
    assert len(remoto) == esperado and (remoto[1]["slug"] if rel == "noticias.json" else remoto[0]["slug"]) == primeiro, \
        f"{rel} da main mudou desde a base — reconciliar antes de publicar"
# Fusão do Log Mestre se a main avançou
rel = "LOG-MESTRE-PORTAL.md"; marcador = "\n## 2026-12-16 20:20 (Brasília) — Pauta própria: gastos do Natal"
local = (BASE / rel).read_bytes()
if blob_sha(local) != remote.get(rel):
    d = call("GET", f"/contents/{rel}?ref=main")
    main_data = base64.b64decode(d["content"])
    if local.startswith(main_data):
        print(rel, "local já contém a main + entrada")
    else:
        idx = local.decode("utf-8").find(marcador)
        assert idx >= 0, "marcador do log não encontrado"
        entrada = local.decode("utf-8")[idx:]
        if entrada.strip() in main_data.decode("utf-8"):
            (BASE / rel).write_bytes(main_data); print(rel, "entrada já estava na main")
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
    "message": "Pauta própria 16/12/2026: gastos do Natal de Sombrio e Balneário Gaivota no feed regional (contratos de shows de Sombrio somam R$ 573.998 nos itens localizados; Gaivota com teto estimado de R$ 515.501,76 em registro de preços de enfeites, sem gasto confirmado) comparados a Brusque/Maricá; Curiosidades SC no Brasil e Mundo sem duplicar o fato regional; Alpha fixada, RSS atualizado",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
