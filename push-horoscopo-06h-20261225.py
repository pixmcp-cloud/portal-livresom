#!/usr/bin/env python3
"""Publica virada do horoscopo 25/12/2026 em UM commit."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = 'Horóscopo 25/12 virado (áudios e vídeos reaproveitados) + áudios e vídeos de Status de 26/12 (Madame Astra)'
ARQUIVOS = ['horoscopo.html', 'horoscopo.json', 'horoscopo-amanha.json', 'horoscopo-audio.json', 'horoscopo-06h-20261225.py', 'push-horoscopo-06h-20261225.py', 'audios/horoscopo/2026-12-26/aries.mp3', 'audios/horoscopo/2026-12-26/touro.mp3', 'audios/horoscopo/2026-12-26/gemeos.mp3', 'audios/horoscopo/2026-12-26/cancer.mp3', 'audios/horoscopo/2026-12-26/leao.mp3', 'audios/horoscopo/2026-12-26/virgem.mp3', 'audios/horoscopo/2026-12-26/libra.mp3', 'audios/horoscopo/2026-12-26/escorpiao.mp3', 'audios/horoscopo/2026-12-26/sagitario.mp3', 'audios/horoscopo/2026-12-26/capricornio.mp3', 'audios/horoscopo/2026-12-26/aquario.mp3', 'audios/horoscopo/2026-12-26/peixes.mp3', 'videos/horoscopo-status/2026-12-26/aries-p1.mp4', 'videos/horoscopo-status/2026-12-26/aries-p2.mp4', 'videos/horoscopo-status/2026-12-26/aries-p3.mp4', 'videos/horoscopo-status/2026-12-26/touro-p1.mp4', 'videos/horoscopo-status/2026-12-26/touro-p2.mp4', 'videos/horoscopo-status/2026-12-26/touro-p3.mp4', 'videos/horoscopo-status/2026-12-26/gemeos-p1.mp4', 'videos/horoscopo-status/2026-12-26/gemeos-p2.mp4', 'videos/horoscopo-status/2026-12-26/gemeos-p3.mp4', 'videos/horoscopo-status/2026-12-26/cancer-p1.mp4', 'videos/horoscopo-status/2026-12-26/cancer-p2.mp4', 'videos/horoscopo-status/2026-12-26/cancer-p3.mp4', 'videos/horoscopo-status/2026-12-26/leao-p1.mp4', 'videos/horoscopo-status/2026-12-26/leao-p2.mp4', 'videos/horoscopo-status/2026-12-26/leao-p3.mp4', 'videos/horoscopo-status/2026-12-26/virgem-p1.mp4', 'videos/horoscopo-status/2026-12-26/virgem-p2.mp4', 'videos/horoscopo-status/2026-12-26/virgem-p3.mp4', 'videos/horoscopo-status/2026-12-26/libra-p1.mp4', 'videos/horoscopo-status/2026-12-26/libra-p2.mp4', 'videos/horoscopo-status/2026-12-26/libra-p3.mp4', 'videos/horoscopo-status/2026-12-26/escorpiao-p1.mp4', 'videos/horoscopo-status/2026-12-26/escorpiao-p2.mp4', 'videos/horoscopo-status/2026-12-26/escorpiao-p3.mp4', 'videos/horoscopo-status/2026-12-26/sagitario-p1.mp4', 'videos/horoscopo-status/2026-12-26/sagitario-p2.mp4', 'videos/horoscopo-status/2026-12-26/sagitario-p3.mp4', 'videos/horoscopo-status/2026-12-26/capricornio-p1.mp4', 'videos/horoscopo-status/2026-12-26/capricornio-p2.mp4', 'videos/horoscopo-status/2026-12-26/capricornio-p3.mp4', 'videos/horoscopo-status/2026-12-26/aquario-p1.mp4', 'videos/horoscopo-status/2026-12-26/aquario-p2.mp4', 'videos/horoscopo-status/2026-12-26/aquario-p3.mp4', 'videos/horoscopo-status/2026-12-26/peixes-p1.mp4', 'videos/horoscopo-status/2026-12-26/peixes-p2.mp4', 'videos/horoscopo-status/2026-12-26/peixes-p3.mp4']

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
print("main atual:", atual[:12]); assert atual.startswith('e41b4067f7fd'), 'main avancou, reconciliar: '+atual[:12]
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
