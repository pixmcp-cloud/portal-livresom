#!/usr/bin/env python3
"""Publica atualização Crocheteiras 23/12 em UM commit sobre a main conferida."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "Cultura Gaivota 23/12: guirlandas de crochê Artes das Linhas nas portas da Prefeitura (Pimentel), atualização na mesma URL"
SLUG = "crocheteiras-balneario-gaivota-guirlandas-decoracao-prefeitura-natal"
ARQUIVOS = ["LOG-MESTRE-PORTAL.md", "noticias.json", "feed.xml", "sitemap.xml",
 "sitemap-news.xml", "home-audio.json", "cidades/gaivota.html",
 f"noticias/{SLUG}.html", f"images/{SLUG}-20261223.webp", f"images/{SLUG}-20261223-og.jpg",
 f"images/{SLUG}-20261223-2.webp", f"images/{SLUG}-20261223-3.webp",
 f"images/{SLUG}-20261223-4.webp", f"images/{SLUG}-20261223-poster.jpg",
 f"audios/{SLUG}-v3.mp3", f"videos/campo/crocheteiras-20261223/{SLUG}-20261223.mp4",
 "publicar-crocheteiras-20261223.py", "push-crocheteiras-20261223.py"]

def api(method, path, body=None):
    r = urllib.request.Request("https://api.github.com" + path, method=method)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(body).encode() if body is not None else None
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, data=data, timeout=180) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}

def gitsha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

# trava: catálogo local precisa ter a matéria em 2º (após Alpha)
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[1]["slug"] == SLUG, "catálogo local sem a matéria — reaplicar antes do push"
status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
assert status == 200, ref
atual = ref["object"]["sha"]
print("main atual:", atual[:12])
# reconciliação: se a main avançou só em Log/TV, adotar o Log remoto e anexar nossa entrada
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}
for rel in ("noticias.json", "feed.xml", "home-audio.json", "index.html"):
    g = gitsha((BASE / rel).read_bytes())
    if rel == "index.html":
        assert g == remote.get(rel), "index.html divergiu da main — reconciliar"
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
