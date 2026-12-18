#!/usr/bin/env python3
"""Publica Brasil e Mundo 16:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 16:35 18/12: 7 matérias novas (Faleiro, Gripen, conta de luz, sanções Irã, Gaza, Zelensky, E15)"
ARQUIVOS = ["brasil-mundo.json", "brasil-e-mundo.html", "sitemap.xml", "LOG-MESTRE-PORTAL.md",
            "artigos-1635-20261218.py", "artigos-1635-20261218-dados.py", "push-brasil-e-mundo-1635-20261218.py"]
ARQUIVOS += ["brasil-e-mundo/lula-escolhe-audo-faleiro-chanceler-quarto-mandato-fontes.html", "images/brasil-mundo-diplomata-palacio-itamaraty-brasilia-20261218-1635.webp", "audios/lula-escolhe-audo-faleiro-chanceler-quarto-mandato-fontes.mp3"]
ARQUIVOS += ["brasil-e-mundo/brasil-compra-mais-16-cacas-gripen-122-bilhoes-fab-52.html", "images/brasil-mundo-caca-gripen-fab-pista-entardecer-20261218-1635.webp", "audios/brasil-compra-mais-16-cacas-gripen-122-bilhoes-fab-52.mp3"]
ARQUIVOS += ["brasil-e-mundo/conta-de-luz-sobe-93-por-cento-2026-acima-inflacao-aneel.html", "images/brasil-mundo-familia-conta-de-luz-mesa-cozinha-noite-20261218-1635.webp", "audios/conta-de-luz-sobe-93-por-cento-2026-acima-inflacao-aneel.mp3"]
ARQUIVOS += ["brasil-e-mundo/eua-novas-sancoes-ira-comercio-petroleo-petroquimicos.html", "images/brasil-mundo-petroleiro-estreito-ormuz-entardecer-20261218-1635.webp", "audios/eua-novas-sancoes-ira-comercio-petroleo-petroquimicos.mp3"]
ARQUIVOS += ["brasil-e-mundo/ajuda-humanitaria-gaza-restricoes-persistem-novo-governo-israel.html", "images/brasil-mundo-caminhoes-ajuda-humanitaria-gaza-tendas-20261218-1635.webp", "audios/ajuda-humanitaria-gaza-restricoes-persistem-novo-governo-israel.mp3"]
ARQUIVOS += ["brasil-e-mundo/zelensky-diz-que-seguira-pedindo-apoio-eua-defesa-ucrania.html", "images/brasil-mundo-presidente-ucraniano-coletiva-kiev-bandeira-20261218-1635.webp", "audios/zelensky-diz-que-seguira-pedindo-apoio-eua-defesa-ucrania.mp3"]
ARQUIVOS += ["brasil-e-mundo/senado-eua-aprova-gasolina-e15-etanol-ano-todo-lei-agricola.html", "images/brasil-mundo-posto-combustivel-eua-milharal-entardecer-20261218-1635.webp", "audios/senado-eua-aprova-gasolina-e15-etanol-ano-todo-lei-agricola.mp3"]
BASE_SHA = Path("/tmp/portal-main-1635.txt").read_text().strip()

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
