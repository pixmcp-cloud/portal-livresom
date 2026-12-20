#!/usr/bin/env python3
"""Publica Brasil e Mundo 17:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 17:35 20/12: 7 matérias novas (TSE abre investigação contra Flávio Bolsonaro e prefeito de Salvador por ônibus no segundo turno, Ucrânia garante US$ 3,15 bilhões do Canadá para 2027, Senado dos EUA aperta exportação de chips de IA à China, Lula com contas a acertar no novo Congresso, compras de Natal para a última semana, Lula explica episódio com Trump no G20, Azzolin desiste de pódio no esqui após assédio online)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1735-20261220.py', 'artigos-1735-20261220-dados.py', 'push-brasil-e-mundo-1735-20261220.py', 'brasil-e-mundo/tse-abre-investigacao-flavio-bolsonaro-bruno-reis-onibus-salvador-segundo-turno.html', 'images/brasil-mundo-onibus-garagem-amanhecer-20261220-1735.webp', 'audios/tse-abre-investigacao-flavio-bolsonaro-bruno-reis-onibus-salvador-segundo-turno.mp3', 'brasil-e-mundo/ucrania-garante-us-3-15-bilhoes-canada-orcamento-2027-zelenski.html', 'images/brasil-mundo-bandeiras-ucrania-canada-neve-20261220-1735.webp', 'audios/ucrania-garante-us-3-15-bilhoes-canada-orcamento-2027-zelenski.mp3', 'brasil-e-mundo/senado-eua-aprova-controles-exportacao-chips-ia-china-nvidia.html', 'images/brasil-mundo-chips-ia-placa-circuito-laboratorio-20261220-1735.webp', 'audios/senado-eua-aprova-controles-exportacao-chips-ia-china-nvidia.mp3', 'brasil-e-mundo/lula-novo-congresso-2027-indicacao-stf-agencias-mps-bets-desenrola.html', 'images/brasil-mundo-congresso-nacional-brasilia-entardecer-20261220-1735.webp', 'audios/lula-novo-congresso-2027-indicacao-stf-agencias-mps-bets-desenrola.mp3', 'brasil-e-mundo/compras-natal-76-7-por-cento-consumidores-lista-aberta-ultima-semana-reclame-aqui.html', 'images/brasil-mundo-shopping-natal-sacolas-decoracao-20261220-1735.webp', 'audios/compras-natal-76-7-por-cento-consumidores-lista-aberta-ultima-semana-reclame-aqui.mp3', 'brasil-e-mundo/lula-nao-levantou-trump-g20-lambecao-jantar-big-techs.html', 'images/brasil-mundo-mesa-cupula-internacional-bandeiras-20261220-1735.webp', 'audios/lula-nao-levantou-trump-g20-lambecao-jantar-big-techs.mp3', 'brasil-e-mundo/azzolin-desiste-primeiro-podio-copa-mundo-esqui-assedio-online-val-disere.html', 'images/brasil-mundo-esquiador-slalom-alpes-balizas-20261220-1735.webp', 'audios/azzolin-desiste-primeiro-podio-copa-mundo-esqui-assedio-online-val-disere.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-1735-20261220/base-sha.txt").read_text().strip()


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
