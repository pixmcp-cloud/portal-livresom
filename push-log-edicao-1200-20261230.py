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
marker = "## 2026-12-30 12:07 (Brasília) — Edição das 12h: conferência ao vivo, IndexNow e Instagram em fila 429 (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Conferência ao vivo após deploy do commit 4dbc8da24eae: páginas do Réveillon da Gaivota e de Morro Grande HTTP 200 com bloco "Atualização — 30/12/2026 hr12:00" presente (Terceira Avenida/DJ/fogos sem estampidos e retorno em 4 de janeiro de 2027), meta portal:audio exatamente 1 em cada uma apontando para o MP3 -v2, sem player antigo e sem código cru; MP3s HTTP 200 audio/mpeg com MD5 iguais aos locais; feed.xml 200 com primeira entrada = Verão Unesc 11:22 (sem matéria nova nesta edição, só atualizações nas mesmas URLs); noticias.json 200 com 646 registros, Alpha fixada em 1º e as duas atualizadas logo depois; home 200 sem alteração de identidade. IndexNow HTTP 200, 2 URLs enviadas (Réveillon Gaivota, Morro Grande).
- Instagram só @portallivresom maior em 429 Daily Limit (story da campanha de shows barrado na rodada das 12h, que já juntou e publicou a fila das 11h): sem gerar carrossel novo nesta edição, itens 1016/1017 em fila para a próxima janela juntar sem duplicar, marcando @prefeiturabalneariogaivota e @pref.morrogrande da lista oficial; conta menor sem post, nada na Telemensagem Alpha, sem Reel nesta rotina. Coletor marcado PUBLICADO nos itens 1016 e 1017.
"""
merged = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged, "push-log-edicao-1200-20261230.py": Path(__file__).read_bytes()}
rotina_remota = fetch("instagram/rotina-log.md", head).decode("utf-8")
linha = "- 2026-12-30 12h edição horária: Réveillon da Gaivota atualizado (Terceira Avenida, DJ 21h, fogos sem estampidos) e Morro Grande atualizado (reabre segunda 4/1) publicados no site (commit 4dbc8da, conferidos ao vivo, IndexNow 200); Instagram sem carrossel novo — @portallivresom em 429 Daily Limit (story da campanha de shows barrado na rodada das 12h, que já publicou a fila das 11h), itens em fila guardada sem gerar para a próxima janela juntar sem duplicar (marcar @prefeiturabalneariogaivota e @pref.morrogrande da lista oficial), só na conta maior; menor só emergência, nada na Telemensagem Alpha, sem Reel nesta rotina."
if linha not in rotina_remota:
    files["instagram/rotina-log.md"] = (rotina_remota.rstrip("\n") + "\n" + linha + "\n").encode("utf-8")
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}); print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log edicao 12h 30/12/2026: conferencia ao vivo, IndexNow 200 e Instagram em fila 429", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
