#!/usr/bin/env python3
"""Publica Brasil e Mundo 13:35 de 19/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 13:35 19/12: 7 matérias novas (Moraes reduz penas de mais 40 condenados do 8/1, IFI dívida 109,7% do PIB, democratas EUA agenda 100 horas, Colômbia reforma fiscal, Costa Rica extrada chefe do narcotráfico, Rússia juros 14%, Conab safra 365,3 mi t)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1335-20261219.py', 'artigos-1335-20261219-dados.py', 'push-brasil-e-mundo-1335-20261219.py', 'brasil-e-mundo/moraes-reduz-penas-mais-40-condenados-8-janeiro-total-107.html', 'images/brasil-mundo-stf-praca-tres-poderes-entardecer-20261219-1335.webp', 'audios/moraes-reduz-penas-mais-40-condenados-8-janeiro-total-107.mp3', 'brasil-e-mundo/ifi-divida-publica-109-7-pib-2037-ajuste-insuficiente.html', 'images/brasil-mundo-congresso-nacional-esplanada-brasilia-20261219-1335.webp', 'audios/ifi-divida-publica-109-7-pib-2037-ajuste-insuficiente.mp3', 'brasil-e-mundo/democratas-eua-agenda-primeiras-100-horas-congresso-medicaid-ira-tarifas.html', 'images/brasil-mundo-capitolio-eua-amanhecer-washington-20261219-1335.webp', 'audios/democratas-eua-agenda-primeiras-100-horas-congresso-medicaid-ira-tarifas.mp3', 'brasil-e-mundo/colombia-congresso-aprova-reforma-fiscal-metade-pretendido.html', 'images/brasil-mundo-congresso-colombia-praca-bolivar-bogota-20261219-1335.webp', 'audios/colombia-congresso-aprova-reforma-fiscal-metade-pretendido.mp3', 'brasil-e-mundo/costa-rica-extrada-chefe-narcotrafico-estados-unidos-sinaloa.html', 'images/brasil-mundo-aviao-aeroporto-tropical-costa-rica-20261219-1335.webp', 'audios/costa-rica-extrada-chefe-narcotrafico-estados-unidos-sinaloa.mp3', 'brasil-e-mundo/banco-central-russia-mantem-juros-14-alerta-alta-2027-drones.html', 'images/brasil-mundo-refinaria-petroleo-inverno-russia-20261219-1335.webp', 'audios/banco-central-russia-mantem-juros-14-alerta-alta-2027-drones.mp3', 'brasil-e-mundo/conab-safra-graos-365-milhoes-toneladas-soja-181-milhoes.html', 'images/brasil-mundo-colheitadeira-lavoura-soja-por-sol-20261219-1335.webp', 'audios/conab-safra-graos-365-milhoes-toneladas-soja-181-milhoes.mp3']
BASE_SHA = Path("/tmp/bm1335/main-sha.txt").read_text().strip()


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
