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
assert head.startswith("c9750e582fec"), "main avancou: reconciliar antes de publicar"
SLUGS = ["passo-torres-carro-quebra-dois-postes-bellatorres-ceprag-restabelece-energia",
 "ararangua-pm-recupera-honda-biz-furtada-abandonada-sem-placas-barranca",
 "criciuma-prf-retem-onibus-porto-velho-abs-inoperante-licenciamento-vencido"]
files = ["noticias.json","sitemap.xml","sitemap-news.xml","feed.xml","home-audio.json","fontes-links.json",
 "LOG-MESTRE-PORTAL.md","edicao-1200-20261229.py","push-edicao-1200-20261229.py",
 "cidades/ararangua.html","cidades/criciuma.html","cidades/passo-de-torres.html"]
for s in SLUGS: files += [f"noticias/{s}.html", f"audios/{s}.mp3"]
files += ["images/passo-torres-postes-bellatorres-ceprag-20261229-limpo.webp",
 "images/passo-torres-postes-bellatorres-ceprag-20261229-og-limpo.jpg",
 "images/ararangua-honda-biz-recuperada-barranca-20261229-limpo.webp",
 "images/ararangua-honda-biz-recuperada-barranca-20261229-og-limpo.jpg",
 "images/criciuma-onibus-prf-abs-br-101-20261229-limpo.webp",
 "images/criciuma-onibus-prf-abs-br-101-20261229-og-limpo.jpg"]
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path in files:
    data = (BASE / path).read_bytes()
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "12:00 29/12/2026: Passo de Torres postes BellaTorres, Ararangua Honda Biz recuperada, Criciuma onibus PRF ABS", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
