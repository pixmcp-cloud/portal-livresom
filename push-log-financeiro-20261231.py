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
if local_log != remote_log:
    print("log remoto avancou; reconciliando sobre ele")
    local_log = remote_log
entry = """- Conferência ao vivo do Financeiro 31/12 (commit 4df09d394cb8 sobre a main 00bdd47157ea, sem force push): página 200 com 22.251 bytes e MD5 iguais aos locais, user-agent mobile e cache furado (HTML ao vivo em hidden_files do goal financeiro-20261231-pagina-ao-vivo-mobile.html); player compacto via meta portal:audio (1), player antigo e código cru = 0 no HTML ao vivo, bloco Fontes FINANCEIRO2026-42 a 47 presente; capa e MP3 200; área brasil-e-mundo.html ao vivo com o card novo; IndexNow HTTP 200, 2 URLs.
- Divulgação do Financeiro 31/12: Instagram primeiro, só na conta maior @portallivresom (duplicidade conferida antes; topo era a grade de shows da virada) — carrossel de 4 cards pelo conector: https://www.instagram.com/p/DhoQkn7CYO7/ e story 1080×1920 publicado pelo conector (media 17993364317883323), sem sticker de link nesta via; comentário fixado da home pendente pelo app (conector não fixa). Facebook página Portal.Livresom: post direto com os 4 cards publicado: https://facebook.com/100063761340760/posts/pfbid0mCJ2uJoYj3u9Zo3R4YgHJBJCi1eDYaHiu6NNGtPgBQ1D68Bv5AzHeGr9rVnLPTqil/ Nada na Telemensagem Alpha, nada na conta menor, sem gastos.
"""
assert "Divulgação do Financeiro 31/12" not in local_log
merged = (local_log.rstrip("\n") + "\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "instagram/rotina-log.md": (BASE / "instagram/rotina-log.md").read_bytes(),
         "push-log-financeiro-20261231.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Log Financeiro 31/12/2026: conferencia ao vivo + divulgacao Instagram e Facebook",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
print("local sincronizado")
