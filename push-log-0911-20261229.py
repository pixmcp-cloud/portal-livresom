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
marker = "## 2026-12-29 09:11 (Brasília) — Bombeiros Nova Veneza e Sombrio 73 anos: conferência ao vivo, IndexNow e Instagram (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Commits: Bombeiros Nova Veneza b9c213c56129 sobre a main sincronizada 5fb8a3fc68af; Sombrio 73 anos 605660c7819b sobre b9c213c56129 (main ressincronizada entre as duas, sem force push). Conferência ao vivo com cache furado e user-agent mobile: as 2 páginas 200 com MD5 igual ao local, player compacto via meta portal:audio exatamente 1 em cada, cards premium presentes, Fontes BOMBEIROS2026-03 e SOMBRIO2026-02 no bloco final, crédito da assessoria Potyra visível 3 vezes na página de Sombrio, travas de player antigo e código cru zeradas; capas 200 e MP3s 200 com MD5 igual ao local; noticias.json e feed.xml ao vivo com MD5 igual ao local (catálogo 617, Alpha fixada em 1º).
- IndexNow: HTTP 200, 2 URLs enviadas.
- Instagram SOMENTE @portallivresom (conta maior/principal; menor @portal.livresom só emergência, nada na Alpha): carrosséis 3 cards -limpo + stories das duas prontos em instagram/bombeiros-nova-veneza-20261229/ e instagram/sombrio-73-20261229/ (legendas marcando @cbmsc.17bbm/@cbmscoficial e @prefeituradesombrio/@agislainecunha, verificados na lista de perfis monitorados; legenda de Sombrio creditando o envio da assessoria Potyra). Tentativa do carrossel dos Bombeiros pelo conector retornou 429 Daily Limit — cli parado, nada saiu nas redes, fila guardada sem regerar para publicar pelo site/navegador na mesma conta, com comentário fixado exato da home (conector não cria nem fixa comentário), sem duplicar.
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-0911-20261229.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "09:11 29/12/2026: log Bombeiros Nova Veneza e Sombrio 73 conferencia e Instagram", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged)
