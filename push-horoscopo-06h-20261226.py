#!/usr/bin/env python3
"""Publica horóscopo 26/12 + Log da edição 06h 26/12/2026 (base 0d8d48ae3e3e)."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Horóscopo 26/12 virado (Madame Astra) + áudios/vídeos de 27/12 e Log Mestre da edição 06h 26/12/2026'
ARQUIVOS = ['LOG-MESTRE-PORTAL.md', 'horoscopo.html', 'horoscopo.json', 'horoscopo-amanha.json', 'horoscopo-audio.json', 'horoscopo-06h-20261226.py', 'push-horoscopo-06h-20261226.py', 'audios/horoscopo/2026-12-27/aries.mp3', 'videos/horoscopo-status/2026-12-27/aries-p1.mp4', 'videos/horoscopo-status/2026-12-27/aries-p2.mp4', 'videos/horoscopo-status/2026-12-27/aries-p3.mp4', 'audios/horoscopo/2026-12-27/touro.mp3', 'videos/horoscopo-status/2026-12-27/touro-p1.mp4', 'videos/horoscopo-status/2026-12-27/touro-p2.mp4', 'videos/horoscopo-status/2026-12-27/touro-p3.mp4', 'audios/horoscopo/2026-12-27/gemeos.mp3', 'videos/horoscopo-status/2026-12-27/gemeos-p1.mp4', 'videos/horoscopo-status/2026-12-27/gemeos-p2.mp4', 'videos/horoscopo-status/2026-12-27/gemeos-p3.mp4', 'audios/horoscopo/2026-12-27/cancer.mp3', 'videos/horoscopo-status/2026-12-27/cancer-p1.mp4', 'videos/horoscopo-status/2026-12-27/cancer-p2.mp4', 'videos/horoscopo-status/2026-12-27/cancer-p3.mp4', 'audios/horoscopo/2026-12-27/leao.mp3', 'videos/horoscopo-status/2026-12-27/leao-p1.mp4', 'videos/horoscopo-status/2026-12-27/leao-p2.mp4', 'videos/horoscopo-status/2026-12-27/leao-p3.mp4', 'audios/horoscopo/2026-12-27/virgem.mp3', 'videos/horoscopo-status/2026-12-27/virgem-p1.mp4', 'videos/horoscopo-status/2026-12-27/virgem-p2.mp4', 'videos/horoscopo-status/2026-12-27/virgem-p3.mp4', 'audios/horoscopo/2026-12-27/libra.mp3', 'videos/horoscopo-status/2026-12-27/libra-p1.mp4', 'videos/horoscopo-status/2026-12-27/libra-p2.mp4', 'videos/horoscopo-status/2026-12-27/libra-p3.mp4', 'audios/horoscopo/2026-12-27/escorpiao.mp3', 'videos/horoscopo-status/2026-12-27/escorpiao-p1.mp4', 'videos/horoscopo-status/2026-12-27/escorpiao-p2.mp4', 'videos/horoscopo-status/2026-12-27/escorpiao-p3.mp4', 'audios/horoscopo/2026-12-27/sagitario.mp3', 'videos/horoscopo-status/2026-12-27/sagitario-p1.mp4', 'videos/horoscopo-status/2026-12-27/sagitario-p2.mp4', 'videos/horoscopo-status/2026-12-27/sagitario-p3.mp4', 'audios/horoscopo/2026-12-27/capricornio.mp3', 'videos/horoscopo-status/2026-12-27/capricornio-p1.mp4', 'videos/horoscopo-status/2026-12-27/capricornio-p2.mp4', 'videos/horoscopo-status/2026-12-27/capricornio-p3.mp4', 'audios/horoscopo/2026-12-27/aquario.mp3', 'videos/horoscopo-status/2026-12-27/aquario-p1.mp4', 'videos/horoscopo-status/2026-12-27/aquario-p2.mp4', 'videos/horoscopo-status/2026-12-27/aquario-p3.mp4', 'audios/horoscopo/2026-12-27/peixes.mp3', 'videos/horoscopo-status/2026-12-27/peixes-p1.mp4', 'videos/horoscopo-status/2026-12-27/peixes-p2.mp4', 'videos/horoscopo-status/2026-12-27/peixes-p3.mp4']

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
print("main atual:", atual[:12]); assert atual.startswith('0d8d48ae3e3e'), 'main avancou, reconciliar: '+atual[:12]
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
