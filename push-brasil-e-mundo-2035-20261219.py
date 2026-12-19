#!/usr/bin/env python3
"""Publica Brasil e Mundo 20:35 de 19/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 20:35 19/12: 7 matérias novas (STF condena Tagliaferro 11 anos e 4 meses, Lula escolhe Audo Faleiro pro Itamaraty, Congresso fixa 35 anos PM/bombeiros, STF audiência Vale Brumadinho, EUA ligam GRU a explosões na Sérvia, Vance vaias Phoenix, Haaland iguala Shearer)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-2035-20261219.py', 'artigos-2035-20261219-dados.py', 'push-brasil-e-mundo-2035-20261219.py', 'brasil-e-mundo/stf-condena-tagliaferro-ex-assessor-moraes-11-anos-4-meses.html', 'images/brasil-mundo-tribunal-federal-entardecer-20261219-2035.webp', 'audios/stf-condena-tagliaferro-ex-assessor-moraes-11-anos-4-meses.mp3', 'brasil-e-mundo/lula-escolhe-audo-faleiro-itamaraty-lugar-mauro-vieira.html', 'images/brasil-mundo-itamaraty-espelho-dagua-20261219-2035.webp', 'audios/lula-escolhe-audo-faleiro-itamaraty-lugar-mauro-vieira.mp3', 'brasil-e-mundo/congresso-derruba-veto-idade-35-anos-concurso-pm-bombeiros.html', 'images/brasil-mundo-fila-concurso-pm-bombeiros-20261219-2035.webp', 'audios/congresso-derruba-veto-idade-35-anos-concurso-pm-bombeiros.mp3', 'brasil-e-mundo/stf-audiencia-auxilio-vale-160-mil-atingidos-brumadinho-janeiro.html', 'images/brasil-mundo-comunidade-ribeirinha-minas-20261219-2035.webp', 'audios/stf-audiencia-auxilio-vale-160-mil-atingidos-brumadinho-janeiro.mp3', 'brasil-e-mundo/eua-ligam-inteligencia-russa-explosoes-fabrica-servia-14-mortos.html', 'images/brasil-mundo-fabrica-explosivos-servia-neve-20261219-2035.webp', 'audios/eua-ligam-inteligencia-russa-explosoes-fabrica-servia-14-mortos.mp3', 'brasil-e-mundo/vance-testa-discurso-2028-jovens-conservadores-vaias-phoenix.html', 'images/brasil-mundo-convencao-jovens-conservadores-eua-20261219-2035.webp', 'audios/vance-testa-discurso-2028-jovens-conservadores-vaias-phoenix.mp3', 'brasil-e-mundo/haaland-iguala-recorde-shearer-150-participacoes-gol-premier-league.html', 'images/brasil-mundo-atacante-cabeceio-estadio-ingles-20261219-2035.webp', 'audios/haaland-iguala-recorde-shearer-150-participacoes-gol-premier-league.mp3']
BASE_SHA = Path("/tmp/bm2035-sha.txt").read_text().strip()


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
