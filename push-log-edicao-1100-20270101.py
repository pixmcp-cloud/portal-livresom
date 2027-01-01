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
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}")
    if st != 200: return None
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
line = "- Conferência ao vivo da edição das 11h de 01/01/2027 (commit 9002696d8dda sobre main 8fe105963b9f, sem force push): páginas do tempo (69.465 bytes) e de Torres (32.894 bytes) 200 MD5 igual ao local (user-agent mobile, cache furado, após propagação), bloco datado hr11:00 e cards premium nas duas, player compacto via meta portal:audio exatamente 1, player antigo e código cru zerados; MP3s -v20 (616.173 bytes) e -v12 (364.653 bytes) 200 audio/mpeg com tamanho igual ao local; feed.xml ao vivo primeira entrada = Garota Arroio das 10h; noticias.json ao vivo 671 registros, Alpha fixada em 1º. IndexNow falhou por conexão (RemoteDisconnected em 2 tentativas; falha não desfaz a edição, registrada). Coletor marcado: 1096 e 1097 PUBLICADOS como atualização mesma URL. Instagram @portallivresom maior segue em limite diário 429 com fila das 10h pronta sem regerar; menor só emergência (nenhuma na AMESC), nada na Alpha, sem Reel nesta rotina."
assert "Conferência ao vivo da edição das 11h de 01/01/2027" not in remote_log
merged = (remote_log.rstrip("\n") + "\n" + line + "\n").encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "instagram/rotina-log.md": (BASE / "instagram/rotina-log.md").read_bytes(),
         "push-log-edicao-1100-20270101.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201)
st, commit = req("POST", API + "/git/commits", {"message": "Log edicao 11h 01/01/2027: conferencia ao vivo tempo e Torres", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("OK", upd["object"]["sha"])
