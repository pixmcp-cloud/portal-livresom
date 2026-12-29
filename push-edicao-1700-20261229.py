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
assert head.startswith("d4a0ca701489"), "main avancou: reconciliar antes de publicar"
SLUGS = ["sombrio-manutencao-emergencial-agua-guarita-sao-pedro-sao-francisco-normalizacao-17h","sombrio-pm-recupera-veiculo-furtado-sao-camilo-condutor-foge-mata","ararangua-motorista-sem-cnh-foge-prf-br-101-picape-tomba-sanga-do-marco"]
files = ["noticias.json","sitemap.xml","sitemap-news.xml","feed.xml","home-audio.json","fontes-links.json",
 "LOG-MESTRE-PORTAL.md","edicao-1700-20261229.py","artigos-1700-20261229-dados.py","push-edicao-1700-20261229.py","sync-check-edicao-1700-20261229.py",
 "instagram/rotina-log.md",
 "cidades/ararangua.html","cidades/arroio-do-silva.html","cidades/criciuma.html","cidades/ermo.html","cidades/gaivota.html","cidades/jacinto-machado.html","cidades/maracaja.html","cidades/meleiro.html","cidades/morro-grande.html","cidades/passo-de-torres.html","cidades/praia-grande.html","cidades/santa-rosa-do-sul.html","cidades/sao-joao-do-sul.html","cidades/sombrio.html","cidades/timbe-do-sul.html","cidades/torres.html","cidades/turvo.html"]
for s in SLUGS: files += [f"noticias/{s}.html", f"audios/{s}.mp3"]
files += ["images/sombrio-manutencao-agua-guarita-20261229-limpo.webp","images/sombrio-manutencao-agua-guarita-20261229-og-limpo.jpg",
 "images/sombrio-pm-veiculo-recuperado-sao-camilo-20261229-limpo.webp","images/sombrio-pm-veiculo-recuperado-sao-camilo-20261229-og-limpo.jpg",
 "images/ararangua-picape-tombada-sanga-do-marco-20261229-limpo.webp","images/ararangua-picape-tombada-sanga-do-marco-20261229-og-limpo.jpg"]
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path in files:
    data = (BASE / path).read_bytes()
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "17:00 29/12/2026: Sombrio agua Guarita, PM veiculo Sao Camilo e Ararangua fuga PRF BR-101", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
