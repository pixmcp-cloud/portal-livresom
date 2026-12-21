#!/usr/bin/env python3
"""Publica Brasil e Mundo 23:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 23:35 20/12: 7 matérias novas (Zelenski cobra mísseis pagos pela Europa, sensor da UFCG detecta metanol sem abrir a garrafa, inadimplência das empresas bate recorde com 9,5 milhões de CNPJs, bolsas da Ásia sobem com aposta em alta do Fed, China mantém juros pelo 19º mês, Austrália prevê queda de 25% no minério de ferro, explosão perto de Teerã mata diretor de empresa de tecnologia)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-2335-20261220.py', 'artigos-2335-20261220-dados.py', 'push-brasil-e-mundo-2335-20261220.py', 'brasil-e-mundo/zelenski-cobra-misseis-interceptores-pagos-europeus-atraso-eua-ataques-russos.html', 'images/brasil-mundo-defesa-antimisseis-neve-ucrania-noite-20261220-2335.webp', 'audios/zelenski-cobra-misseis-interceptores-pagos-europeus-atraso-eua-ataques-russos.mp3', 'brasil-e-mundo/ufcg-desenvolve-sensor-detecta-metanol-bebida-garrafa-fechada-bronze-internacional.html', 'images/brasil-mundo-laboratorio-universitario-sensor-garrafa-20261220-2335.webp', 'audios/ufcg-desenvolve-sensor-detecta-metanol-bebida-garrafa-fechada-bronze-internacional.mp3', 'brasil-e-mundo/inadimplencia-empresas-recorde-9-5-milhoes-cnpjs-negativados-serasa-254-bilhoes.html', 'images/brasil-mundo-pequeno-comercio-prateleiras-vazias-boletos-20261220-2335.webp', 'audios/inadimplencia-empresas-recorde-9-5-milhoes-cnpjs-negativados-serasa-254-bilhoes.mp3', 'brasil-e-mundo/bolsas-asia-sobem-mercado-aposta-83-por-cento-alta-juros-fed-janeiro-petroleo-90-dolares.html', 'images/brasil-mundo-pregao-bolsa-asiatica-monitores-graficos-20261220-2335.webp', 'audios/bolsas-asia-sobem-mercado-aposta-83-por-cento-alta-juros-fed-janeiro-petroleo-90-dolares.mp3', 'brasil-e-mundo/china-mantem-juros-referencia-19-mes-seguido-lpr-3-por-cento.html', 'images/brasil-mundo-banco-central-china-pequim-amanhecer-20261220-2335.webp', 'audios/china-mantem-juros-referencia-19-mes-seguido-lpr-3-por-cento.mp3', 'brasil-e-mundo/australia-preve-queda-25-por-cento-valor-exportacoes-minerio-ferro-ate-2031-pressao-china.html', 'images/brasil-mundo-mina-minerio-ferro-deserto-australia-20261220-2335.webp', 'audios/australia-preve-queda-25-por-cento-valor-exportacoes-minerio-ferro-ate-2031-pressao-china.mp3', 'brasil-e-mundo/explosao-picape-perto-teera-mata-diretor-empresa-tecnologia-motorista-ira.html', 'images/brasil-mundo-rua-cidade-iraniana-fumaca-entardecer-20261220-2335.webp', 'audios/explosao-picape-perto-teera-mata-diretor-empresa-tecnologia-motorista-ira.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-2335-20261220/base-sha.txt").read_text().strip()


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
