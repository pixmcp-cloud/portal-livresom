#!/usr/bin/env python3
"""Publica Brasil e Mundo 22:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 22:35 18/12: 7 matérias novas (emendas Lula, IBGE, GM Ceará, Mangione, Irã, Japão, França)"
ARQUIVOS = ["brasil-mundo.json", "brasil-e-mundo.html", "sitemap.xml", "LOG-MESTRE-PORTAL.md",
            "artigos-2235-20261218.py", "artigos-2235-20261218-dados.py", "push-brasil-e-mundo-2235-20261218.py"]
ARQUIVOS += ["brasil-e-mundo/lula-aumento-emendas-quase-um-assalto-primeira-briga-2027.html", "images/brasil-mundo-congresso-nacional-anoitecer-orcamento-20261218-2235.webp", "audios/lula-aumento-emendas-quase-um-assalto-primeira-briga-2027.mp3"]
ARQUIVOS += ["brasil-e-mundo/ibge-107-milhoes-brasileiras-violencia-sexual-ao-longo-da-vida.html", "images/brasil-mundo-mulher-janela-luz-suave-protecao-20261218-2235.webp", "audios/ibge-107-milhoes-brasileiras-violencia-sexual-ao-longo-da-vida.mp3"]
ARQUIVOS += ["brasil-e-mundo/gm-compra-fabrica-ceara-investe-mais-14-bilhao-eletricos.html", "images/brasil-mundo-fabrica-automotiva-carros-eletricos-linha-20261218-2235.webp", "audios/gm-compra-fabrica-ceara-investe-mais-14-bilhao-eletricos.mp3"]
ARQUIVOS += ["brasil-e-mundo/luigi-mangione-condenado-35-anos-morte-ceo-plano-saude.html", "images/brasil-mundo-tribunal-nova-york-colunas-inverno-20261218-2235.webp", "audios/luigi-mangione-condenado-35-anos-morte-ceo-plano-saude.mp3"]
ARQUIVOS += ["brasil-e-mundo/economia-ira-encolhe-108-por-cento-guerra-bloqueio-eua.html", "images/brasil-mundo-teera-mercado-rua-movimento-20261218-2235.webp", "audios/economia-ira-encolhe-108-por-cento-guerra-bloqueio-eua.mp3"]
ARQUIVOS += ["brasil-e-mundo/japao-maior-programa-expansao-militar-pos-guerra.html", "images/brasil-mundo-navio-militar-japones-mar-aberto-20261218-2235.webp", "audios/japao-maior-programa-expansao-militar-pos-guerra.mp3"]
ARQUIVOS += ["brasil-e-mundo/franca-lei-sexo-nao-e-obrigacao-no-casamento.html", "images/brasil-mundo-paris-rua-casal-aliancas-maos-20261218-2235.webp", "audios/franca-lei-sexo-nao-e-obrigacao-no-casamento.mp3"]
BASE_SHA = Path("/tmp/bm2235/main-sha.txt").read_text().strip()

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
