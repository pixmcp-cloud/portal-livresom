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
marker = "## 2026-12-30 16:05 (Brasília) — Edição das 16h: conferência ao vivo, IndexNow e Instagram em fila 429 (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Conferência ao vivo após deploy do commit 08fd7aa127ce (a main havia avançado com a rodada Shows 0331e84981f1 durante o primeiro push; edição fundida sobre ela sem atropelar, só shows.html fora do escopo): as 3 páginas HTTP 200 com os blocos novos presentes (aulão com Drika Munhoz/Letícia Luiz; tempo com "Atualização — 30/12/2026 hr16:00" do alerta amarelo de 01/01; Torres com Claus e Vanessa às 21h de hoje e Paralamas às 00h15), meta portal:audio exatamente 1 em cada uma, sem player antigo e sem código cru; os 3 MP3s e a capa do aulão HTTP 200 com MD5 iguais aos locais; feed.xml 200 com primeira entrada = aulão das 16h; noticias.json 200 com 652 registros, Alpha fixada em 1º, tempo de Sombrio/Gaivota em 2º. IndexNow HTTP 200, 3 URLs enviadas (primeira tentativa pelo script caiu com RemoteDisconnected; reenvio direto aceito).
- Instagram só @portallivresom maior segue em fila 429 das rodadas anteriores: sem gerar carrossel novo nesta edição, slugs em fila guardada sem regerar para a próxima janela juntar sem duplicar, marcando @prefeituradoarroio e @prefeituratorres da lista oficial; conta menor sem post, nada na Telemensagem Alpha, sem Reel nesta rotina. Coletor marcado PUBLICADO nos itens 1028, 1029 e 1030.
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "instagram/rotina-log.md": (BASE / "instagram/rotina-log.md").read_bytes(),
         "push-log-edicao-1600-20261230.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "16h 30/12/2026: log conferencia ao vivo, IndexNow e Instagram em fila 429",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
print("local sincronizado")
