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
line = '- Conferência ao vivo da edição das 17h de 31/12 (commit bba02f90ab5c sobre main 57efef7eedda, sem force push; navegador ao vivo às 17h05–17h06, largura desktop 1536x743, sem emulação mobile): página nova da CDL de Sombrio aberta com título, selo Comércio/Sombrio 31/12 17:00, capa carregando com legenda Imagem ilustrativa, cards das cinco ganhadoras legíveis e separados, player compacto presente, nenhum código cru visível e bloco Fontes CDLSOMBRIO2026-01/02 só no final; Garota Verão aberta já com atualizado às 17:00 de 31/12, bloco hr17:00 abrindo o texto corrido (depois dos cards de classificação), capa e player compacto ok, sem código cru; feed.xml ao vivo com primeira entrada = CDL das 17h (pubDate 17:00 -03:00) e segunda = Arroio das 15h. Home ao vivo atualizada às 17:00 com a CDL como primeiro destaque/card em Mais Notícias; Alpha fixada segue em 1º no catálogo (665 registros) e garantirFixados intacto no index.html — na largura desktop conferida, a Alpha apareceu no rodízio de publicidade e no botão flutuante, sem alteração de estrutura/feed nesta edição (feed congelado). IndexNow HTTP 200 (2 URLs). Coletor marcado: 1069 e 1072 PUBLICADO com slug; 1070/1071/1073/1074 seguem apurar. Instagram só @portallivresom maior: slug da CDL em fila para a próxima janela sem regerar; menor só emergência (nenhuma na AMESC), nada na Alpha, sem Reel nesta rotina.' 
assert "commit bba02f90ab5c sobre main" not in base
merged = (base.rstrip("\n") + "\n" + line + "\n").encode("utf-8")
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in [("LOG-MESTRE-PORTAL.md", merged), ("push-log-edicao-1700-20261231.py", Path(__file__).read_bytes())]:
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log Mestre: conferencia ao vivo edicao 17h 31/12, IndexNow 200", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
