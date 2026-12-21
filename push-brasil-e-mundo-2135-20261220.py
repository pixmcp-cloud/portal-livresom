#!/usr/bin/env python3
"""Publica Brasil e Mundo 21:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 21:35 20/12: 7 matérias novas (Israel dá três meses para Hamas se desarmar, Braathen vence Alta Badia e abre 171 pontos, resgate em mina na Índia com 50 mortos, Rubio chama Cuba de Estado falido, PoderData 66% apoiam corte de gastos, BYD passa Hyundai no Brasil, onda de calor na Austrália com Melbourne a 41 graus)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-2135-20261220.py', 'artigos-2135-20261220-dados.py', 'push-brasil-e-mundo-2135-20261220.py', 'brasil-e-mundo/israel-da-tres-meses-hamas-desarmar-gaza-liberman-ameaca-agir.html', 'images/brasil-mundo-mesa-reuniao-mapa-gaza-entardecer-20261220-2135.webp', 'audios/israel-da-tres-meses-hamas-desarmar-gaza-liberman-ameaca-agir.mp3', 'brasil-e-mundo/lucas-pinheiro-braathen-vence-alta-badia-quarta-vitoria-slalom-gigante-temporada.html', 'images/brasil-mundo-esquiador-verde-amarelo-slalom-chuva-alpes-20261220-2135.webp', 'audios/lucas-pinheiro-braathen-vence-alta-badia-quarta-vitoria-slalom-gigante-temporada.mp3', 'brasil-e-mundo/resgate-mina-carvao-india-fase-final-50-mortos-oito-desaparecidos.html', 'images/brasil-mundo-resgate-mergulhadores-mina-carvao-india-20261220-2135.webp', 'audios/resgate-mina-carvao-india-fase-final-50-mortos-oito-desaparecidos.mp3', 'brasil-e-mundo/rubio-chama-cuba-estado-falido-diz-mudanca-politica-levara-tempo.html', 'images/brasil-mundo-havana-carros-classicos-ceu-tempestade-20261220-2135.webp', 'audios/rubio-chama-cuba-estado-falido-diz-mudanca-politica-levara-tempo.mp3', 'brasil-e-mundo/poderdata-66-por-cento-apoiam-corte-gastos-mas-rejeitam-mexer-bolsa-familia.html', 'images/brasil-mundo-familia-contas-calculadora-cozinha-20261220-2135.webp', 'audios/poderdata-66-por-cento-apoiam-corte-gastos-mas-rejeitam-mexer-bolsa-familia.mp3', 'brasil-e-mundo/byd-passa-hyundai-brasil-chinesas-avancam-mercados-fabricas-coreanas.html', 'images/brasil-mundo-carros-eletricos-patio-concessionaria-entardecer-20261220-2135.webp', 'audios/byd-passa-hyundai-brasil-chinesas-avancam-mercados-fabricas-coreanas.mp3', 'brasil-e-mundo/australia-alerta-onda-calor-cinco-estados-melbourne-41-graus-antes-natal.html', 'images/brasil-mundo-rua-melbourne-sol-forte-sombra-20261220-2135.webp', 'audios/australia-alerta-onda-calor-cinco-estados-melbourne-41-graus-antes-natal.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-2135-20261220/base-sha.txt").read_text().strip()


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
