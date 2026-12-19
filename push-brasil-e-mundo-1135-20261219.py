#!/usr/bin/env python3
"""Publica Brasil e Mundo 11:35 de 19/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 11:35 19/12: 7 matérias novas (EUA planejamento militar Cuba, dívida federal R$ 11,5 tri, FMI US$ 755 mi Congo ebola, lei agrícola EUA 88 a 9, Fiji seca El Niño, Plano Nacional de Cultura até 2036, carretas Agora Tem Especialistas 1,8 milhão)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1135-20261219.py', 'artigos-1135-20261219-dados.py', 'push-brasil-e-mundo-1135-20261219.py', 'brasil-e-mundo/eua-planejamento-militar-cuba-operacao-especiais-cnn.html', 'images/brasil-mundo-havana-carros-antigos-mar-20261219-1135.webp', 'audios/eua-planejamento-militar-cuba-operacao-especiais-cnn.mp3', 'brasil-e-mundo/divida-publica-federal-115-trilhoes-2027-tesouro-selic.html', 'images/brasil-mundo-tesouro-nacional-brasilia-colunas-20261219-1135.webp', 'audios/divida-publica-federal-115-trilhoes-2027-tesouro-selic.mp3', 'brasil-e-mundo/fmi-libera-755-milhoes-congo-ebola-bundibugyo.html', 'images/brasil-mundo-equipe-saude-protecao-centro-tratamento-20261219-1135.webp', 'audios/fmi-libera-755-milhoes-congo-ebola-bundibugyo.mp3', 'brasil-e-mundo/senado-eua-aprova-lei-agricola-cinco-anos-88-9-etanol.html', 'images/brasil-mundo-colheitadeira-campo-milho-por-sol-20261219-1135.webp', 'audios/senado-eua-aprova-lei-agricola-cinco-anos-88-9-etanol.mp3', 'brasil-e-mundo/fiji-prorroga-estado-desastre-seca-el-nino-agua-critica.html', 'images/brasil-mundo-reservatorio-seco-terra-rachada-palmeiras-20261219-1135.webp', 'audios/fiji-prorroga-estado-desastre-seca-el-nino-agua-critica.mp3', 'brasil-e-mundo/plano-nacional-cultura-lei-15584-ate-2036-aldir-blanc.html', 'images/brasil-mundo-festival-cultura-popular-entardecer-20261219-1135.webp', 'audios/plano-nacional-cultura-lei-15584-ate-2036-aldir-blanc.mp3', 'brasil-e-mundo/carretas-agora-tem-especialistas-18-milhao-procedimentos-sus.html', 'images/brasil-mundo-carreta-saude-praca-interior-20261219-1135.webp', 'audios/carretas-agora-tem-especialistas-18-milhao-procedimentos-sus.mp3']
BASE_SHA = Path("/tmp/bm1135/main-sha.txt").read_text().strip()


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
if atual != BASE_SHA:
    print("MAIN ANDOU desde a sincronização — parar e reconciliar"); sys.exit(2)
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
