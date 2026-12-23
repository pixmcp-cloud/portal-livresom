#!/usr/bin/env python3
"""Publica pautas 12h 23/12/2026 em UM commit sobre a main informada (argv[1])."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
BASE_SHA = sys.argv[1]
MSG = ("Pautas 12h 23/12/2026: Sombrio credito suplementar R$ 300 mil Atencao Primaria (Decreto 152/2026), "
       "lei autoriza doacao de caminhao Agrale 2011 a CooperSombrio (Lei 2.838/2026), esclarecimento Familia "
       "Acolhedora Gaivota na mesma URL e servico do Parque Astronomico de Criciuma na materia da Superlua")
S1 = "sombrio-credito-suplementar-300-mil-atencao-primaria-saude-decreto-152-2026"
S2 = "sombrio-lei-2838-autoriza-doacao-caminhao-agrale-2011-coopersombrio"
LUA = "superlua-natalina-quarta-23-dezembro-sombrio-balneario-gaivota"
FAM = "balneario-gaivota-inaugura-familia-acolhedora-sexta-turimar"
ARQUIVOS = ["LOG-MESTRE-PORTAL.md", "noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml",
 "home-audio.json", "cidades/sombrio.html", "cidades/gaivota.html", "cidades/criciuma.html",
 f"noticias/{S1}.html", f"audios/{S1}.mp3", f"images/{S1}-20261223.webp", f"images/{S1}-20261223-og.jpg",
 f"noticias/{S2}.html", f"audios/{S2}.mp3", f"images/{S2}-20261223.webp", f"images/{S2}-20261223-og.jpg",
 f"noticias/{LUA}.html", f"audios/{LUA}-v2.mp3",
 f"noticias/{FAM}.html", f"audios/{FAM}-v3.mp3",
 "pautas-12h-20261223.py", "push-pautas-12h-20261223.py"]

def api(method, path, body=None):
    r = urllib.request.Request("https://api.github.com" + path, method=method)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(body).encode() if body is not None else None
    if data:
        r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, data=data, timeout=180) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try:
            return e.code, read_json_response(e)
        except Exception:
            return e.code, {}

def gitsha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
assert status == 200, ref
atual = ref["object"]["sha"]
print("main atual:", atual[:12])
assert atual.startswith(BASE_SHA), "main avancou, reconciliar: " + atual[:12]
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

entries = []
for rel in ARQUIVOS:
    p = BASE / rel
    if not p.exists():
        print("ausente (pulado):", rel); continue
    data = p.read_bytes()
    if gitsha(data) == remote.get(rel):
        print("sem mudanca:", rel); continue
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
