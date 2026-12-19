#!/usr/bin/env python3
"""Publica Brasil e Mundo 12:35 de 19/12/2026 em UM commit via Git Data API."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Brasil e Mundo 12:35 19/12: 7 matérias novas (Romênia culpa Rússia por drones em navios, houthis atingem usinas em Jazan, Síria e Nepal pedem investigação da ONU, Zaluzhnyi renuncia em Londres, Ribera segundo ouro no esqui, Finep R$ 50 mi catadores, Receita apreende mochilas falsificadas)'
ARQUIVOS = ['brasil-mundo.json', 'brasil-e-mundo.html', 'sitemap.xml', 'LOG-MESTRE-PORTAL.md', 'artigos-1235-20261219.py', 'artigos-1235-20261219-dados.py', 'push-brasil-e-mundo-1235-20261219.py', 'brasil-e-mundo/romenia-culpa-russia-drones-tres-navios-mar-negro-dan.html', 'images/brasil-mundo-navio-cargueiro-mar-negro-entardecer-20261219-1235.webp', 'audios/romenia-culpa-russia-drones-tres-navios-mar-negro-dan.mp3', 'brasil-e-mundo/houthis-dizem-atingir-tres-usinas-jazan-arabia-saudita.html', 'images/brasil-mundo-usina-energia-deserto-entardecer-20261219-1235.webp', 'audios/houthis-dizem-atingir-tres-usinas-jazan-arabia-saudita.mp3', 'brasil-e-mundo/siria-nepal-pedem-investigacao-onu-capacetes-azuis-gola.html', 'images/brasil-mundo-capacetes-azuis-posto-observacao-20261219-1235.webp', 'audios/siria-nepal-pedem-investigacao-onu-capacetes-azuis-gola.mp3', 'brasil-e-mundo/zaluzhnyi-renuncia-embaixador-ucrania-londres-popularidade.html', 'images/brasil-mundo-londres-rio-tamisa-parlamento-20261219-1235.webp', 'audios/zaluzhnyi-renuncia-embaixador-ucrania-londres-popularidade.mp3', 'brasil-e-mundo/cristian-ribera-segundo-ouro-copa-mundo-esqui-vuokatti.html', 'images/brasil-mundo-esqui-cross-country-neve-finlandia-20261219-1235.webp', 'audios/cristian-ribera-segundo-ouro-copa-mundo-esqui-vuokatti.mp3', 'brasil-e-mundo/finep-edital-50-milhoes-tecnologia-cooperativas-catadores.html', 'images/brasil-mundo-cooperativa-reciclagem-triagem-20261219-1235.webp', 'audios/finep-edital-50-milhoes-tecnologia-cooperativas-catadores.mp3', 'brasil-e-mundo/receita-apreende-63-toneladas-mochilas-falsificadas-rio.html', 'images/brasil-mundo-conteineres-porto-carga-20261219-1235.webp', 'audios/receita-apreende-63-toneladas-mochilas-falsificadas-rio.mp3']
BASE_SHA = Path("/tmp/bm1235/main-sha.txt").read_text().strip()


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
