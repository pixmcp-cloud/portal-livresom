#!/usr/bin/env python3
"""Publica Brasil e Mundo 17:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 17:35 18/12: 7 matérias novas (BRB, código STF, Tesouro, IFI, dólar, carros elétricos UE-Reino Unido, Índia)"
ARQUIVOS = ["brasil-mundo.json", "brasil-e-mundo.html", "sitemap.xml", "LOG-MESTRE-PORTAL.md",
            "artigos-1735-20261218.py", "artigos-1735-20261218-dados.py", "push-brasil-e-mundo-1735-20261218.py"]
ARQUIVOS += ["brasil-e-mundo/fux-homologa-acordo-uniao-gdf-socorrer-brb-caixa.html", "images/brasil-mundo-agencia-bancaria-brasilia-fila-entardecer-20261218-1735.webp", "audios/fux-homologa-acordo-uniao-gdf-socorrer-brb-caixa.mp3"]
ARQUIVOS += ["brasil-e-mundo/fachin-codigo-conduta-ministros-stf-90-dias-carmen-lucia.html", "images/brasil-mundo-plenario-supremo-tribunal-brasilia-colunas-20261218-1735.webp", "audios/fachin-codigo-conduta-ministros-stf-90-dias-carmen-lucia.mp3"]
ARQUIVOS += ["brasil-e-mundo/tesouro-divida-publica-federal-115-trilhoes-2027-plano.html", "images/brasil-mundo-grafico-divida-publica-tela-bolsa-brasilia-20261218-1735.webp", "audios/tesouro-divida-publica-federal-115-trilhoes-2027-plano.mp3"]
ARQUIVOS += ["brasil-e-mundo/ifi-divida-publica-1097-por-cento-pib-2037-pacote-fiscal.html", "images/brasil-mundo-relatorio-fiscal-grafico-crescente-mesa-congresso-20261218-1735.webp", "audios/ifi-divida-publica-1097-por-cento-pib-2037-pacote-fiscal.mp3"]
ARQUIVOS += ["brasil-e-mundo/dolar-fecha-56593-cai-159-por-cento-semana-ibovespa-estavel.html", "images/brasil-mundo-notas-dolar-real-mesa-cambio-sao-paulo-20261218-1735.webp", "audios/dolar-fecha-56593-cai-159-por-cento-semana-ibovespa-estavel.mp3"]
ARQUIVOS += ["brasil-e-mundo/uniao-europeia-reino-unido-adiam-dois-anos-regras-carros-eletricos.html", "images/brasil-mundo-carro-eletrico-porto-europeu-navio-cargueiro-20261218-1735.webp", "audios/uniao-europeia-reino-unido-adiam-dois-anos-regras-carros-eletricos.mp3"]
ARQUIVOS += ["brasil-e-mundo/india-ata-juros-alta-forte-6-por-cento-inflacao-expectativas.html", "images/brasil-mundo-banco-central-india-mumbai-transito-20261218-1735.webp", "audios/india-ata-juros-alta-forte-6-por-cento-inflacao-expectativas.mp3"]
BASE_SHA = Path("/tmp/portal-main-1735.txt").read_text().strip()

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
