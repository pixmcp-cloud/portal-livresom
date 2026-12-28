import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x:
            return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        return e.code, read_json_response(e)
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st == 200, (f, st)
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "- Conferência ao vivo da edição das 14h de 28/12/2026:"
if marker in remote_log:
    print("ja registrado"); raise SystemExit
entry = (marker + " commit dd0d3b20e975 na main (primeira tentativa 328e52f0 barrada por avanço simultâneo da main com o log de Brasil e Mundo das 14h; reconciliado sem sobrescrever, sem force push). Páginas do IPS, de Torres e do tempo atualizada ao vivo com cache furado: HTTP 200, tamanhos idênticos aos locais (19.565 / 18.844 / 24.160 bytes), Fontes IPS2026-01, VERAO2026-01 e TEMPO2026-35 presentes, feed.xml ao vivo com a matéria do IPS como primeira entrada, noticias.json ao vivo com as duas novas, MP3s 200 audio/mpeg. IndexNow HTTP 200 com as 3 URLs (2 novas + tempo atualizada). Instagram: carrossel 2 slides -limpo + story da principal (Sombrio) em instagram/rodada-20261228-14h/, legenda com resumos, URLs, créditos e @prefeituradesombrio/@prefeituratorres verificados; conector 429 Daily Limit na @portal.livresom — fila pronta nas duas contas para publicar pelo site como nas edições 11h/12h ou no reset do limite, mesma arte/legenda, sem regerar, sem Reel, sem Alpha/Facebook/Threads; comentário fixado da home pendente pelo app. Itens 907/908/910 marcados PUBLICADO no coletor; 905/906/909 seguem em apuração para as 15h.\n")
merged = (remote_log.rstrip("\n") + "\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged,
         "instagram/rotina-log.md": (BASE / "instagram/rotina-log.md").read_bytes(),
         "push-log-edicao-14h-20261228.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log Mestre: conferência ao vivo, IndexNow e fila Instagram da edição 14h 28/12/2026", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
