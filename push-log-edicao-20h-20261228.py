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
marker = "## 2026-12-28 20h — Edição das 20h: conferência ao vivo, IndexNow e Instagram (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Conferência ao vivo como leitor (cache furado): matéria da Celesc das 19h42 e atualização de Torres com bloqueios do Réveillon no ar — página renderizada com cards premium separados, capa carregando, player compacto via meta portal:audio exatamente 1 em cada, travas de player antigo e código cru zeradas também no HTML ao vivo de Torres, MP3 -v3 de Torres HTTP 200 audio/mpeg com tamanho/hash iguais ao local (655.725 bytes), noticias.json ao vivo com 605 registros e Alpha fixada em 1º seguida da Celesc, feed.xml com a Celesc na 1ª entrada. Commit da atualização de Torres: 22a8ec1bb45ee32a8c062b0606c10a54a827cee0.
- IndexNow: HTTP 200, 2 URLs enviadas (Celesc nova + Torres atualizada).
- Instagram só @portallivresom (conta maior; menor só emergência, sem duplicar): duplicidade conferida antes (topo era o Financeiro das 19h); carrossel 2 slides -limpo de instagram/rodada-20261228-20h/ PUBLICADO pelo conector, feed media 17984232554916799 (Celesc Gaivota/Sombrio + Maracajá, legenda com URLs, crédito e @prefeiturabalneariogaivota @prefeituradesombrio @prefeiturademaracaja). Story retornou 429 Daily Limit Reached — story-celesc-limpo.jpg em FILA pronta sem regerar, retomar na próxima janela conferindo duplicidade; fila das 18h parcialmente coberta por este carrossel, sem republicar duplicado. Sem Reel nesta rotina, nada na Telemensagem Alpha, sem Facebook/Threads. Comentário fixado da home pendente pelo app. Item 935 do coletor marcado ATUALIZADO com o slug; 934/936/937 em apuração com retorno às 21h e 938 segurado pela meta 50/10/40.
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "instagram/rotina-log.md": (BASE / "instagram/rotina-log.md").read_bytes(),
         "push-log-edicao-20h-20261228.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Log edicao 20h 28/12/2026: conferencia ao vivo, IndexNow HTTP 200 e Instagram @portallivresom (story em fila 429)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
