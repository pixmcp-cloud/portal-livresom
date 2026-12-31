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
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st == 200, (f, st)
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200, (f, st)
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
base = remote_log if len(remote_log) >= len(local_log) else local_log
line = "- Conferência ao vivo da edição das 09h de 31/12 (commit 148f67e7fac5 sobre main cb63a278ce9f, sem force push; main havia avançado com o commit Jogos do Dia durante a edição e foi reconciliada sem sobrescrever, Log local preservando Jogos + 08h): página da dengue 200 com cards premium, Fontes DENGUE2026-01/02 e player compacto via meta portal:audio exatamente 1 (HTML mobile, cache furado, 19.162 bytes), player antigo e código cru zerados ao vivo; MP3 200 audio/mpeg 609.645 bytes; capa 200 image/webp 117.578 bytes; feed.xml ao vivo 200 com primeira entrada = dengue das 09h; noticias.json ao vivo 661 registros, Alpha fixada em 1º e dengue em 2º. IndexNow HTTP 200 (1 URL). Coletor marcado: 1058 PUBLICADO com slug. Instagram em fila sem regerar só na maior; nada na Alpha, sem Reel."
assert "commit 148f67e7fac5 sobre main" not in base
merged = (base.rstrip("\n") + "\n" + line + "\n").encode("utf-8")
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in [("LOG-MESTRE-PORTAL.md", merged), ("push-log-edicao-0900-20261231.py", Path(__file__).read_bytes())]:
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log Mestre: conferencia ao vivo edicao 09h 31/12, IndexNow 200", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
