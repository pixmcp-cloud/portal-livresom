#!/usr/bin/env python3
"""Publica Brasil e Mundo 06:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 06:35 20/12: 7 matérias novas (Ucrânia ataca ponte de Kerch com mais de 200 drones e mísseis e trens param, inteligência dos EUA aponta GRU russo por explosões na Sérvia com 16 mortos, emendas parlamentares crescem 495% desde 2015 e batem recorde, setor produtivo elogia adiamento da reforma tributária, Japão promete US$ 3,5 bilhões à Ucrânia via Banco Mundial, Estônia alerta que Rússia pode estar pronta para nova guerra em 2028, River goleia Belgrano por 4 a 0 e leva Troféu de Campeões)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-0635-20261220.py', 'artigos-0635-20261220-dados.py', 'push-brasil-e-mundo-0635-20261220.py', 'brasil-e-mundo/ucrania-ataca-ponte-kerch-200-drones-misseis-trens-param-domingo.html', 'images/brasil-mundo-ponte-kerch-amanhecer-20261220-0635.webp', 'audios/ucrania-ataca-ponte-kerch-200-drones-misseis-trens-param-domingo.mp3', 'brasil-e-mundo/inteligencia-eua-aponta-gru-russo-explosoes-fabrica-servia-16-mortos.html', 'images/brasil-mundo-fabrica-explosivos-servia-escombros-20261220-0635.webp', 'audios/inteligencia-eua-aponta-gru-russo-explosoes-fabrica-servia-16-mortos.mp3', 'brasil-e-mundo/emendas-parlamentares-crescem-495-desde-2015-recorde-57-4-bilhoes-2027.html', 'images/brasil-mundo-congresso-plenario-votacao-20261220-0635.webp', 'audios/emendas-parlamentares-crescem-495-desde-2015-recorde-57-4-bilhoes-2027.mp3', 'brasil-e-mundo/setor-produtivo-elogia-adiamento-reforma-tributaria-60-dias-marco-2027.html', 'images/brasil-mundo-empresarios-reuniao-sao-paulo-20261220-0635.webp', 'audios/setor-produtivo-elogia-adiamento-reforma-tributaria-60-dias-marco-2027.mp3', 'brasil-e-mundo/japao-promete-us-35-bilhoes-ucrania-banco-mundial-orcamento-2027.html', 'images/brasil-mundo-toquio-ministerio-bandeira-japao-20261220-0635.webp', 'audios/japao-promete-us-35-bilhoes-ucrania-banco-mundial-orcamento-2027.mp3', 'brasil-e-mundo/estonia-alerta-russia-pronta-nova-guerra-otan-2028.html', 'images/brasil-mundo-soldados-fronteira-neve-baltico-20261220-0635.webp', 'audios/estonia-alerta-russia-pronta-nova-guerra-otan-2028.mp3', 'brasil-e-mundo/river-plate-goleia-belgrano-4-a-0-trofeu-campeoes-segundo-titulo-semana.html', 'images/brasil-mundo-time-branco-vermelho-trofeu-estadio-20261220-0635.webp', 'audios/river-plate-goleia-belgrano-4-a-0-trofeu-campeoes-segundo-titulo-semana.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-0635-20261220/base-sha.txt").read_text().strip()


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
