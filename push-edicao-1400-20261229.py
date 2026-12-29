import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json"); r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x: return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
assert head.startswith("ea4065f638ac"), "main avancou: reconciliar antes de publicar"
SLUGS = ["sombrio-pm-recupera-moto-ciclomotor-furtados-lavoura-milho-januaria",
 "balneario-gaivota-prefeitura-interdita-estabelecimento-incidente-eletrico-laudo-art",
 "torres-motociclista-46-anos-morre-br-101-veiculo-fugiu-km-9"]
files = ["noticias.json","sitemap.xml","sitemap-news.xml","feed.xml","home-audio.json","fontes-links.json",
 "LOG-MESTRE-PORTAL.md","edicao-1400-20261229.py","artigos-1400-20261229-dados.py","push-edicao-1400-20261229.py",
 "instagram/rotina-log.md",
 "cidades/gaivota.html","cidades/sombrio.html","cidades/torres.html"]
for s in SLUGS: files += [f"noticias/{s}.html", f"audios/{s}.mp3"]
files += ["images/sombrio-moto-ciclomotor-recuperados-januaria-20261229-limpo.webp",
 "images/sombrio-moto-ciclomotor-recuperados-januaria-20261229-og-limpo.jpg",
 "images/balneario-gaivota-estabelecimento-interditado-incidente-eletrico-20261229-limpo.webp",
 "images/balneario-gaivota-estabelecimento-interditado-incidente-eletrico-20261229-og-limpo.jpg",
 "images/torres-br-101-motociclista-km-9-20261229-limpo.webp",
 "images/torres-br-101-motociclista-km-9-20261229-og-limpo.jpg"]
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path in files:
    data = (BASE / path).read_bytes()
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "14:00 29/12/2026: Sombrio veiculos recuperados Januaria, Gaivota estabelecimento interditado, Torres motociclista BR-101", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
