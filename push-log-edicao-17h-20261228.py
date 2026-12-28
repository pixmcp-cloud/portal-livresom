import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x:
            return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        return e.code, read_json_response(e)
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st == 200, (f, st)
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "- Conferência ao vivo da edição das 17h de 28/12/2026:"
if marker in remote_log:
    print("ja registrado"); raise SystemExit
entry = (marker + " commit c747b9a09e9a na main (sobre 416aa6c6552e, sem force push). Página nova de Araranguá e página de Torres atualizada ao vivo com user-agent mobile e cache furado: HTTP 200, tamanhos e hash idênticos aos locais (17.815 e 22.256 bytes), feed.xml ao vivo idêntico com a matéria de Araranguá como primeira entrada, noticias.json ao vivo idêntico com 602 registros e Alpha fixada em 1º, capa WebP 200 image/webp (114.978 bytes) e MP3s 200 audio/mpeg com tamanhos/hash iguais (619.053 e 1.239.405 bytes); player antigo e código cru zerados no HTML ao vivo, 1 meta portal:audio em cada página. IndexNow HTTP 200 com as 2 URLs. Instagram: post único + story publicados pelo conector SÓ na @portallivresom (conta maior/principal; menor só emergência/urgente) — feed media 18141552217788846 e story media 18107530208536062, artes -limpo conferidas visualmente (capa de Torres pulada pela trava de capa repetida), legenda com as duas matérias, URLs e crédito de imagem ilustrativa; sem Reel, sem Facebook/Threads/Telemensagem Alpha; comentário fixado da home pendente pelo app. Itens 921 e 922 marcados PUBLICADO no coletor; 923 e 924 seguem em apuração para as 18h/21h.\n")
merged = (remote_log.rstrip("\n") + "\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "instagram/rotina-log.md": (BASE / "instagram/rotina-log.md").read_bytes(),
         "instagram/rodada-20261228-17h/carrossel-20261228-1705-1-limpo.jpg": (BASE / "instagram/rodada-20261228-17h/carrossel-20261228-1705-1-limpo.jpg").read_bytes(),
         "instagram/rodada-20261228-17h/story-20261228-1705-limpo.jpg": (BASE / "instagram/rodada-20261228-17h/story-20261228-1705-limpo.jpg").read_bytes(),
         "instagram/rodada-20261228-17h/legenda.txt": (BASE / "instagram/rodada-20261228-17h/legenda.txt").read_bytes(),
         "push-log-edicao-17h-20261228.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log Mestre: conferência ao vivo, IndexNow e fila Instagram da edição 14h 28/12/2026", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
