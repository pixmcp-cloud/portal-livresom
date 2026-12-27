#!/usr/bin/env python3
"""Publica atualização CELESC 11h27 27/12/2026 + Log Mestre em UM commit
sobre a main 5906236dd00f, sem force push."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'CELESC 11h27 27/12/2026: Regional Criciúma recua 83,9% para 284, Sombrio 182, Gaivota 54, Criciúma 1 — mesma URL, capa, áudio v18 e Log Mestre'
ARQUIVOS = [
 'LOG-MESTRE-PORTAL.md',
 'noticias/sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro.html',
 'noticias.json', 'fontes-links.json', 'home-audio.json', 'feed.xml', 'sitemap-news.xml',
 'cidades/ararangua.html', 'cidades/arroio-do-silva.html', 'cidades/criciuma.html',
 'cidades/gaivota.html', 'cidades/jacinto-machado.html', 'cidades/passo-de-torres.html',
 'cidades/santa-rosa-do-sul.html', 'cidades/sombrio.html',
 'audios/sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro-v18.mp3',
 'images/energia-amesc-celesc-regional-criciuma-284-sombrio-182-gaivota-54-20261227-1127.webp',
 'images/energia-amesc-celesc-regional-criciuma-284-sombrio-182-gaivota-54-20261227-1127-og.jpg',
 'sync-check-celesc1127-20261227.py', 'atualizacao-celesc-1127-20261227.py',
 'push-atualizacao-celesc-1127-20261227.py']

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
assert atual.startswith('5906236dd00f'), 'main avancou, reconciliar: ' + atual[:12]
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
assert status == 200, commit
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
assert status == 200, tree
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
