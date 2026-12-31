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
marker = "## 2026-12-31 09:26 (Brasília) — Câmara Araranguá Mesa Diretora: conferência ao vivo e Instagram (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Publicação commit a0be3493116e sobre main c46e06b39b0e, sem force push. Conferência ao vivo com cache furado e user-agent mobile: página 200 text/html MD5 igual ao local, MP3 -v2 200 audio/mpeg MD5 igual, capa -limpo 200 image/webp MD5 igual; Alpha fixada preservada em 1º no catálogo e Câmara atualizada em 2º.
- Instagram SOMENTE @portallivresom maior: tentativa única de carrossel 3 cards marcando @camaraararangua retornou HTTP 429 Daily Limit Reached; conector parado para esta tarefa, sem publicar na conta menor nem na Telemensagem Alpha e sem duplicar. Material pronto em instagram/ararangua-camara-mesa-diretora-20261231/ (3 cards -limpo, story -limpo e legenda com link da matéria) para próxima janela. Story editado e comentário fixado exato “https://portal.livresom.com essas e outras noticias no Portal LivreSom” pendentes: conector não cria/fixa comentário de topo e story editado depende de aprovação do rascunho/app.
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-ararangua-camara-mesa-20261231.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log Camara Ararangua Mesa Diretora: ao vivo OK, Instagram 429 pendente", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
local = BASE / "LOG-MESTRE-PORTAL.md"
if local.read_text(encoding="utf-8").rstrip() == remote_log.rstrip():
    local.write_bytes(merged); print("local sincronizado")
else:
    print("local divergente preservado")
