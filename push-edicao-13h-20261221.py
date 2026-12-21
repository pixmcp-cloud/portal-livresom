#!/usr/bin/env python3
"""Publica edição 08h 21/12 em UM commit."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Edição das 13h 21/12: 1º Moto Verão no Arroio do Silva e risco moderado de temporais ter–qui'
ARQUIVOS = ['LOG-MESTRE-PORTAL.md', 'noticias.json', 'feed.xml', 'sitemap.xml', 'sitemap-news.xml', 'home-audio.json',
 'noticias/arroio-do-silva-1-moto-verao-30-janeiro-2027-centro.html',
 'noticias/defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus.html',
 'images/arroio-do-silva-1-moto-verao-30-janeiro-2027-centro-20261221.webp',
 'images/arroio-do-silva-1-moto-verao-30-janeiro-2027-centro-20261221-og.jpg',
 'audios/arroio-do-silva-1-moto-verao-30-janeiro-2027-centro.mp3',
 'audios/defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus-v14.mp3',
 'instagram/rotina-log.md', 'edicao-13h-20261221.py', 'push-edicao-13h-20261221.py']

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
status, blob = api("GET", f"/repos/{OWNER}/{REPO}/git/blobs/{remote['LOG-MESTRE-PORTAL.md']}")
assert status == 200
log_remoto = base64.b64decode(blob["content"])
log_local = (BASE / 'LOG-MESTRE-PORTAL.md').read_bytes()
if "Edição das 12h".encode() not in log_local or "Revisão de visibilidade no Google".encode() not in log_local:
    print("LOG local sem historico reconciliado — parar"); sys.exit(2)
assert log_local.startswith(log_remoto), "log local nao contem remoto como prefixo"
print("log remoto é prefixo do local ok; acréscimo:", len(log_local) - len(log_remoto), "bytes")
status, blob = api("GET", f"/repos/{OWNER}/{REPO}/git/blobs/{remote['instagram/rotina-log.md']}")
rot_remoto = base64.b64decode(blob["content"]); rot_local = (BASE / 'instagram/rotina-log.md').read_bytes()
assert rot_local.startswith(rot_remoto), "rotina-log local nao contem remoto como prefixo"
print("rotina-log prefixo ok")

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
