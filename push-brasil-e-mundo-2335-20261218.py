#!/usr/bin/env python3
"""Publica Brasil e Mundo 23:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 23:35 18/12: 7 matérias novas (Sisu 2027, ONU Líbano, Trump Cuba, bancada cristã, BYD, Pix 2027, Alemanha AfD)"
ARQUIVOS = ["brasil-mundo.json", "brasil-e-mundo.html", "sitemap.xml", "LOG-MESTRE-PORTAL.md",
            "artigos-2335-20261218.py", "artigos-2335-20261218-dados.py", "push-brasil-e-mundo-2335-20261218.py"]
ARQUIVOS += ["brasil-e-mundo/sisu-2027-inscricoes-19-a-23-janeiro-notas-enem-2024-2025-2026.html", "images/brasil-mundo-estudantes-campus-universidade-publica-20261218-2335.webp", "audios/sisu-2027-inscricoes-19-a-23-janeiro-notas-enem-2024-2025-2026.mp3"]
ARQUIVOS += ["brasil-e-mundo/onu-aprova-retirada-gradual-forca-de-paz-libano-7500-integrantes.html", "images/brasil-mundo-capacetes-azuis-onu-patrulha-libano-20261218-2335.webp", "audios/onu-aprova-retirada-gradual-forca-de-paz-libano-7500-integrantes.mp3"]
ARQUIVOS += ["brasil-e-mundo/trump-algo-dramatico-positivo-cuba-menos-dois-anos.html", "images/brasil-mundo-trump-jornalistas-microfones-cuba-20261218-2335.webp", "audios/trump-algo-dramatico-positivo-cuba-menos-dois-anos.mp3"]
ARQUIVOS += ["brasil-e-mundo/camara-cria-bancada-crista-voz-voto-colegio-lideres.html", "images/brasil-mundo-plenario-congresso-deputados-sessao-20261218-2335.webp", "audios/camara-cria-bancada-crista-voz-voto-colegio-lideres.mp3"]
ARQUIVOS += ["brasil-e-mundo/byd-400-mil-carros-vendidos-brasil-fabrica-camacari-10-mil-empregos.html", "images/brasil-mundo-patio-fabrica-carros-eletricos-novos-20261218-2335.webp", "audios/byd-400-mil-carros-vendidos-brasil-fabrica-camacari-10-mil-empregos.mp3"]
ARQUIVOS += ["brasil-e-mundo/pix-mudancas-2027-boleto-qr-code-credito-conta-salario.html", "images/brasil-mundo-pagamento-celular-qr-code-comercio-20261218-2335.webp", "audios/pix-mudancas-2027-boleto-qr-code-credito-conta-salario.mp3"]
ARQUIVOS += ["brasil-e-mundo/alemanha-estados-aprovam-estudo-proibicao-afd-lidera-pesquisas.html", "images/brasil-mundo-manifestantes-berlim-bandeiras-alemanha-20261218-2335.webp", "audios/alemanha-estados-aprovam-estudo-proibicao-afd-lidera-pesquisas.mp3"]
BASE_SHA = Path("/tmp/bm2335/main-sha.txt").read_text().strip()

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
