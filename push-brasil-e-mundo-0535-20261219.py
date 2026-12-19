#!/usr/bin/env python3
"""Publica Brasil e Mundo 23:35 de 18/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Brasil e Mundo 05:35 19/12: 7 matérias novas (alerta Inmet sábado, marco da IA segunda, subsídios combustíveis, recorde recuperação judicial, orçamento França, Rússia alerta França/Otan, fome no Sudão)"
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-0535-20261219.py', 'artigos-0535-20261219-dados.py', 'push-brasil-e-mundo-0535-20261219.py', 'brasil-e-mundo/inmet-alerta-laranja-tempestades-675-municipios-cinco-estados-sabado.html', 'images/brasil-mundo-ceu-tempestade-chuva-forte-cidade-sul-20261219-0535.webp', 'audios/inmet-alerta-laranja-tempestades-675-municipios-cinco-estados-sabado.mp3', 'brasil-e-mundo/marco-legal-inteligencia-artificial-votacao-segunda-feira-camara-senado.html', 'images/brasil-mundo-plenario-congresso-votacao-deputados-20261219-0535.webp', 'audios/marco-legal-inteligencia-artificial-votacao-segunda-feira-camara-senado.mp3', 'brasil-e-mundo/subsidios-combustiveis-custam-60-bilhoes-2026-contas-governo-azul.html', 'images/brasil-mundo-bomba-combustivel-caminhao-diesel-posto-20261219-0535.webp', 'audios/subsidios-combustiveis-custam-60-bilhoes-2026-contas-governo-azul.mp3', 'brasil-e-mundo/recuperacao-judicial-falencia-153-mil-empresas-250-bilhoes-dividas-2026.html', 'images/brasil-mundo-empresa-fechada-portao-rua-comercial-20261219-0535.webp', 'audios/recuperacao-judicial-falencia-153-mil-empresas-250-bilhoes-dividas-2026.mp3', 'brasil-e-mundo/franca-aprova-orcamento-2027-lecornu-escapa-censura-deficit-5-pib.html', 'images/brasil-mundo-assembleia-nacional-franca-paris-sessao-20261219-0535.webp', 'audios/franca-aprova-orcamento-2027-lecornu-escapa-censura-deficit-5-pib.mp3', 'brasil-e-mundo/russia-alerta-franca-confronto-militar-direto-otan-catastrofico.html', 'images/brasil-mundo-cacas-rafale-base-aerea-entardecer-20261219-0535.webp', 'audios/russia-alerta-franca-confronto-militar-direto-otan-catastrofico.mp3', 'brasil-e-mundo/sudao-195-milhoes-fome-aguda-onu-corta-ajuda-900-mil-pessoas.html', 'images/brasil-mundo-campo-ajuda-humanitaria-sudao-familias-20261219-0535.webp', 'audios/sudao-195-milhoes-fome-aguda-onu-corta-ajuda-900-mil-pessoas.mp3']
BASE_SHA = Path("/tmp/bm0535/main-sha.txt").read_text().strip()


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
