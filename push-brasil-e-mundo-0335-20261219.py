#!/usr/bin/env python3
"""Publica Brasil e Mundo 23:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 03:35 19/12: 7 matérias novas (Zelensky trégua, Fachin/Dallagnol, BC PIB 2027, Paraguai Chaco, dengue Fiocruz, caso Master, Gaza inverno)"
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-0335-20261219.py', 'artigos-0335-20261219-dados.py', 'push-brasil-e-mundo-0335-20261219.py', 'brasil-e-mundo/zelensky-propoe-16-dias-sem-guerra-natal-ano-novo-convida-trump-kiev.html', 'images/brasil-mundo-zelensky-jornalistas-kiev-bandeira-ucrania-20261219-0335.webp', 'audios/zelensky-propoe-16-dias-sem-guerra-natal-ano-novo-convida-trump-kiev.mp3', 'brasil-e-mundo/fachin-cobra-fim-guerra-liminares-tse-decisao-dallagnol.html', 'images/brasil-mundo-fachin-plenario-stf-toga-20261219-0335.webp', 'audios/fachin-cobra-fim-guerra-liminares-tse-decisao-dallagnol.mp3', 'brasil-e-mundo/banco-central-corta-pela-metade-pib-2027-inflacao-acima-teto.html', 'images/brasil-mundo-galipolo-coletiva-banco-central-20261219-0335.webp', 'audios/banco-central-corta-pela-metade-pib-2027-inflacao-acima-teto.mp3', 'brasil-e-mundo/enchentes-deslocam-8-mil-familias-indigenas-chaco-paraguai.html', 'images/brasil-mundo-familia-indigena-estrada-alagada-chaco-20261219-0335.webp', 'audios/enchentes-deslocam-8-mil-familias-indigenas-chaco-paraguai.mp3', 'brasil-e-mundo/dengue-projecao-866-mil-casos-2027-pico-abril-fiocruz.html', 'images/brasil-mundo-agente-saude-quintal-caixa-dagua-dengue-20261219-0335.webp', 'audios/dengue-projecao-866-mil-casos-2027-pico-abril-fiocruz.mp3', 'brasil-e-mundo/caso-master-pacotes-encomendas-codigos-propina-valverde-7-meses-fora.html', 'images/brasil-mundo-malas-sacolas-mesa-investigacao-policial-20261219-0335.webp', 'audios/caso-master-pacotes-encomendas-codigos-propina-valverde-7-meses-fora.mp3', 'brasil-e-mundo/gaza-inverno-14-milhao-pessoas-tendas-chuva-frio-onu.html', 'images/brasil-mundo-campo-tendas-gaza-chuva-inverno-20261219-0335.webp', 'audios/gaza-inverno-14-milhao-pessoas-tendas-chuva-frio-onu.mp3']
BASE_SHA = Path("/tmp/bm0335/main-sha.txt").read_text().strip()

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
