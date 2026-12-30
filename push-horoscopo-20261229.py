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
# sincronizar/comparar antes: remoto ainda no dia 28, amanhã remoto = 29 (o que viramos)
rh = json.loads(fetch("horoscopo.json", head)); ra = json.loads(fetch("horoscopo-amanha.json", head))
print("remoto hoje", rh["data"], "remoto amanha", ra["data"])
assert rh["data"] == "2026-12-29" and ra["data"] == "2026-12-30", (rh["data"], ra["data"])
local_hoje = json.loads((BASE/"horoscopo.json").read_text())
assert local_hoje == ra, "hoje local != amanha remoto (virada)"
local_amanha = json.loads((BASE/"horoscopo-amanha.json").read_text())
assert local_amanha["data"] == "2026-12-31" and len(local_amanha["signos"]) == 12
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 06:00 (Brasília) — Horóscopo Madame Astra virado para 30/12, amanhã 31/12 gerado sem áudios (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (horoscopo.json remoto 2026-12-29 e horoscopo-amanha.json remoto 2026-12-30 conferidos; sem restaurar local velho, sem force push, Log Mestre mesclado do remoto).
- Horóscopo de hoje (quarta, 30/12/2026) virado do arquivo de amanhã gerado ontem: Lua minguante gibosa em Libra (51% iluminada), 12 signos distintos conferidos, Madame Astra, amor neutro. Amanhã (31/12/2026) gerado em texto com scripts/buscar-horoscopo.py --data 2026-12-31: Lua minguante em Libra, 12 textos distintos.
- SEM áudios por decisão do Maikon de 28/12 (economia de tokens): nenhum MP3 gerado, nenhum vídeo de Status, nenhum botão Ouvir novo, horoscopo-audio.json e áudios existentes intocados. horoscopo.html regenerado com scripts/gerar-horoscopo-html.py --json horoscopo.json --amanha horoscopo-amanha.json (HOJE 30/12 + AMANHÃ 31/12), travas de player antigo e código cru zeradas no HTML.
- Validações saída zero antes do push: portal_identity --check PASS (1.896 páginas) e editorial_municipal PASS (610 registros, 0 regressões). Sem mudança de layout/identidade, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"sitemap-news.xml": (BASE/"sitemap-news.xml").read_bytes()}
for f in ["horoscopo.json", "horoscopo-amanha.json", "horoscopo.html"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-horoscopo-20261229.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "06:00 30/12/2026: horoscopo Madame Astra 30/12 virado, 31/12 gerado sem audios",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
