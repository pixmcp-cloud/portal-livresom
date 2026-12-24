#!/usr/bin/env python3
"""Publica edição 11h 24/12/2026 em UM commit (base 1f11b451)."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Capas reais 24/12/2026: 12 capas ilustrativas de hoje trocadas por foto real oficial/licenciada com crédito (ordem do Maikon)'
ARQUIVOS = ['noticias/torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios.html', 'images/torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios-20261224-real-v2.webp', 'images/torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios-20261224-real-v2-og.jpg', 'noticias/saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos.html', 'images/saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos-20261224-real-v2.webp', 'images/saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos-20261224-real-v2-og.jpg', 'noticias/balneario-arroio-silva-loteamento-morro-conventos-zona-nobre-praia-meta-deferido.html', 'images/balneario-arroio-silva-loteamento-morro-conventos-zona-nobre-praia-meta-deferido-20261224-real-v2.webp', 'images/balneario-arroio-silva-loteamento-morro-conventos-zona-nobre-praia-meta-deferido-20261224-real-v2-og.jpg', 'noticias/santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas.html', 'images/santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas-20261224-real-v2.webp', 'images/santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas-20261224-real-v2-og.jpg', 'noticias/ceia-natal-sombrio-gaivota-anvisa-nao-lavar-peru-sobra-duas-horas.html', 'images/ceia-natal-sombrio-gaivota-anvisa-nao-lavar-peru-sobra-duas-horas-20261224-real-v2.webp', 'images/ceia-natal-sombrio-gaivota-anvisa-nao-lavar-peru-sobra-duas-horas-20261224-real-v2-og.jpg', 'noticias/pedagio-br-101-sul-sc-fila-cancela-abre-sem-cobranca-procon.html', 'images/pedagio-br-101-sul-sc-fila-cancela-abre-sem-cobranca-procon-20261224-real-v2.webp', 'images/pedagio-br-101-sul-sc-fila-cancela-abre-sem-cobranca-procon-20261224-real-v2-og.jpg', 'noticias/fogos-estampido-proibidos-sombrio-gaivota-sc-natal-reveillon-lei-19764.html', 'images/fogos-estampido-proibidos-sombrio-gaivota-sc-natal-reveillon-lei-19764-20261224-real-v2.webp', 'images/fogos-estampido-proibidos-sombrio-gaivota-sc-natal-reveillon-lei-19764-20261224-real-v2-og.jpg', 'noticias/meleiro-apae-servicos-mantidos-2027-aditivo.html', 'images/meleiro-apae-servicos-mantidos-2027-aditivo-20261224-real-v2.webp', 'images/meleiro-apae-servicos-mantidos-2027-aditivo-20261224-real-v2-og.jpg', 'noticias/ermo-lei-637-cisamrec-saude-digital-telemedicina.html', 'images/ermo-lei-637-cisamrec-saude-digital-telemedicina-20261224-real-v2.webp', 'images/ermo-lei-637-cisamrec-saude-digital-telemedicina-20261224-real-v2-og.jpg', 'noticias/sombrio-cinema-programacao-25-30-dezembro-vingadores-duna-angry-birds.html', 'images/sombrio-cinema-programacao-25-30-dezembro-vingadores-duna-angry-birds-20261224-real-v2.webp', 'images/sombrio-cinema-programacao-25-30-dezembro-vingadores-duna-angry-birds-20261224-real-v2-og.jpg', 'noticias/morro-grande-concurso-decoracao-natalina-resultado-premios-3-1-mil.html', 'images/morro-grande-concurso-decoracao-natalina-resultado-premios-3-1-mil-20261224-real-v2.webp', 'images/morro-grande-concurso-decoracao-natalina-resultado-premios-3-1-mil-20261224-real-v2-og.jpg', 'noticias/ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro.html', 'images/ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro-20261224-real-v2.webp', 'images/ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro-20261224-real-v2-og.jpg', 'noticias/reveillon-ararangua-dazaranha.html', 'noticias/energia-natal-cersul-morro-grande-sabado-19-dezembro.html', 'noticias/arroio-do-silva-1-moto-verao-30-janeiro-2027-centro.html', 'noticias.json', 'feed.xml', 'LOG-MESTRE-PORTAL.md', 'capas-reais-20261224.py', 'push-capas-reais-20261224.py']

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
print("main atual:", atual[:12]); assert atual.startswith('617a77747c25'), 'main avancou, reconciliar: '+atual[:12]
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
