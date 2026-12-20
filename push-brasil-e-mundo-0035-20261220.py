#!/usr/bin/env python3
"""Publica Brasil e Mundo 00:35 de 20/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 00:35 20/12: 7 matérias novas (terremoto 5,8 em Van na Turquia sem mortes, avião de propaganda cai em Copacabana e piloto sai nadando, Sleeping Giants aciona Senacon contra anúncios do ChatGPT, protesto em Buenos Aires pede greve geral contra Milei, China confirma primeiros casos de MERS desde 2015, Raphinha faz dois em cinco minutos e Barça dispara na liderança, chefe de segurança do DeepMind pede demissão e alerta para Chernobyl da IA)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-0035-20261220.py', 'artigos-0035-20261220-dados.py', 'push-brasil-e-mundo-0035-20261220.py', 'brasil-e-mundo/terremoto-magnitude-58-van-turquia-sem-mortos-replicas.html', 'images/brasil-mundo-terremoto-turquia-van-noite-20261220-0035.webp', 'audios/terremoto-magnitude-58-van-turquia-sem-mortos-replicas.mp3', 'brasil-e-mundo/aviao-propaganda-cai-mar-copacabana-piloto-28-anos-nada-ate-areia.html', 'images/brasil-mundo-aviao-propaganda-copacabana-mar-20261220-0035.webp', 'audios/aviao-propaganda-cai-mar-copacabana-piloto-28-anos-nada-ate-areia.mp3', 'brasil-e-mundo/sleeping-giants-aciona-senacon-anuncios-chatgpt-openai.html', 'images/brasil-mundo-celular-anuncios-assistente-20261220-0035.webp', 'audios/sleeping-giants-aciona-senacon-anuncios-chatgpt-openai.mp3', 'brasil-e-mundo/protesto-buenos-aires-greve-geral-milei-25-anos-argentinazo.html', 'images/brasil-mundo-protesto-buenos-aires-avenida-20261220-0035.webp', 'audios/protesto-buenos-aires-greve-geral-milei-25-anos-argentinazo.mp3', 'brasil-e-mundo/china-primeiros-casos-mers-desde-2015-morte-xinjiang.html', 'images/brasil-mundo-hospital-china-protecao-20261220-0035.webp', 'audios/china-primeiros-casos-mers-desde-2015-morte-xinjiang.mp3', 'brasil-e-mundo/raphinha-dois-gols-5-minutos-barcelona-real-sociedad-3-a-0-lideranca.html', 'images/brasil-mundo-atacante-azul-grena-estadio-20261220-0035.webp', 'audios/raphinha-dois-gols-5-minutos-barcelona-real-sociedad-3-a-0-lideranca.mp3', 'brasil-e-mundo/chefe-seguranca-deepmind-pede-demissao-alerta-chernobyl-ia.html', 'images/brasil-mundo-pesquisador-telas-redes-neurais-20261220-0035.webp', 'audios/chefe-seguranca-deepmind-pede-demissao-alerta-chernobyl-ia.mp3']
BASE_SHA = Path("/home/hatch/workspace/portal-livresom/.tmp-bm-0035-20261220/base-sha.txt").read_text().strip()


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
