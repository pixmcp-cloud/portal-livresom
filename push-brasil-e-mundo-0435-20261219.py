#!/usr/bin/env python3
"""Publica Brasil e Mundo 23:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 04:35 19/12: 7 matérias novas (salário mínimo 2027, mpox SP, Sarney UTI, Mais Médicos, Minha Casa, PL big techs, Iêmen)"
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-0435-20261219.py', 'artigos-0435-20261219-dados.py', 'push-brasil-e-mundo-0435-20261219.py', 'brasil-e-mundo/salario-minimo-1743-reais-2027-orcamento-inss-bpc.html', 'images/brasil-mundo-trabalhador-cedulas-real-carteira-20261219-0435.webp', 'audios/salario-minimo-1743-reais-2027-orcamento-inss-bpc.mp3', 'brasil-e-mundo/mpox-sao-paulo-recebe-3-mil-frascos-vacina-brasil-3185-casos-2026.html', 'images/brasil-mundo-profissional-saude-frasco-vacina-mpox-20261219-0435.webp', 'audios/mpox-sao-paulo-recebe-3-mil-frascos-vacina-brasil-3185-casos-2026.mp3', 'brasil-e-mundo/sarney-estavel-uti-sirio-libanes-broncopneumonia-96-anos.html', 'images/brasil-mundo-jose-sarney-terno-retrato-20261219-0435.webp', 'audios/sarney-estavel-uti-sirio-libanes-broncopneumonia-96-anos.mp3', 'brasil-e-mundo/mais-medicos-791-vagas-588-municipios-bolsa-141-mil.html', 'images/brasil-mundo-medica-posto-saude-interior-20261219-0435.webp', 'audios/mais-medicos-791-vagas-588-municipios-bolsa-141-mil.mp3', 'brasil-e-mundo/minha-casa-minha-vida-juros-menores-teto-290-mil-2027.html', 'images/brasil-mundo-familia-chaves-casa-popular-20261219-0435.webp', 'audios/minha-casa-minha-vida-juros-menores-teto-290-mil-2027.mp3', 'brasil-e-mundo/senado-aprova-pl-mercados-digitais-cade-big-techs-sancao.html', 'images/brasil-mundo-plenario-senado-votacao-20261219-0435.webp', 'audios/senado-aprova-pl-mercados-digitais-cade-big-techs-sancao.mp3', 'brasil-e-mundo/guerra-iemen-400-mil-deslocados-onu-catastrofe-humanitaria.html', 'images/brasil-mundo-familias-deslocadas-cidade-iemen-20261219-0435.webp', 'audios/guerra-iemen-400-mil-deslocados-onu-catastrofe-humanitaria.mp3']
BASE_SHA = Path("/tmp/bm0435/main-sha.txt").read_text().strip()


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
