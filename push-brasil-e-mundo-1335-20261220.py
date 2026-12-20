#!/usr/bin/env python3
"""Publica Brasil e Mundo 13:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 13:35 20/12: 7 matérias novas (turismo internacional recorde de US$ 10,1 bilhões no Brasil, inadimplência das empresas bate recorde com 9,5 milhões de CNPJs negativados, Paquistão diz que quatro cidadãos foram mortos em ataque no Irã, mergulhadores do Exército buscam mineiros na Índia após explosão que matou 50, Senado dos EUA confirma Brian Johnson no CFPB, republicanos fecham corrida por juízes de Trump com 313 confirmados, Alphabet paga US$ 362 milhões de imposto na UE fora da Irlanda)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1335-20261220.py', 'artigos-1335-20261220-dados.py', 'push-brasil-e-mundo-1335-20261220.py', 'brasil-e-mundo/turismo-internacional-recorde-us-10-1-bilhoes-brasil-janeiro-novembro-2026.html', 'images/brasil-mundo-praia-turistas-calcadao-entardecer-20261220-1335.webp', 'audios/turismo-internacional-recorde-us-10-1-bilhoes-brasil-janeiro-novembro-2026.mp3', 'brasil-e-mundo/inadimplencia-empresas-recorde-9-5-milhoes-cnpjs-negativados-serasa-outubro.html', 'images/brasil-mundo-loja-porta-aco-rua-comercial-amanhecer-20261220-1335.webp', 'audios/inadimplencia-empresas-recorde-9-5-milhoes-cnpjs-negativados-serasa-outubro.mp3', 'brasil-e-mundo/paquistao-diz-quatro-cidadaos-mortos-ataque-ira-sistao-baluchistao.html', 'images/brasil-mundo-estrada-desertica-montanhas-entardecer-20261220-1335.webp', 'audios/paquistao-diz-quatro-cidadaos-mortos-ataque-ira-sistao-baluchistao.mp3', 'brasil-e-mundo/mergulhadores-exercito-india-busca-mineiros-explosao-matou-50-semana.html', 'images/brasil-mundo-entrada-mina-carvao-equipes-resgate-20261220-1335.webp', 'audios/mergulhadores-exercito-india-busca-mineiros-explosao-matou-50-semana.mp3', 'brasil-e-mundo/senado-eua-confirma-brian-johnson-comando-agencia-protecao-consumidor-financeiro.html', 'images/brasil-mundo-predio-governamental-colunas-washington-20261220-1335.webp', 'audios/senado-eua-confirma-brian-johnson-comando-agencia-protecao-consumidor-financeiro.mp3', 'brasil-e-mundo/republicanos-fecham-corrida-juizes-trump-senado-eua-313-confirmados.html', 'images/brasil-mundo-tribunal-federal-escadaria-marmore-entardecer-20261220-1335.webp', 'audios/republicanos-fecham-corrida-juizes-trump-senado-eua-313-confirmados.mp3', 'brasil-e-mundo/alphabet-paga-us-362-milhoes-imposto-uniao-europeia-fora-irlanda-vendas-us-100-bilhoes.html', 'images/brasil-mundo-predio-vidro-tecnologia-rua-europeia-20261220-1335.webp', 'audios/alphabet-paga-us-362-milhoes-imposto-uniao-europeia-fora-irlanda-vendas-us-100-bilhoes.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-1335-20261220/base-sha.txt").read_text().strip()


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
