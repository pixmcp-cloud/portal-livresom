#!/usr/bin/env python3
"""Publica Brasil e Mundo 20:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 20:35 20/12: 7 matérias novas + desfecho do Paulistão Feminino (houthis atacam píer de Jazan, Vivaxin contra malária vivax em teste em humanos, candidata a vacina da dengue da Unicamp, El Niño com 75 mortos no Equador, vazamento de dados na Eurostar, IPO da Pernod Ricard Índia, federação indiana deve por amistoso com o Brasil; Palmeiras tricampeão paulista feminino)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-2035-20261220.py', 'artigos-2035-20261220-dados.py', 'push-brasil-e-mundo-2035-20261220.py', 'brasil-e-mundo/ferroviaria-palmeiras-decidem-paulistao-feminino-domingo-fonte-luminosa.html', 'audios/ferroviaria-palmeiras-decidem-paulistao-feminino-domingo-fonte-luminosa-v2.mp3', 'brasil-e-mundo/houthis-atacam-pier-porto-industrial-jazan-arabia-saudita-coalizao.html', 'images/brasil-mundo-porto-jazan-mar-vermelho-noite-fumaca-20261220-2035.webp', 'audios/houthis-atacam-pier-porto-industrial-jazan-arabia-saudita-coalizao.mp3', 'brasil-e-mundo/vacina-brasileira-malaria-vivax-vivaxin-teste-humanos-janeiro-2027.html', 'images/brasil-mundo-pesquisadora-laboratorio-vacina-frasco-20261220-2035.webp', 'audios/vacina-brasileira-malaria-vivax-vivaxin-teste-humanos-janeiro-2027.mp3', 'brasil-e-mundo/unicamp-cria-candidata-vacina-dengue-fusao-bacteria-virus-tetravalente.html', 'images/brasil-mundo-mosquito-aedes-aegypti-macro-entardecer-20261220-2035.webp', 'audios/unicamp-cria-candidata-vacina-dengue-fusao-bacteria-virus-tetravalente.mp3', 'brasil-e-mundo/el-nino-equador-75-mortos-306-mil-afetados-chuvas-balanco-oficial.html', 'images/brasil-mundo-rua-alagada-barco-resgate-equador-20261220-2035.webp', 'audios/el-nino-equador-75-mortos-306-mil-afetados-chuvas-balanco-oficial.mp3', 'brasil-e-mundo/eurostar-alerta-passageiros-vazamento-dados-aplicativo-fornecedor.html', 'images/brasil-mundo-trem-alta-velocidade-estacao-europeia-noite-20261220-2035.webp', 'audios/eurostar-alerta-passageiros-vazamento-dados-aplicativo-fornecedor.mp3', 'brasil-e-mundo/pernod-ricard-india-protocola-ipo-confidencial-ate-us-1-bilhao.html', 'images/brasil-mundo-destilaria-garrafas-esteira-producao-20261220-2035.webp', 'audios/pernod-ricard-india-protocola-ipo-confidencial-ate-us-1-bilhao.mp3', 'brasil-e-mundo/federacao-indiana-deve-us-5-61-milhoes-amistosos-brasil-uruguai-panama.html', 'images/brasil-mundo-estadio-futebol-india-azul-amarelo-noite-20261220-2035.webp', 'audios/federacao-indiana-deve-us-5-61-milhoes-amistosos-brasil-uruguai-panama.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-2035-20261220/base-sha.txt").read_text().strip()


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
