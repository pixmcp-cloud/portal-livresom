#!/usr/bin/env python3
"""Publica edição 09h 23/12/2026 em UM commit (base 236b0e6)."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Edição 11h 23/12/2026: pesquisa satisfação saneamento Sombrio e Gaivota, 31 anos Figueira Bordignon Timbé do Sul e horário fim de ano Jacinto Machado'
ARQUIVOS = ['LOG-MESTRE-PORTAL.md', 'noticias.json', 'feed.xml', 'sitemap.xml', 'sitemap-news.xml', 'home-audio.json', 'cidades/sombrio.html', 'cidades/gaivota.html', 'cidades/timbe-do-sul.html', 'cidades/jacinto-machado.html', 'noticias/sombrio-balneario-gaivota-pesquisa-satisfacao-saneamento-2026-email.html', 'audios/sombrio-balneario-gaivota-pesquisa-satisfacao-saneamento-2026-email.mp3', 'images/sombrio-balneario-gaivota-pesquisa-satisfacao-saneamento-2026-email-20261223.webp', 'images/sombrio-balneario-gaivota-pesquisa-satisfacao-saneamento-2026-email-20261223-og.jpg', 'noticias/timbe-do-sul-tragedia-figueira-bordignon-31-anos-16-vitimas-memorial.html', 'audios/timbe-do-sul-tragedia-figueira-bordignon-31-anos-16-vitimas-memorial.mp3', 'images/timbe-do-sul-tragedia-figueira-bordignon-31-anos-16-vitimas-memorial-20261223.webp', 'images/timbe-do-sul-tragedia-figueira-bordignon-31-anos-16-vitimas-memorial-20261223-og.jpg', 'noticias/jacinto-machado-prefeitura-horario-fim-de-ano-7h-13h-fechada-natal-reveillon.html', 'audios/jacinto-machado-prefeitura-horario-fim-de-ano-7h-13h-fechada-natal-reveillon.mp3', 'images/jacinto-machado-prefeitura-horario-fim-de-ano-7h-13h-fechada-natal-reveillon-20261223.webp', 'images/jacinto-machado-prefeitura-horario-fim-de-ano-7h-13h-fechada-natal-reveillon-20261223-og.jpg', 'edicao-11h-20261223.py', 'push-edicao-11h-20261223.py']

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
print("main atual:", atual[:12]); assert atual.startswith('2c1982e3e58a'), 'main avancou, reconciliar: '+atual[:12]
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
