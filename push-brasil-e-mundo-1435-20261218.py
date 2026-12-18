#!/usr/bin/env python3
"""Publica Brasil e Mundo 14:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 14:35 18/12: 7 matérias novas (catadores, Rota 2 de Julho, petroleiros, Gaza, Tesouro, Michigan, Erika Hilton)"
ARQUIVOS = ["brasil-mundo.json", "brasil-e-mundo.html", "sitemap.xml", "LOG-MESTRE-PORTAL.md",
            "artigos-1435-20261218.py", "artigos-1435-20261218-dados.py", "push-brasil-e-mundo-1435-20261218.py"]
ARQUIVOS += ["brasil-e-mundo/lula-sanciona-lei-beneficios-fiscais-catadores-anuncia-274-milhoes.html", "images/brasil-mundo-cooperativa-catadores-triagem-reciclaveis-20261218-1435.webp", "audios/lula-sanciona-lei-beneficios-fiscais-catadores-anuncia-274-milhoes.mp3"]
ARQUIVOS += ["brasil-e-mundo/fundo-btg-vence-leilao-rota-2-de-julho-bahia-desconto-1945-pedagio.html", "images/brasil-mundo-rodovia-bahia-portico-pedagio-eletronico-entardecer-20261218-1435.webp", "audios/fundo-btg-vence-leilao-rota-2-de-julho-bahia-desconto-1945-pedagio.mp3"]
ARQUIVOS += ["brasil-e-mundo/ira-ataca-oito-petroleiros-um-dia-petroleo-sobe-4-por-cento-brent-8966.html", "images/brasil-mundo-petroleiro-golfo-persico-entardecer-fumaca-20261218-1435.webp", "audios/ira-ataca-oito-petroleiros-um-dia-petroleo-sobe-4-por-cento-brent-8966.mp3"]
ARQUIVOS += ["brasil-e-mundo/bebe-33-dias-morre-frio-gaza-terceira-crianca-inverno.html", "images/brasil-mundo-acampamento-tendas-chuva-inverno-lama-20261218-1435.webp", "audios/bebe-33-dias-morre-frio-gaza-terceira-crianca-inverno.mp3"]
ARQUIVOS += ["brasil-e-mundo/tesouro-apresenta-plano-financiamento-divida-2027-coletiva-hoje.html", "images/brasil-mundo-ministerio-fazenda-brasilia-esplanada-entardecer-20261218-1435.webp", "audios/tesouro-apresenta-plano-financiamento-divida-2027-coletiva-hoje.mp3"]
ARQUIVOS += ["brasil-e-mundo/confianca-consumidor-eua-sobe-564-dezembro-maior-nivel-10-meses.html", "images/brasil-mundo-consumidores-compras-loja-dezembro-sacolas-20261218-1435.webp", "audios/confianca-consumidor-eua-sobe-564-dezembro-maior-nivel-10-meses.mp3"]
ARQUIVOS += ["brasil-e-mundo/erika-hilton-mantem-plano-disputar-prefeitura-sp-2028-decisao-pt.html", "images/brasil-mundo-cerimonia-diplomacao-sao-paulo-palco-bandeiras-20261218-1435.webp", "audios/erika-hilton-mantem-plano-disputar-prefeitura-sp-2028-decisao-pt.mp3"]
BASE_SHA = Path("/tmp/portal-main-1435.txt").read_text().strip()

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
