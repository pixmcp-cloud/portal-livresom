#!/usr/bin/env python3
"""Publica Brasil e Mundo 19:35 de 19/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 19:35 19/12: 7 matérias novas (BC corta PIB 2027 a 0,7% e inflação 6,05%, Netanyahu pede derrubar Eisenkot, MPF x redes por Ana Elisa, Receita R$ 30 bi Americanas/Raízen, Taiwan lista negra chips, Jordânia execuções, Nasa fótons) + atualização reforma tributária adiada 60 dias'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1935-20261219.py', 'artigos-1935-20261219-dados.py', 'push-brasil-e-mundo-1935-20261219.py', 'brasil-e-mundo/stf-mantem-reforma-tributaria-1-janeiro-2027-cbs-ibs.html', 'audios/stf-mantem-reforma-tributaria-1-janeiro-2027-cbs-ibs-atualizado-1935.mp3', 'brasil-e-mundo/banco-central-corta-pib-2027-0-7-inflacao-6-05-fevereiro.html', 'images/brasil-mundo-banco-central-sacolas-mercado-20261219-1935.webp', 'audios/banco-central-corta-pib-2027-0-7-inflacao-6-05-fevereiro.mp3', 'brasil-e-mundo/netanyahu-pede-derrubar-governo-eisenkot-protestos-tel-aviv.html', 'images/brasil-mundo-protesto-tel-aviv-noite-20261219-1935.webp', 'audios/netanyahu-pede-derrubar-governo-eisenkot-protestos-tel-aviv.mp3', 'brasil-e-mundo/mpf-processa-influenciador-redes-sociais-ataques-ana-elisa-6-5-milhoes.html', 'images/brasil-mundo-tribunal-federal-escadaria-20261219-1935.webp', 'audios/mpf-processa-influenciador-redes-sociais-ataques-ana-elisa-6-5-milhoes.mp3', 'brasil-e-mundo/receita-fecha-acordos-30-bilhoes-americanas-raizen.html', 'images/brasil-mundo-documentos-fiscais-acordo-20261219-1935.webp', 'audios/receita-fecha-acordos-30-bilhoes-americanas-raizen.mp3', 'brasil-e-mundo/taiwan-investiga-empresas-lista-negra-eua-chips-nvidia.html', 'images/brasil-mundo-fabrica-chips-wafer-20261219-1935.webp', 'audios/taiwan-investiga-empresas-lista-negra-eua-chips-nvidia.mp3', 'brasil-e-mundo/jordania-executara-tres-condenados-ataque-igreja-nove-mortos.html', 'images/brasil-mundo-igreja-pedra-jordania-velas-20261219-1935.webp', 'audios/jordania-executara-tres-condenados-ataque-igreja-nove-mortos.mp3', 'brasil-e-mundo/nasa-envia-fotons-aviao-terra-comunicacao-quantica.html', 'images/brasil-mundo-aviao-feixe-luz-telescopio-20261219-1935.webp', 'audios/nasa-envia-fotons-aviao-terra-comunicacao-quantica.mp3']
BASE_SHA = Path("/tmp/bm1935-sha.txt").read_text().strip()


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
