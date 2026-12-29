import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x:
            return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st == 200, (f, st)
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200
    return base64.b64decode(b["content"])

MODE = sys.argv[1]  # shows | log
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]
print("main", head)
files = {}
if MODE == "shows":
    remote = fetch("shows.html", head).decode("utf-8")
    assert "Grade conferida pela redação em 29/12/2026" not in remote, "já atualizado na main"
    assert "Grade conferida pela redação em 28/12/2026" in remote
    files["shows.html"] = (BASE / "shows.html").read_bytes()
    msg = "Shows 29/12/2026: grade conferida, Gaivota na Terceira Avenida com GDO e DJ Cardoso, aviso de temporais"
else:
    entry = (BASE / "instagram/shows-20261229-16h/log-entry.md").read_text(encoding="utf-8")
    remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
    assert "2026-12-29 16:00 (Brasília) — Divulgação diária de shows" not in remote_log
    merged = (remote_log.rstrip("\n") + "\n\n" + entry.rstrip("\n") + "\n").encode("utf-8")
    files["LOG-MESTRE-PORTAL.md"] = merged
    msg = "Log Mestre: divulgação diária de shows 29/12/2026"
files["push-shows-20261229-16h.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": msg, "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
if MODE == "log":
    (BASE / "LOG-MESTRE-PORTAL.md").write_bytes(files["LOG-MESTRE-PORTAL.md"])
