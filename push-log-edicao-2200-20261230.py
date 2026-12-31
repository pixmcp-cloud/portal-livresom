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
linha = "- Conferência ao vivo da edição das 22h de 30/12 (commit 70f1d3c96610 sobre main 258e9d027501, sem force push): página nova do cinema de Sombrio 200 com cards, Fontes CINEMASOMBRIO2026-03/04 e player compacto via meta portal:audio exatamente 1 (HTML mobile, cache furado, após sincronização normal); página do tempo 200 com bloco hr22:00, Fonte TEMPO2026-50 e áudio -v16; player antigo e código cru zerados ao vivo nas duas; MP3s 200 audio/mpeg com hash igual ao local (cinema 387.885 bytes, tempo -v16 443.181 bytes); capa 200 image/webp hash igual (86.802 bytes) e OG 200 JPEG 1200x630; feed.xml ao vivo 200 com primeira entrada = matéria nova das 22h; noticias.json ao vivo 659 registros, Alpha fixada em 1º, cinema em seguida e tempo atualizado depois. IndexNow HTTP 200 (2 URLs). Instagram em fila 429 do dia, slugs em fila sem regerar só na maior; nada na Alpha, sem Reel.\n"
assert linha not in remote_log
merged = (remote_log.rstrip("\n") + "\n" + linha).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-edicao-2200-20261230.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "22h 30/12/2026: conferencia ao vivo da edicao no Log Mestre", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
print("local sincronizado")
