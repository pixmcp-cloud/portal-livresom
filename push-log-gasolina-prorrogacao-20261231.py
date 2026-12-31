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
log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
line = ("- Conferência ao vivo da atualização da gasolina (commit 42e607ec3d85 sobre main 0aaea9255d0e, sem force push; "
        "navegador ao vivo às 18:06–18:07 de 31/12, janela desktop 1536px com zoom ampliado para estreitar a largura, sem emulação mobile real): "
        "versão atualizada já no ar na primeira abertura, título novo com prorrogação até 31 de janeiro e R$ 0,79, selo atualizado às 18:00 de 31/12, "
        "cards legíveis sem sobreposição, player compacto único, capa carregando, Fontes COMBUSTIVEL2026-04/05/06 só no final, nenhum código cru visível. "
        "IndexNow tentado 2 vezes com a URL da matéria: endpoint api.indexnow.org encerrou a conexão sem resposta nas duas (RemoteDisconnected), sem confirmação de aceite. "
        "Observação: a finalização editorial local incluiu no sitemap.xml deste commit 2 URLs da edição regional das 18h ainda não publicadas naquele momento e o lastmod de Torres/Réveillon.")
assert line not in log
merged = (log.rstrip("\n") + line + "\n").encode("utf-8")
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in [("LOG-MESTRE-PORTAL.md", merged),
                   ("push-log-gasolina-prorrogacao-20261231.py", Path(__file__).read_bytes())]:
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Log: conferencia ao vivo gasolina prorrogada 31/12 18h + IndexNow sem resposta",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
