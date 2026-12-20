#!/usr/bin/env python3
"""Publica Brasil e Mundo 12:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 12:35 20/12: 7 matérias novas (Lula confirma Faleiro no Itamaraty e mantém Marinho, Esther e Margareth, tiroteio após ato do Hezbollah em Beirute deixa um morto, drone atinge dois petroleiros em Basra, drone mata 13 em campo de futebol de acampamento no Sudão, China compra 75,6% mais cobre da Rússia, Trump diz que relatório sobre fraude eleitoral foi entregue, Tarcísio diz não saber como resolver enchentes do Alto Tietê)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1235-20261220.py', 'artigos-1235-20261220-dados.py', 'push-brasil-e-mundo-1235-20261220.py', 'brasil-e-mundo/lula-confirma-faleiro-itamaraty-mantem-marinho-esther-margareth-live-janones.html', 'images/brasil-mundo-palacio-brasilia-espelho-dagua-entardecer-20261220-1235.webp', 'audios/lula-confirma-faleiro-itamaraty-mantem-marinho-esther-margareth-live-janones.mp3', 'brasil-e-mundo/tiroteio-apos-ato-hezbollah-beirute-um-morto-tres-feridos.html', 'images/brasil-mundo-rua-beirute-multidao-entardecer-20261220-1235.webp', 'audios/tiroteio-apos-ato-hezbollah-beirute-um-morto-tres-feridos.mp3', 'brasil-e-mundo/drone-atinge-dois-petroleiros-area-carregamento-portos-basra-iraque.html', 'images/brasil-mundo-petroleiros-ancorados-amanhecer-20261220-1235.webp', 'audios/drone-atinge-dois-petroleiros-area-carregamento-portos-basra-iraque.mp3', 'brasil-e-mundo/drone-exercito-sudao-atinge-campo-futebol-acampamento-nyala-13-mortos.html', 'images/brasil-mundo-campo-terra-acampamento-tendas-entardecer-20261220-1235.webp', 'audios/drone-exercito-sudao-atinge-campo-futebol-acampamento-nyala-13-mortos.mp3', 'brasil-e-mundo/china-importa-mais-cobre-russia-alta-756-importacoes-totais-caem.html', 'images/brasil-mundo-porto-pilhas-cobre-navio-cargueiro-20261220-1235.webp', 'audios/china-importa-mais-cobre-russia-alta-756-importacoes-totais-caem.mp3', 'brasil-e-mundo/trump-diz-relatorio-fraude-eleitoral-interferencia-estrangeira-entregue-prazo.html', 'images/brasil-mundo-casa-branca-amanhecer-bandeira-20261220-1235.webp', 'audios/trump-diz-relatorio-fraude-eleitoral-interferencia-estrangeira-entregue-prazo.mp3', 'brasil-e-mundo/tarcisio-visita-cidades-alagadas-alto-tiete-diz-nao-saber-como-resolver-enchentes.html', 'images/brasil-mundo-bairro-alagado-grande-sao-paulo-20261220-1235.webp', 'audios/tarcisio-visita-cidades-alagadas-alto-tiete-diz-nao-saber-como-resolver-enchentes.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-1235-20261220/base-sha.txt").read_text().strip()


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
