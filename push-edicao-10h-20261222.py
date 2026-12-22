#!/usr/bin/env python3
"""Publica edição 20h 21/12 em UM commit."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Edição 10h 22/12: Esporte de Turvo apresenta balanço de 2026; onda de calor até sábado com até 40°C na véspera e no dia de Natal (tempo atualizado)'
ARQUIVOS = ['LOG-MESTRE-PORTAL.md','noticias.json','feed.xml','sitemap.xml','sitemap-news.xml','home-audio.json',
 'cidades/turvo.html','cidades/gaivota.html','cidades/sombrio.html',
 'noticias/turvo-esporte-balanco-2026-vereadores-professores-parceiros-prefeitura.html',
 'noticias/defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus.html',
 'images/turvo-esporte-balanco-2026-vereadores-professores-parceiros-prefeitura-20261222.webp',
 'images/turvo-esporte-balanco-2026-vereadores-professores-parceiros-prefeitura-20261222-og.jpg',
 'audios/turvo-esporte-balanco-2026-vereadores-professores-parceiros-prefeitura.mp3',
 'audios/defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus-v16.mp3',
 'edicao-10h-20261222.py','push-edicao-10h-20261222.py']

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
print("main atual:", atual[:12]); assert atual.startswith("54b788c49a68"), "main avancou, reconciliar"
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
