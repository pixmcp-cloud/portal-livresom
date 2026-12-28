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
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]
print("main", head)
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "- Conferência ao vivo da Celesc 19h42/20h de 28/12/2026:"
assert marker not in remote_log
assert "Celesc: Gaivota 139 e Sombrio 58" in remote_log
linha = (marker + " commit `0f3987d84b1f` na main (sobre `94a6fee57482`, sem force push). "
 "Página nova ao vivo com user-agent mobile e cache furado: HTTP 200, 19.077 bytes idênticos aos locais, "
 "com Regional Criciúma 1.777, Araranguá 1.446, Gaivota 139 na Praia Jardim Ultramar, Sombrio 58 na Vila Boa Esperança, "
 "área da Celesc 5.807/0,15% e fonte CELESC2026-24; player antigo e código cru zerados, 1 meta portal:audio. "
 "noticias.json ao vivo idêntico ao local (605 registros, Alpha fixada em 1º, matéria da Celesc em seguida), "
 "feed.xml idêntico com a matéria como primeira entrada, capa WebP 200 image/webp (50.912 bytes) e MP3 200 audio/mpeg "
 "(658.797 bytes), tamanhos iguais aos locais. IndexNow HTTP 200, 1 URL enviada. Sem redes sociais nesta tarefa, "
 "nada na Telemensagem Alpha, sem gastos.\n")
merged = (remote_log.rstrip("\n") + "\n" + linha).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "push-log-celesc-2000-20261228.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Log Mestre: conferencia ao vivo Celesc 19h42/20h 28/12/2026",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
# só grava o log local se ele ainda for o do commit anterior (sem pisar trabalho simultâneo local)
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
if "Celesc: Gaivota 139 e Sombrio 58" in local_log and marker not in local_log:
    (BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
    print("log local atualizado")
else:
    print("log local difere; mantido como esta")
