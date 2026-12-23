#!/usr/bin/env python3
"""Publica edicao 15h 23/12 em UM commit sobre a main conferida (base e428a22b)."""
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "23/12 15h: Torres SCFV Aldeia Nhu Pora e atualizacao Aldir Blanc Ararangua resultado final 28/12"
S1 = "torres-scfv-aldeia-nhu-pora-parque-guarita-dino-parque-ararangua"
S2 = "ararangua-aldir-blanc-resultado-preliminar-1-fase"
ARQUIVOS = ["LOG-MESTRE-PORTAL.md", "noticias.json", "feed.xml", "sitemap.xml",
 "sitemap-news.xml", "home-audio.json", "fontes-links.json",
 "edicao-15h-20261223.py", "push-edicao-15h-20261223.py"]
ARQUIVOS += [f"noticias/{S1}.html", f"images/{S1}-20261223.webp",
             f"images/{S1}-20261223-og.jpg", f"audios/{S1}.mp3",
             f"noticias/{S2}.html", f"audios/{S2}-v2.mp3"]
ARQUIVOS += [f"cidades/{c}.html" for c in
 ("ararangua","arroio-do-silva","criciuma","ermo","gaivota","jacinto-machado",
  "maracaja","meleiro","morro-grande","passo-de-torres","praia-grande",
  "santa-rosa-do-sul","sao-joao-do-sul","sombrio","timbe-do-sul","torres","turvo")]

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

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(dados) == 525 and dados[1]["slug"] == S1
status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
assert status == 200, ref
atual = ref["object"]["sha"]
print("main atual:", atual[:12])
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}")
tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}
# travas de reconciliação: base editorial não pode ter avançado sem reconciliar
base_remote = json.loads(Path("/tmp/remote-tree-15h.json").read_text())
for rel in ("noticias.json", "feed.xml", "home-audio.json", "index.html",
            "sitemap.xml", "sitemap-news.xml", "fontes-links.json"):
    assert remote.get(rel) == base_remote.get(rel), f"main avancou em {rel} — reconciliar antes"
assert gitsha((BASE / "index.html").read_bytes()) == remote.get("index.html")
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
