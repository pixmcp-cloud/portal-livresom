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
entry = "- Conferência ao vivo da edição das 20h de 31/12 (boletim Celesc das 19h54, commit 6362d8ec37c9 sobre a main 90d92a9a717e, sem force push, mesclando fontes/sitemap/log sobre o trabalho simultâneo Brasil e Mundo): página 200 com 18.121 bytes e MD5 iguais aos locais, user-agent mobile e cache furado; player compacto via meta portal:audio exatamente 1, player antigo e código cru = 0 no HTML ao vivo, Fonte CELESC2026-28 presente; capa e MP3 200 com MD5 iguais aos locais; catálogo ao vivo com 669 registros, Alpha fixada em 1º e matéria Celesc logo depois; IndexNow HTTP 200, 1 URL. Divulgação nas redes segue pelas rotinas das 20h (Instagram/Resumo), sem duplicar nesta via.\n"
assert "Conferência ao vivo da edição das 20h de 31/12 (boletim Celesc" not in remote_log
merged = (remote_log.rstrip("\n") + "\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "push-log-edicao-2000-20261231.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Log edicao 20h 31/12/2026: conferencia ao vivo boletim Celesc 19h54",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
if local_log == remote_log:
    (BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
    print("local sincronizado")
else:
    print("log local divergia; não sobrescrito")
