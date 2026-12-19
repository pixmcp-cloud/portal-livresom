#!/usr/bin/env python3
"""Publica Brasil e Mundo 23:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 02:35 19/12: 7 matérias novas (PoderData rejeição, Moraes 8/1, Fundeb, Trump Coreia, armas Israel, Guantánamo, tarifas)"
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-0235-20261219.py', 'artigos-0235-20261219-dados.py', 'push-brasil-e-mundo-0235-20261219.py', 'brasil-e-mundo/poderdata-camara-senado-stf-rejeicao-maioria-brasileiros.html', 'images/brasil-mundo-congresso-nacional-brasilia-entardecer-20261219-0235.webp', 'audios/poderdata-camara-senado-stf-rejeicao-maioria-brasileiros.mp3', 'brasil-e-mundo/moraes-recalcula-penas-mais-30-condenados-8-janeiro-total-67.html', 'images/brasil-mundo-alexandre-moraes-plenario-stf-20261219-0235.webp', 'audios/moraes-recalcula-penas-mais-30-condenados-8-janeiro-total-67.mp3', 'brasil-e-mundo/fnde-antecipa-57-bilhoes-fundeb-estados-municipios-dezembro.html', 'images/brasil-mundo-escola-publica-estudantes-portao-20261219-0235.webp', 'audios/fnde-antecipa-57-bilhoes-fundeb-estados-municipios-dezembro.mp3', 'brasil-e-mundo/trump-ameaca-retirar-tropas-coreia-do-sul-seul-pagar-mais.html', 'images/brasil-mundo-trump-reporter-bandeiras-eua-coreia-20261219-0235.webp', 'audios/trump-ameaca-retirar-tropas-coreia-do-sul-seul-pagar-mais.mp3', 'brasil-e-mundo/eua-avancam-venda-quase-7-bilhoes-armas-israel.html', 'images/brasil-mundo-aviao-carga-militar-equipamentos-israel-20261219-0235.webp', 'audios/eua-avancam-venda-quase-7-bilhoes-armas-israel.mp3', 'brasil-e-mundo/juiza-barra-detencao-migrantes-guantanamo-trump.html', 'images/brasil-mundo-cerca-base-militar-costa-caribe-20261219-0235.webp', 'audios/juiza-barra-detencao-migrantes-guantanamo-trump.mp3', 'brasil-e-mundo/eua-reembolso-tarifas-pequenos-importadores-30-bilhoes.html', 'images/brasil-mundo-porto-conteineres-guindastes-navio-20261219-0235.webp', 'audios/eua-reembolso-tarifas-pequenos-importadores-30-bilhoes.mp3']
BASE_SHA = Path("/tmp/bm0235/main-sha.txt").read_text().strip()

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
