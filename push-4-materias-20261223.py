#!/usr/bin/env python3
"""Publica atualização Crocheteiras 23/12 em UM commit sobre a main conferida."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "23/12: IPTU 2027 Gaivota sem percentuais, águas-vivas (Franco), nova passarela Praia Central (Pimentel) e enxurrada Timbé 31 anos exclusiva (Franco)"
SLUG = "x"
ARQUIVOS = ["LOG-MESTRE-PORTAL.md", "noticias.json", "feed.xml", "sitemap.xml",
 "sitemap-news.xml", "home-audio.json", "cidades/gaivota.html", "cidades/timbe-do-sul.html",
 "publicar-iptu-aguas-vivas-20261223.py", "publicar-passarela-20261223.py",
 "publicar-enxurrada-timbe-franco-20261223.py", "push-4-materias-20261223.py"]
for _s in [ "balneario-gaivota-calor-alerta-aguas-vivas-praias-bombeiros-orientacao",
 "balneario-gaivota-nova-passarela-acesso-praia-central-liberada",
 "timbe-do-sul-enxurrada-1995-31-anos-memoria-figueira-bordignon-exclusivo-franco"]:
    ARQUIVOS += [f"noticias/{_s}.html", f"images/{_s}-20261223.webp",
                 f"images/{_s}-20261223-og.jpg", f"audios/{_s}.mp3"]
ARQUIVOS += ["images/balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica-20261223-2.webp",
 "images/balneario-gaivota-nova-passarela-acesso-praia-central-liberada-20261223-poster.jpg",
 "videos/campo/passarela-praia-central-20261223/balneario-gaivota-nova-passarela-acesso-praia-central-liberada-20261223.mp4"]
ARQUIVOS += [f"images/timbe-do-sul-enxurrada-1995-31-anos-memoria-figueira-bordignon-exclusivo-franco-20261223-{i}.webp" for i in range(2,7)]

def api(method, path, body=None):
    r = urllib.request.Request("https://api.github.com" + path, method=method)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(body).encode() if body is not None else None
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, data=data, timeout=180) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}

def gitsha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

# trava: catálogo local precisa ter a matéria em 2º (após Alpha)
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(dados)==508 and dados[1]["slug"].startswith("timbe-do-sul-enxurrada")
status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
assert status == 200, ref
atual = ref["object"]["sha"]
print("main atual:", atual[:12])
# reconciliação: se a main avançou só em Log/TV, adotar o Log remoto e anexar nossa entrada
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}
for rel in ("noticias.json", "feed.xml", "home-audio.json", "index.html"):
    g = gitsha((BASE / rel).read_bytes())
    if rel == "index.html":
        assert g == remote.get(rel), "index.html divergiu da main — reconciliar"
entries = []
for rel in ARQUIVOS:
    p = BASE / rel
    assert p.exists(), f"faltando {rel}"
    data = p.read_bytes()
    if gitsha(data) == remote.get(rel):
        print("sem mudança:", rel); continue
    status, blob = api("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                       {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert status == 201, (rel, status, blob)
    entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob ok:", rel, len(data))
assert entries, "nada para publicar"
status, nova_tree = api("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                        {"base_tree": tree_atual, "tree": entries})
assert status == 201, nova_tree
status, novo = api("POST", f"/repos/{OWNER}/{REPO}/git/commits",
                   {"message": MSG, "tree": nova_tree["sha"], "parents": [atual]})
assert status == 201, novo
status, _ = api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}",
                {"sha": novo["sha"]})
assert status == 200, status
print("main atualizada para", novo["sha"])
