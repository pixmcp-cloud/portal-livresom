#!/usr/bin/env python3
"""Publica Brasil e Mundo 14:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 14:35 20/12: 7 matérias novas (Banco Central limita a R$ 7 mil uso do dinheiro recebido à noite e no fim de semana, UE mantém veto ao frango e ao mel do Brasil, Congresso aprova multa a bancos que negarem conta a políticos, lei dá 20 anos para vítima de abuso na infância pedir indenização, Trump avança venda de quase US$ 7 bilhões em armas a Israel, França detém adolescentes por plano de veneno contra partido de Mélenchon, terremoto de magnitude 5,8 no leste da Turquia)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1435-20261220.py', 'artigos-1435-20261220-dados.py', 'push-brasil-e-mundo-1435-20261220.py', 'brasil-e-mundo/banco-central-limita-uso-dinheiro-recebido-noite-fim-semana-7-mil-marco-2027.html', 'images/brasil-mundo-celular-banco-noite-sofa-abajur-20261220-1435.webp', 'audios/banco-central-limita-uso-dinheiro-recebido-noite-fim-semana-7-mil-marco-2027.mp3', 'brasil-e-mundo/uniao-europeia-mantem-veto-frango-mel-brasil-decisao-janeiro-2027.html', 'images/brasil-mundo-galpao-avicola-frangos-potes-mel-20261220-1435.webp', 'audios/uniao-europeia-mantem-veto-frango-mel-brasil-decisao-janeiro-2027.mp3', 'brasil-e-mundo/congresso-aprova-multa-bancos-negarem-conta-politicos-investigados-10-mil-dia.html', 'images/brasil-mundo-agencia-bancaria-fila-calcada-manha-20261220-1435.webp', 'audios/congresso-aprova-multa-bancos-negarem-conta-politicos-investigados-10-mil-dia.mp3', 'brasil-e-mundo/lei-15579-vitima-abuso-infancia-20-anos-pedir-indenizacao-apos-18.html', 'images/brasil-mundo-balanca-justica-martelo-tribunal-20261220-1435.webp', 'audios/lei-15579-vitima-abuso-infancia-20-anos-pedir-indenizacao-apos-18.mp3', 'brasil-e-mundo/trump-avanca-venda-quase-us-7-bilhoes-armas-israel-oposicao-democratas.html', 'images/brasil-mundo-cacas-pista-base-aerea-entardecer-20261220-1435.webp', 'audios/trump-avanca-venda-quase-us-7-bilhoes-armas-israel-oposicao-democratas.mp3', 'brasil-e-mundo/franca-detem-adolescentes-plano-veneno-sede-partido-melenchon-le-monde.html', 'images/brasil-mundo-rua-paris-viaturas-policia-isolamento-20261220-1435.webp', 'audios/franca-detem-adolescentes-plano-veneno-sede-partido-melenchon-le-monde.mp3', 'brasil-e-mundo/terremoto-magnitude-5-8-leste-turquia-ercis-sem-mortos-confirmados.html', 'images/brasil-mundo-vila-pedra-lago-montanhas-nevadas-turquia-20261220-1435.webp', 'audios/terremoto-magnitude-5-8-leste-turquia-ercis-sem-mortos-confirmados.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-1435-20261220/base-sha.txt").read_text().strip()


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
