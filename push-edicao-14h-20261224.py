#!/usr/bin/env python3
"""Publica edição 11h 24/12/2026 em UM commit (base 1f11b451)."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Edição 14h 24/12/2026: Carreta da Alegria fora do verão de Torres e roteiros dos passeios (761) + saída temporária de Natal Araranguá 13/Criciúma 1'
ARQUIVOS = ['noticias.json', 'feed.xml', 'home-audio.json', 'sitemap.xml', 'sitemap-news.xml', 'fontes-links.json', 'LOG-MESTRE-PORTAL.md', 'brasil-e-mundo.html', 'cidades/ararangua.html', 'cidades/arroio-do-silva.html', 'cidades/criciuma.html', 'cidades/ermo.html', 'cidades/gaivota.html', 'cidades/jacinto-machado.html', 'cidades/maracaja.html', 'cidades/meleiro.html', 'cidades/morro-grande.html', 'cidades/passo-de-torres.html', 'cidades/praia-grande.html', 'cidades/santa-rosa-do-sul.html', 'cidades/sao-joao-do-sul.html', 'cidades/sombrio.html', 'cidades/timbe-do-sul.html', 'cidades/torres.html', 'cidades/turvo.html', 'noticias/torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios.html', 'images/torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios-20261224.webp', 'images/torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios-20261224-og.jpg', 'audios/torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios.mp3', 'noticias/saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos.html', 'images/saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos-20261224.webp', 'images/saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos-20261224-og.jpg', 'audios/saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos.mp3', 'edicao-14h-20261224.py', 'push-edicao-14h-20261224.py']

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
print("main atual:", atual[:12]); assert atual.startswith('9e4c23df2c3d'), 'main avancou, reconciliar: '+atual[:12]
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
