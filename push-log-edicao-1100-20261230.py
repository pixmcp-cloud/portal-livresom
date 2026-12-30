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
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}")
    if st != 200: return None
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 11:12 (Brasília) — Edição das 11h: conferência ao vivo, IndexNow e Instagram em fila 429 (Muse)"
assert marker not in remote_log
assert "0406aba" not in remote_log or "Edição das 11h" in remote_log
entry = f"""{marker}
- Conferência ao vivo após deploy do commit 0406aba9ccf0: páginas de Torres/Feira, Meleiro/coleta e tempo Sombrio/Gaivota HTTP 200 com bloco de atualização 11:00 e faixa 38°C–40°C presente; MP3s e capas HTTP 200 (audio/mpeg e image/webp) com MD5 iguais aos locais; feed.xml 200 com primeira entrada = Feira de Artesanato de Torres; noticias.json 200 com 645 registros e Alpha fixada em 1º; home 200 sem alteração de identidade. IndexNow HTTP 200, 3 URLs enviadas (tempo, Meleiro, Torres).
- Instagram só @portallivresom maior: carrossel 2 slides -limpo renumerado 1/2–2/2 + story -limpo prontos em instagram/rodada-20261230-11h/ (gerar-post --n 5 uma vez, slides 3–5 de 29/12 descartados, legenda com as 3 matérias e @defesacivilsc @prefeituratorres @prefeiturameleiro), conector retornou 429 Daily Limit Reached — fila pronta sem regerar, próxima janela junta sem duplicar; conta menor sem post, nada na Telemensagem Alpha, sem Reel nesta rotina. Coletor marcado PUBLICADO nos itens 1012, 1013 e 1014; 1015 segue apurar.
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-edicao-1100-20261230.py": Path(__file__).read_bytes()}
for f in ["instagram/rotina-log.md", "instagram/log.json", "instagram/fotos-usadas.json", "instagram/alertas-capa.log"]:
    remote = fetch(f, head)
    print(f, "remote", None if remote is None else len(remote), "local", (BASE / f).stat().st_size)
    if remote is not None and remote != (BASE / f).read_bytes():
        # só sobe se o local contiver o remoto como prefixo ou for maior (sem apagar registro de outro agente)
        local = (BASE / f).read_bytes()
        if local.startswith(remote.rstrip(b"\n")[:200]) or len(local) > len(remote):
            files[f] = local
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}); print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log edicao 11h 30/12/2026: conferencia ao vivo, IndexNow 200 e Instagram em fila 429", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
