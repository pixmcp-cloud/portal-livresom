#!/usr/bin/env python3
"""Publica URGENTE alerta laranja 23/12/2026 em UM commit (base b1dee209)."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Edição 06h 24/12/2026: Bom Dia AMESC véspera de Natal (calor pode passar de 40°C), telemedicina Araranguá (item 734) e tempo atualizado boletim 358/2026 (item 735)'
ARQUIVOS = ['noticias.json', 'feed.xml', 'sitemap.xml', 'sitemap-news.xml', 'home-audio.json', 'index.html', 'fontes-links.json', 'cidades/sombrio.html', 'cidades/gaivota.html', 'cidades/ararangua.html', 'noticias/bom-dia-amesc-2026-12-24.html', 'audios/bom-dia-amesc-2026-12-24.mp3', 'noticias/ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro.html', 'audios/ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro.mp3', 'noticias/defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus.html', 'audios/defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus-v21.mp3', 'images/bom-dia-amesc-2026-12-24.webp', 'images/bom-dia-amesc-2026-12-24-og.jpg', 'images/ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro-20261224.webp', 'images/ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro-20261224-og.jpg', 'edicao-06h-20261224.py', 'push-edicao-06h-20261224.py']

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
print("main atual:", atual[:12]); assert atual.startswith('14f6aa58fab1'), 'main avancou, reconciliar: '+atual[:12]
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
