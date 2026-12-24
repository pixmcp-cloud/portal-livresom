#!/usr/bin/env python3
"""Publica edição 08h 24/12/2026 em UM commit (base aebdca5)."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Turvo 20 moradias Casa Catarina + Meleiro APAE 2027 + Ermo saude digital CISAMREC (pautas do Maikon 09:33, DOM/SC 5326)'
ARQUIVOS = ['noticias.json', 'feed.xml', 'home-audio.json', 'sitemap.xml', 'sitemap-news.xml', 'fontes-links.json', 'LOG-MESTRE-PORTAL.md', 'cidades/turvo.html', 'cidades/meleiro.html', 'cidades/ermo.html', 'noticias/turvo-casa-catarina-20-moradias-contrato-1-98-milhao.html', 'images/turvo-casa-catarina-20-moradias-contrato-1-98-milhao-20261224.webp', 'images/turvo-casa-catarina-20-moradias-contrato-1-98-milhao-20261224-og.jpg', 'audios/turvo-casa-catarina-20-moradias-contrato-1-98-milhao.mp3', 'noticias/meleiro-apae-servicos-mantidos-2027-aditivo.html', 'images/meleiro-apae-servicos-mantidos-2027-aditivo-20261224.webp', 'images/meleiro-apae-servicos-mantidos-2027-aditivo-20261224-og.jpg', 'audios/meleiro-apae-servicos-mantidos-2027-aditivo.mp3', 'noticias/ermo-lei-637-cisamrec-saude-digital-telemedicina.html', 'images/ermo-lei-637-cisamrec-saude-digital-telemedicina-20261224.webp', 'images/ermo-lei-637-cisamrec-saude-digital-telemedicina-20261224-og.jpg', 'audios/ermo-lei-637-cisamrec-saude-digital-telemedicina.mp3', 'publicar-turvo-meleiro-ermo-20261224.py', 'push-turvo-meleiro-ermo-20261224.py']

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
print("main atual:", atual[:12]); assert atual.startswith('11cb07ac330a'), 'main avancou, reconciliar: '+atual[:12]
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
