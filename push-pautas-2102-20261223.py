#!/usr/bin/env python3
import base64, hashlib, json, sys, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
from pathlib import Path
OWNER, REPO, BRANCH = "pixmcp-cloud", "portal-livresom", "main"
BASE = Path(__file__).resolve().parent
MSG = "23/12: Sao Joao reconhece crise da bananicultura por 180 dias; Santa Rosa contrata ampliacao do Cafe Colonial por R$ 266 mil"
S1 = "sao-joao-do-sul-decreto-reconhece-crise-bananicultura-180-dias-sem-suspender-dividas"
S2 = "santa-rosa-do-sul-contrato-ampliacao-cafe-colonial-parque-eventos-266-mil"
ARQUIVOS = ["LOG-MESTRE-PORTAL.md", "noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml",
 "home-audio.json", "fontes-links.json",
 "publicar-pautas-2102-20261223.py", "push-pautas-2102-20261223.py",
 "cidades/sao-joao-do-sul.html", "cidades/santa-rosa-do-sul.html",
 f"noticias/{S1}.html", f"images/{S1}-20261223.webp", f"images/{S1}-20261223-og.jpg", f"audios/{S1}.mp3",
 f"noticias/{S2}.html", f"images/{S2}-20261223.webp", f"images/{S2}-20261223-og.jpg", f"audios/{S2}.mp3"]
def api(method, path, body=None):
    r = urllib.request.Request("https://api.github.com" + path, method=method)
    r.add_header("Accept", "application/vnd.github+json"); r.add_header("X-GitHub-Api-Version", "2022-11-28")
    data = json.dumps(body).encode() if body is not None else None
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, data=data, timeout=300) as resp: return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
def gitsha(d): return hashlib.sha1(b"blob " + str(len(d)).encode() + b"\0" + d).hexdigest()
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(dados) == 545 and dados[1]["slug"] == S1 and dados[2]["slug"] == S2
status, ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}"); assert status == 200
atual = ref["object"]["sha"]; print("main atual:", atual[:12])
status, commit = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{atual}"); tree_atual = commit["tree"]["sha"]
status, tree = api("GET", f"/repos/{OWNER}/{REPO}/git/trees/{tree_atual}?recursive=1")
remote = {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}
assert gitsha((BASE / "index.html").read_bytes()) == remote.get("index.html"), "index divergiu — main avancou, reconciliar"
# catálogo remoto precisa ser o anterior (543, conferido ao vivo) ou já o nosso
anterior = Path("/tmp/live-noticias.json").read_bytes()
assert remote.get("noticias.json") in (gitsha(anterior), gitsha((BASE / "noticias.json").read_bytes())), \
    "main avancou com outra edicao — reconciliar antes"
print("catalogo remoto confere com o anterior ao vivo (543) ou ja e o nosso")
# reconciliar Log: adotar remoto e anexar nossa entrada se faltar
status, conteudo = api("GET", f"/repos/{OWNER}/{REPO}/contents/LOG-MESTRE-PORTAL.md?ref=main")
log_remoto = base64.b64decode(conteudo["content"]).decode("utf-8")
log_local = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
if "Pautas documentais do Maikon por e-mail: São João do Sul bananicultura" not in log_remoto:
    entrada = log_local[log_local.index("\n## 2026-12-23 21:05"):]
    (BASE / "LOG-MESTRE-PORTAL.md").write_text(log_remoto.rstrip() + "\n" + entrada, encoding="utf-8")
    print("log reconciliado sobre remoto")
entries = []
for rel in ARQUIVOS:
    p = BASE / rel; assert p.exists(), f"faltando {rel}"
    data = p.read_bytes()
    if gitsha(data) == remote.get(rel): print("sem mudança:", rel); continue
    status, blob = api("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                       {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert status == 201, (rel, status, blob)
    entries.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob ok:", rel, len(data))
assert entries
status, nova = api("POST", f"/repos/{OWNER}/{REPO}/git/trees", {"base_tree": tree_atual, "tree": entries})
assert status == 201, nova
status, novo = api("POST", f"/repos/{OWNER}/{REPO}/git/commits",
                   {"message": MSG, "tree": nova["sha"], "parents": [atual]})
assert status == 201, novo
status, _ = api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}", {"sha": novo["sha"]})
assert status == 200, status
print("main atualizada para", novo["sha"])
