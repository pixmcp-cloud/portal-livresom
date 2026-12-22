#!/usr/bin/env python3
"""Publica edição 20h 21/12 em UM commit."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Saúde Gaivota 15h55 22/12: última Força-Tarefa dengue 2026 Santa Fé II (Pimentel) + edição 16h Torres incluída na reconciliação'
ARQUIVOS = ['LOG-MESTRE-PORTAL.md', 'noticias.json', 'feed.xml', 'sitemap.xml', 'sitemap-news.xml', 'home-audio.json', 'cidades/gaivota.html', 'cidades/torres.html', 'noticias/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas.html', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-og.jpg', 'audios/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas.mp3', 'noticias/torres-ginasio-poliesportivo-escola-alcino-pedro-rodrigues-23-milhoes.html', 'images/torres-ginasio-poliesportivo-escola-alcino-pedro-rodrigues-23-milhoes-20261222.webp', 'images/torres-ginasio-poliesportivo-escola-alcino-pedro-rodrigues-23-milhoes-20261222-og.jpg', 'audios/torres-ginasio-poliesportivo-escola-alcino-pedro-rodrigues-23-milhoes.mp3', 'publicar-dengue-santa-fe-20261222.py', 'push-dengue-santa-fe-20261222.py', 'edicao-16h-20261222.py', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-2.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-3.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-4.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-5.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-6.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-7.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-8.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-9.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-10.webp', 'images/balneario-gaivota-dengue-ultima-forca-tarefa-2026-santa-fe-2-criadouros-larvas-20261222-11.webp']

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
print("main atual:", atual[:12]); assert atual.startswith('07c66867a27f'), 'main avancou, reconciliar'
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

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
