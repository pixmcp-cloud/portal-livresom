import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "17800876603050cf5ed059a6b823a64ee96d7f8b"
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
assert head == BASE_HEAD, f"main moveu {BASE_HEAD} -> {head}"
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
entry = """- Conferência ao vivo da edição das 06h de 31/12 (commit 178008766030 sobre main e4b47337c39d, sem force push): Bom Dia AMESC 31/12 200 com cards, capa premium data 31/12/2026 e player compacto via meta portal:audio exatamente 1, player antigo e código cru zerados ao vivo; MP3 200 audio/mpeg 1.005.165 bytes com MD5 igual ao local; capa 200 image/webp 108.556 bytes; feed.xml ao vivo 200 com primeira entrada = Bom Dia AMESC 31/12; noticias.json ao vivo 660 registros, Alpha fixada em 1º e Bom Dia em 2º; horoscopo.html ao vivo com 31/12/2026 e 01/01/2027, Madame Astra, sem áudios. IndexNow HTTP 200 (1 URL). Instagram @portallivresom maior retornou 429 Daily Limit no carrossel das 06h — carrossel 5 slides + story em fila pronta sem regerar em instagram/rodada-20261231-06h/ (legenda.txt com URLs e @defesacivilsc @prefeiturabalneariogaivota @prefeituraararangua), próxima janela junta sem duplicar; menor só emergência (nenhuma), nada na Alpha, sem Reel nesta rotina. Coletor marcado: 1053/1055/1056 PUBLICADO com slug, 1054 segue apurar.
"""
assert "Conferência ao vivo da edição das 06h de 31/12" not in remote_log
merged = (remote_log.rstrip("\n") + "\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-edicao-0600-20261231.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Log 06h 31/12/2026: conferencia ao vivo, IndexNow 200 e Instagram em fila 429",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
print("local sincronizado")
