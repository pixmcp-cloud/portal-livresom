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
marker = "## 2026-12-29 09:00 (Brasília) — Edição das 09h: conferência ao vivo, IndexNow e Instagram em fila por 429 (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Commit da edição: 4fe7103ea1a6 sobre a main sincronizada cd7408fdac1a (sem force push). Conferência ao vivo com cache furado e user-agent mobile: as duas páginas 200 com MD5 igual ao local, player compacto via meta portal:audio exatamente 1 em cada uma, cards premium presentes, Fontes SOMBRIO2026-01 e ARARANGUA2026-04/05 no bloco final, travas de player antigo e código cru zeradas; capas 200 image/webp e MP3s 200 audio/mpeg com MD5 igual ao local; noticias.json e feed.xml ao vivo com MD5 igual ao local (catálogo 615, Alpha fixada em 1º, primeira entrada do feed é a matéria do Palio de Sombrio).
- IndexNow: HTTP 200, 2 URLs enviadas (Palio Januária e ônibus BR-101).
- Instagram SOMENTE @portallivresom (conta maior/principal; menor @portal.livresom só emergência, nada na Alpha): carrossel 3 cards -limpo + story prontos em instagram/edicao-0900-20261229/, mas o post-feed retornou 429 Daily Limit — fila guardada sem regerar, publicar na próxima janela conferindo duplicidade antes, sem gerar novo carrossel/reel nas horas seguintes até liberar. Comentário fixado exato da home pendente para quando publicar (conector não cria nem fixa comentário). Registro em instagram/rotina-log.md.
- Coletor marcado: itens 950 e 955/957 PUBLICADOS com slug, 958 resolvido às 08h31, 959 conferido sem atualização, 960 com retorno antes das 18h.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged_log,
         "instagram/rotina-log.md": (BASE/"instagram/rotina-log.md").read_bytes(),
         "push-log-edicao-0900-20261229.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "09h 29/12/2026: log da edicao, conferencia ao vivo, IndexNow e Instagram em fila por 429",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
