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
marker = "## 2026-12-28 21:00 (Brasília) — Edição das 21h: conferência ao vivo, IndexNow e Instagram (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Commit da edição: 86ce1169abe345329f2e992bde3f8929d57f4f20 na main (sem force push). Conferência ao vivo com cache furado e user-agent mobile: as três páginas 200 com cards premium renderizando, player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas; capas 200 image/webp e MP3s 200 audio/mpeg com tamanhos e hash idênticos aos locais (Gaivota 843.885 bytes, Araranguá 609.837, clima -v5 538.989); noticias.json ao vivo com 609 registros, Alpha fixada em 1º, Gaivota 31 anos em 2º e Araranguá em 3º; feed.xml ao vivo com Gaivota 31 anos na 1ª entrada e Araranguá na 2ª.
- IndexNow: HTTP 200, 3 URLs enviadas (Gaivota 31 anos, Araranguá PM e tempo atualizado).
- Instagram SÓ @portallivresom (conta maior/principal; menor só emergência, nada na Alpha, sem Reel): carrossel 2 slides -limpo + story gerados uma vez em instagram/rodada-20261228-21h/ (legenda.txt com as três matérias, URLs, créditos e @prefeiturabalneariogaivota @pmscararangua19bpm; slide do clima pulado pela trava de capa repetida, alerta na legenda), duplicidade conferida no topo do perfil; conector retornou 429 Daily Limit Reached — carrossel e story em FILA pronta sem regerar, para a próxima janela juntar sem duplicar; comentário fixado da home pendente pelo app quando publicar. Coletor marcado: 939 e 940 PUBLICADO com slug, 941 ATUALIZADO na mesma URL, 942 segurado com retorno 30/12.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged_log,
         "instagram/rotina-log.md": (BASE / "instagram/rotina-log.md").read_bytes(),
         "push-log-2100-20261228.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Log edicao 21h 28/12/2026: conferencia ao vivo, IndexNow 200 e Instagram em fila 429",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
