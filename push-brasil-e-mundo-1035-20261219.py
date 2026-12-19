#!/usr/bin/env python3
"""Publica Brasil e Mundo 10:35 de 19/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 10:35 19/12: 7 matérias novas (Copa Feminina 1 milhão de ingressos, onda de calor Bahia, Favelab Gov, Senado EUA investiga guerra Irã, Rússia acusa Ucrânia Mar Negro, China cancela Duna 3, Kmart Austrália ataque cibernético)"
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1035-20261219.py', 'artigos-1035-20261219-dados.py', 'push-brasil-e-mundo-1035-20261219.py', 'brasil-e-mundo/copa-feminina-2027-mais-1-milhao-ingressos-vendidos-terceira-fase-segunda.html', 'images/brasil-mundo-torcida-feminina-estadio-copa-20261219-1035.webp', 'audios/copa-feminina-2027-mais-1-milhao-ingressos-vendidos-terceira-fase-segunda.mp3', 'brasil-e-mundo/onda-calor-alerta-vermelho-104-municipios-bahia-sabado-verao-segunda.html', 'images/brasil-mundo-sertao-sol-escaldante-terra-rachada-20261219-1035.webp', 'audios/onda-calor-alerta-vermelho-104-municipios-bahia-sabado-verao-segunda.mp3', 'brasil-e-mundo/favelab-gov-governo-cidadania-digital-favelas-fortaleza-1-milhao.html', 'images/brasil-mundo-jovens-oficina-tecnologia-favela-20261219-1035.webp', 'audios/favelab-gov-governo-cidadania-digital-favelas-fortaleza-1-milhao.mp3', 'brasil-e-mundo/senado-eua-investigara-como-trump-levou-pais-guerra-ira-coons.html', 'images/brasil-mundo-audiencia-senado-estados-unidos-20261219-1035.webp', 'audios/senado-eua-investigara-como-trump-levou-pais-guerra-ira-coons.mp3', 'brasil-e-mundo/russia-acusa-ucrania-corredor-graos-carga-militar-mar-negro.html', 'images/brasil-mundo-navio-graneleiro-mar-negro-entardecer-20261219-1035.webp', 'audios/russia-acusa-ucrania-corredor-graos-carga-militar-mar-negro.mp3', 'brasil-e-mundo/china-cancela-estreia-duna-parte-tres-figuro-dalai-lama.html', 'images/brasil-mundo-sala-cinema-vazia-poltronas-vermelhas-20261219-1035.webp', 'audios/china-cancela-estreia-duna-parte-tres-figuro-dalai-lama.mp3', 'brasil-e-mundo/kmart-australia-ataque-cibernetico-dados-clientes-natal.html', 'images/brasil-mundo-loja-departamentos-natal-clientes-caixas-20261219-1035.webp', 'audios/kmart-australia-ataque-cibernetico-dados-clientes-natal.mp3']
BASE_SHA = Path("/tmp/bm1035/main-sha.txt").read_text().strip()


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
