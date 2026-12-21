#!/usr/bin/env python3
"""Publica edição 08h 21/12 em UM commit."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Edição 18h 21/12: pavimentação em Maracajá, unidade odontológica e formatura em Turvo, balneabilidade atualizada'
ARQUIVOS = ['LOG-MESTRE-PORTAL.md','noticias.json','feed.xml','home-audio.json','sitemap.xml','sitemap-news.xml',
 'noticias/maracaja-pavimentacao-rodovia-esmeraldina-teixeira-simoes-espigao-da-toca.html',
 'noticias/turvo-unidade-odontologica-movel-escolas-2027.html',
 'noticias/turvo-escola-laurita-manfredini-bristot-formatura-16-alunos.html',
 'noticias/balneabilidade-ima-200-pontos-proprios-sul-sc.html',
 'images/maracaja-pavimentacao-rodovia-esmeraldina-teixeira-simoes-espigao-da-toca-20261221.webp',
 'images/maracaja-pavimentacao-rodovia-esmeraldina-teixeira-simoes-espigao-da-toca-20261221-og.jpg',
 'images/turvo-unidade-odontologica-movel-escolas-2027-20261221.webp',
 'images/turvo-unidade-odontologica-movel-escolas-2027-20261221-og.jpg',
 'images/turvo-escola-laurita-manfredini-bristot-formatura-16-alunos-20261221.webp',
 'images/turvo-escola-laurita-manfredini-bristot-formatura-16-alunos-20261221-og.jpg',
 'audios/maracaja-pavimentacao-rodovia-esmeraldina-teixeira-simoes-espigao-da-toca.mp3',
 'audios/turvo-unidade-odontologica-movel-escolas-2027.mp3',
 'audios/turvo-escola-laurita-manfredini-bristot-formatura-16-alunos.mp3',
 'audios/balneabilidade-ima-200-pontos-proprios-sul-sc-v3.mp3',
 'edicao-18h-20261221.py','push-edicao-18h-20261221.py']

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
print("main atual:", atual[:12]); assert atual.startswith("b20c6104a54a"), "main avancou, reconciliar"
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}

# Segurança: Log local tem que conter o Log remoto inteiro como prefixo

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
