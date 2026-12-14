#!/usr/bin/env python3
import base64, json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
slugs = ["russia-anuncia-tres-treguas-ucrania-natal-ano-novo",
 "focus-inflacao-520-2026-quarta-alta-seguida",
 "dolar-fecha-alta-577-bolsa-cai-menor-nivel-janeiro",
 "caixa-nao-vai-comprar-brb-durigan-descarta-federalizacao",
 "congresso-vota-ldo-2027-34-vetos-terca-feira",
 "petroleo-sobe-tensao-oriente-medio-ataques-ira-houthis",
 "operacao-global-desmantela-ransomware-akira-12-mil-empresas"]
imgs = ["brasil-mundo-russia-tregua-ucrania-20261214-1935.webp",
 "brasil-mundo-focus-inflacao-20261214-1935.webp",
 "brasil-mundo-dolar-bolsa-20261214-1935.webp",
 "brasil-mundo-brb-caixa-20261214-1935.webp",
 "brasil-mundo-congresso-orcamento-20261214-1935.webp",
 "brasil-mundo-petroleo-oriente-medio-20261214-1935.webp",
 "brasil-mundo-ransomware-akira-20261214-1935.webp"]
arquivos = ([f"images/{i}" for i in imgs] + [f"audios/{s}.mp3" for s in slugs] +
 [f"brasil-e-mundo/{s}.html" for s in slugs] +
 ["brasil-e-mundo.html","brasil-mundo.json","sitemap.xml","LOG-MESTRE-PORTAL.md",
  "publicar-brasil-e-mundo-19h35-2026-12-14.py","push-brasil-e-mundo-19h35-2026-12-14.py"])
def call(method, path, payload=None):
    req = urllib.request.Request(API + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if payload is not None: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github", allowed_hosts=["api.github.com"])
    with urllib.request.build_opener().open(req, timeout=180) as r:
        return read_json_response(r)
head = call("GET", "/git/ref/heads/main")["object"]["sha"]
print("main atual:", head[:12])
assert head.startswith("9a24bdb8ca5b"), f"main mudou: {head} — re-sincronizar antes de publicar"
base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
tree = []
for rel in arquivos:
    data = (BASE / rel).read_bytes()
    blob = call("POST", "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    tree.append({"path": rel, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", rel, len(data), flush=True)
nova_tree = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})
commit = call("POST", "/git/commits", {
    "message": "Brasil e Mundo 19:35: 7 materias novas (treguas Ucrania, Focus 5,20%, dolar/bolsa, BRB/Caixa, LDO/vetos, petroleo, Akira) com capas ineditas e audio na voz exclusiva Astonished Cello; fora do feed AMESC",
    "tree": nova_tree["sha"], "parents": [head]})
print("commit:", commit["sha"])
upd = call("PATCH", "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
print("main ->", upd["object"]["sha"][:12]); print("PUBLICADO")
