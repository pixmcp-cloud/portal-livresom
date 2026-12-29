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
marker = "## 2026-12-29 09:23 (Brasília) — Verão em Timbé do Sul: conferência ao vivo, IndexNow e Instagram pendente (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Commit da matéria: fd2c64150a71 sobre a main sincronizada 5993bffb262e (depois de Bombeiros Nova Veneza e Sombrio 73 anos, sem force push). Conferência ao vivo com cache furado e user-agent mobile: página 200 com MD5 igual ao local, player compacto via meta portal:audio exatamente 1, cards premium e galeria presentes, Fonte TIMBE2026-02 no bloco final, telefone (48) 99180-1605 presente, travas de player antigo e código cru zeradas; capa 200 image/webp e MP3 200 audio/mpeg com MD5 igual ao local; noticias.json ao vivo com 618 registros, Alpha fixada em 1º e Timbé verão em 2º.
- IndexNow: HTTP 200, 1 URL enviada (matéria do verão em Timbé do Sul).
- Instagram SOMENTE @portallivresom (conta maior/principal; menor @portal.livresom só emergência, nada na Alpha): carrossel 3 cards -limpo + story + legenda prontos em instagram/timbe-verao-20261229/ marcando @euamotimbe e @prefeituratimbedosul; a publicação pelo conector não saiu porque o cartão de aprovação expirou sem resposta — nada foi postado nas redes ainda, fila pronta sem regerar para o navegador/pai publicar com o comentário fixado exato da home.
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-timbe-verao-20261229.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "09:23 29/12/2026: log Verao Timbe do Sul conferencia ao vivo e Instagram pendente", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
