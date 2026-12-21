#!/usr/bin/env python3
"""Publica Brasil e Mundo 00:35 de 21/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 00:35 21/12: 7 matérias novas (Lula descarta pandemia de mpox e promete vacina, STJ nega prorrogação das patentes do Ozempic e do Rybelsus, WAICO de IA liderada pela China começa em Xangai com Brasil fundador, Marcos indica Sotto vice das Filipinas, coalizão retira apoio ao premiê da Malásia, Coreia do Sul nega conversas sobre retirada de tropas dos EUA, Brasil usa IA generativa acima da média mundial)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-0035-20261221.py', 'artigos-0035-20261221-dados.py', 'push-brasil-e-mundo-0035-20261221.py', 'brasil-e-mundo/lula-descarta-pandemia-mpox-promete-vacina-100-mil-doses.html', 'images/brasil-mundo-vacinacao-posto-saude-mpox-20261221-0035.webp', 'audios/lula-descarta-pandemia-mpox-promete-vacina-100-mil-doses.mp3', 'brasil-e-mundo/stj-nega-prorrogacao-patentes-ozempic-rybelsus-novo-nordisk.html', 'images/brasil-mundo-canetas-injetaveis-farmacia-patente-20261221-0035.webp', 'audios/stj-nega-prorrogacao-patentes-ozempic-rybelsus-novo-nordisk.mp3', 'brasil-e-mundo/waico-organizacao-mundial-ia-china-comeca-funcionar-xangai-brasil-fundador.html', 'images/brasil-mundo-conferencia-internacional-xangai-ia-20261221-0035.webp', 'audios/waico-organizacao-mundial-ia-china-comeca-funcionar-xangai-brasil-fundador.mp3', 'brasil-e-mundo/marcos-indica-vicente-sotto-vice-presidente-filipinas-apos-destituicao-duterte.html', 'images/brasil-mundo-plenario-congresso-filipinas-bandeira-20261221-0035.webp', 'audios/marcos-indica-vicente-sotto-vice-presidente-filipinas-apos-destituicao-duterte.mp3', 'brasil-e-mundo/malasia-barisan-nasional-retira-apoio-anwar-ministros-renunciam.html', 'images/brasil-mundo-kuala-lumpur-torres-petronas-entardecer-20261221-0035.webp', 'audios/malasia-barisan-nasional-retira-apoio-anwar-ministros-renunciam.mp3', 'brasil-e-mundo/coreia-sul-nega-conversas-retirada-tropas-eua-apos-fala-trump.html', 'images/brasil-mundo-soldados-base-militar-coreia-sul-amanhecer-20261221-0035.webp', 'audios/coreia-sul-nega-conversas-retirada-tropas-eua-apos-fala-trump.mp3', 'brasil-e-mundo/brasil-usa-ia-generativa-acima-media-mundial-20-2-por-cento-microsoft.html', 'images/brasil-mundo-profissional-escritorio-tecnologia-sao-paulo-20261221-0035.webp', 'audios/brasil-usa-ia-generativa-acima-media-mundial-20-2-por-cento-microsoft.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-0035-20261221/base-sha.txt").read_text().strip()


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
