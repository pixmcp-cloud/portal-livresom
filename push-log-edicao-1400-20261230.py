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
marker = "## 2026-12-30 14:07 (Brasília) — Edição das 14h: conferência ao vivo, IndexNow e Instagram em fila 429 (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Conferência ao vivo após deploy do commit e8a4573446ba: página do tempo HTTP 200 com bloco "Atualização — 30/12/2026 hr14:00" e alerta laranja presentes, meta portal:audio exatamente 1 apontando para o MP3 -v12, sem player antigo e sem código cru; MP3 HTTP 200 audio/mpeg com MD5 igual ao local; feed.xml 200 com primeira entrada = espumantes Goethe das 13:47 (sem matéria nova nesta edição, só atualização na mesma URL); noticias.json 200 com 647 registros, Alpha fixada em 1º e tempo atualizado logo depois; home 200 sem alteração de identidade. IndexNow HTTP 200, 1 URL enviada (tempo).
- Instagram só @portallivresom maior segue em fila 429 das rodadas anteriores: sem gerar carrossel novo nesta edição (atualização de matéria, sem notícia nova), fila guardada sem regerar para a próxima janela juntar sem duplicar; conta menor sem post, nada na Telemensagem Alpha, sem Reel nesta rotina. Coletor marcado PUBLICADO no item 1021; 1020 segue apurar e 1022 ignorado (Tubarão, fora dos 17).
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-edicao-1400-20261230.py": Path(__file__).read_bytes()}
rotina_remota = fetch("instagram/rotina-log.md", head).decode("utf-8")
linha = "- 2026-12-30 14h edição horária: tempo atualizado no site (INMET laranja até 23h59 em 7 cidades da AMESC, amarelo em Sombrio/Gaivota; commit e8a4573, conferido ao vivo, IndexNow 200); Instagram sem carrossel novo — atualização sem matéria nova e @portallivresom em fila 429 das rodadas anteriores, fila guardada sem gerar para a próxima janela juntar sem duplicar, só na conta maior; menor só emergência, nada na Telemensagem Alpha, sem Reel nesta rotina."
if linha not in rotina_remota:
    files["instagram/rotina-log.md"] = (rotina_remota.rstrip("\n") + "\n" + linha + "\n").encode("utf-8")
    (BASE / "instagram/rotina-log.md").write_bytes(files["instagram/rotina-log.md"])
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}); print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log edicao 14h 30/12/2026: conferencia ao vivo, IndexNow 200 e Instagram em fila 429", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
