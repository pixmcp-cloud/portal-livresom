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
entry = """- Conferência ao vivo da edição das 18h de 31/12 (commit f0e9ccd13b53 sobre main 42e607ec3d85, que trazia a atualização Brasil e Mundo das 18h — reconciliado sem sobrescrever, sem force push): páginas novas de Torres fogos e do delegado-geral 200 com título, cards premium, capa carregando com legenda Imagem ilustrativa, player compacto via meta portal:audio exatamente 1, player antigo e código cru zerados ao vivo; Réveillon de Torres 200 já com bloco hr18:00 de 31/12 e áudio -v8; MP3s 200 audio/mpeg com MD5 igual ao local (396.909, 440.109 e 308.013 bytes); capas WebP 200 com MD5 igual; feed.xml ao vivo com primeira entrada = Torres fogos das 18h; noticias.json ao vivo 667 registros, Alpha fixada em 1º, Torres fogos em 2º, delegado-geral em 3º, Réveillon atualizado em 4º. IndexNow: ping das 3 URLs falhou por desconexão remota do api.indexnow.org (RemoteDisconnected, sem resposta HTTP) — falha registrada, edição mantida. Coletor marcado: 1075, 1077 e 1078 PUBLICADO com slug; 1076/1079 seguem apurar. Instagram só @portallivresom maior: slugs novos em fila sem regerar; menor só emergência (nenhuma na AMESC), nada na Alpha, sem Reel nesta rotina.
"""
assert "Conferência ao vivo da edição das 18h de 31/12" not in local_log
merged = (local_log.rstrip("\n") + "\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "instagram/rotina-log.md": (BASE / "instagram/rotina-log.md").read_bytes(),
         "push-log-edicao-1800-20261231.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Log edicao 18h 31/12/2026: conferencia ao vivo + IndexNow falhou por desconexao",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
print("local sincronizado")
