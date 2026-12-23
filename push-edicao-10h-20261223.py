#!/usr/bin/env python3
"""Publica edição 09h 23/12/2026 em UM commit (base 236b0e6)."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Edição 10h 23/12/2026: Gaivota bocha praiana 32 equipes, CIAP-Sul CAPS regional, Leva e Traz Arroio do Silva e Exatoria Morro Grande'
ARQUIVOS = ['LOG-MESTRE-PORTAL.md', 'noticias.json', 'feed.xml', 'sitemap.xml', 'sitemap-news.xml', 'home-audio.json', 'cidades/gaivota.html', 'cidades/turvo.html', 'cidades/ermo.html', 'cidades/timbe-do-sul.html', 'cidades/jacinto-machado.html', 'cidades/arroio-do-silva.html', 'cidades/morro-grande.html', 'noticias/balneario-gaivota-campeonato-praiano-bocha-32-equipes-tercas.html', 'audios/balneario-gaivota-campeonato-praiano-bocha-32-equipes-tercas.mp3', 'images/balneario-gaivota-campeonato-praiano-bocha-32-equipes-tercas-20261223.webp', 'images/balneario-gaivota-campeonato-praiano-bocha-32-equipes-tercas-20261223-og.jpg', 'noticias/turvo-ermo-timbe-jacinto-diretoria-ciap-sul-caps-regional-ermo.html', 'audios/turvo-ermo-timbe-jacinto-diretoria-ciap-sul-caps-regional-ermo.mp3', 'images/turvo-ermo-timbe-jacinto-diretoria-ciap-sul-caps-regional-ermo-20261223.webp', 'images/turvo-ermo-timbe-jacinto-diretoria-ciap-sul-caps-regional-ermo-20261223-og.jpg', 'noticias/balneario-arroio-silva-leva-e-traz-sem-atendimento-natal-ano-novo.html', 'audios/balneario-arroio-silva-leva-e-traz-sem-atendimento-natal-ano-novo.mp3', 'images/balneario-arroio-silva-leva-e-traz-sem-atendimento-natal-ano-novo-20261223.webp', 'images/balneario-arroio-silva-leva-e-traz-sem-atendimento-natal-ano-novo-20261223-og.jpg', 'noticias/morro-grande-produtor-rural-redefinir-senha-exatoria-2026.html', 'audios/morro-grande-produtor-rural-redefinir-senha-exatoria-2026.mp3', 'images/morro-grande-produtor-rural-redefinir-senha-exatoria-2026-20261223.webp', 'images/morro-grande-produtor-rural-redefinir-senha-exatoria-2026-20261223-og.jpg', 'edicao-10h-20261223.py', 'push-edicao-10h-20261223.py']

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
print("main atual:", atual[:12]); assert atual.startswith('ef54c210f6da'), 'main avancou, reconciliar: '+atual[:12]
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
