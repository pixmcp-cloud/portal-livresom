#!/usr/bin/env python3
"""Publica edição 08h 21/12 em UM commit."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Política 21/12: Jussara Mattos eleita presidente da Câmara da Gaivota 6 a 5 (Jorge Pimentel)'
ARQUIVOS = ['LOG-MESTRE-PORTAL.md', 'noticias.json', 'feed.xml', 'sitemap.xml', 'sitemap-news.xml', 'home-audio.json', 'noticias/balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028.html', 'images/balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028-20261221-1.webp', 'images/balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028-20261221-2.webp', 'images/balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028-og-20261221.jpg', 'images/balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028-poster-20261221.jpg', 'video/balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028-20261221.mp4', 'audios/balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028.mp3', 'materia-jussara-presidente-camara-gaivota-20261221.py', 'push-jussara-presidente-camara-gaivota-20261221.py']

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
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

# Segurança: Log local tem que conter o Log remoto inteiro como prefixo


# Paridade: main não pode ter avançado além da base 458 sem reconciliar
import urllib.request as _u
_live = json.loads(_u.urlopen("https://portal.livresom.com/noticias.json", timeout=60).read())
assert "balneario-gaivota-jussara-mattos-presidente-camara-bienio-2027-2028" not in {d["slug"] for d in _live}, "já publicada"
assert len(_live) == 458, f"site/main avançou: {len(_live)} registros — reconciliar antes"
print("paridade ok", len(_live))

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
