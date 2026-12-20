#!/usr/bin/env python3
"""Publica Brasil e Mundo 15:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 15:35 20/12: 7 matérias novas (Alckmin define frentes contra o crime organizado na Segurança Pública, STF deixa uberização e pejotização para 2027, Gilmar critica liminares autofágicas, Moretti projeta superávit de até R$ 80 bilhões em 2027, Senado aprova carros voadores no transporte urbano, Senado dos EUA vai investigar guerra com o Irã, Catherine Pollard para chefia interina da ONU)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1535-20261220.py', 'artigos-1535-20261220-dados.py', 'push-brasil-e-mundo-1535-20261220.py', 'brasil-e-mundo/alckmin-seguranca-publica-retomada-territorial-asfixia-financeira-crimes-digitais.html', 'images/brasil-mundo-formatura-agentes-federais-brasilia-20261220-1535.webp', 'audios/alckmin-seguranca-publica-retomada-territorial-asfixia-financeira-crimes-digitais.mp3', 'brasil-e-mundo/stf-encerra-ano-sem-decidir-uberizacao-pejotizacao-laqueadura-2027.html', 'images/brasil-mundo-entregador-motorista-aplicativo-avenida-20261220-1535.webp', 'audios/stf-encerra-ano-sem-decidir-uberizacao-pejotizacao-laqueadura-2027.mp3', 'brasil-e-mundo/gilmar-mendes-liminares-autofagicas-propoe-impedir-ministro-anular-decisao-colega-stf.html', 'images/brasil-mundo-sala-julgamento-bancada-processo-20261220-1535.webp', 'audios/gilmar-mendes-liminares-autofagicas-propoe-impedir-ministro-anular-decisao-colega-stf.mp3', 'brasil-e-mundo/moretti-rebate-ifi-projeta-superavit-80-bilhoes-2027-contas-publicas.html', 'images/brasil-mundo-grafico-divida-escritorio-brasilia-20261220-1535.webp', 'audios/moretti-rebate-ifi-projeta-superavit-80-bilhoes-2027-contas-publicas.mp3', 'brasil-e-mundo/senado-aprova-carros-voadores-transporte-urbano-evtol-pl-743-camara.html', 'images/brasil-mundo-evtol-vertiporto-topo-predio-entardecer-20261220-1535.webp', 'audios/senado-aprova-carros-voadores-transporte-urbano-evtol-pl-743-camara.mp3', 'brasil-e-mundo/senado-eua-investigar-como-trump-levou-pais-guerra-ira-coons-reuters.html', 'images/brasil-mundo-capitolio-washington-amanhecer-nublado-20261220-1535.webp', 'audios/senado-eua-investigar-como-trump-levou-pais-guerra-ira-coons-reuters.mp3', 'brasil-e-mundo/onu-catherine-pollard-chefia-interina-guterres-conselho-seguranca-impasse.html', 'images/brasil-mundo-sede-onu-nova-york-bandeiras-20261220-1535.webp', 'audios/onu-catherine-pollard-chefia-interina-guterres-conselho-seguranca-impasse.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-1535-20261220/base-sha.txt").read_text().strip()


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
