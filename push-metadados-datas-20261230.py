import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "7297633e8cba2e63b2bd55b0ba730ea2972a8d77"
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
assert head == BASE_HEAD, f"main moveu {BASE_HEAD} -> {head}; ressincronizar antes de publicar"
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 21:06 (Brasília) — Metadados de atualização: Réveillon do Arroio e 31 anos da Gaivota (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Pedido do Maikon por e-mail às 21:03, a partir da auditoria técnica das 20:08 (LIA): só metadados, sem mexer nas matérias nem no layout. Base sincronizada com a main oficial {head[:12]} (arquivos locais idênticos aos remotos antes de editar, sem restaurar local velho, sem force push).
- Réveillon de Balneário Arroio do Silva (noticias/arroio-silva-reveillon-jonas-thiago.html, publicada em 10/12 12:00 e atualizada hoje às 10:43): dateModified corrigido de 10/12 para 2026-12-30T10:43:00-03:00 e article:modified_time acrescentado com o mesmo instante; datePublished original preservado. sitemap.xml lastmod de 2026-12-10 para 2026-12-30. Entrada removida do sitemap-news.xml: a publicação original (10/12) está fora da janela de 48h do Google News e a matéria não é nova.
- Aniversário da Gaivota (noticias/balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro.html, publicada em 28/12 06:00 e atualizada hoje às 10:17): dateModified corrigido de 30/12 06:00 para 2026-12-30T10:17:00-03:00 e article:modified_time acrescentado; datePublished e lastmod 2026-12-30 já estavam corretos.
- Causa raiz do sitemap de notícias: tools/editorial_freshness.py regenerava o sitemap-news.xml a cada validação usando a data do catálogo (que na matéria do Arroio é a da atualização), recolocando a matéria antiga como nova. Agora eligible/sitemap/check respeitam o datePublished original da página: matéria antiga atualizada não rejuvenesce, e matéria recente atualizada entra com a data original. Teste novo test_updated_old_article_does_not_rejuvenate em tools/test_editorial_freshness.py (5 testes OK). Na regeneração saíram também 2 entradas vencidas de 28/12 21:00 (balanço Gaivota e PM Araranguá), fora das 48h; sitemap-news.xml ficou com 49 URLs, sem duplicadas/futuras.
- Validações saída zero antes do push: editorial_update_dates PASS (89 matérias, 59 desvios históricos, 0 regressões), portal_identity --check PASS (1.968 páginas), editorial_municipal PASS (658 registros) e verify_portal PASS. Nenhuma mudança de texto, título, capa, catálogo, feed ou layout; nada na Telemensagem Alpha; sem gastos. Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias/arroio-silva-reveillon-jonas-thiago.html",
          "noticias/balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro.html",
          "sitemap.xml", "sitemap-news.xml",
          "tools/editorial_freshness.py", "tools/test_editorial_freshness.py"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-metadados-datas-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "21:06 30/12/2026: metadados de atualizacao Reveillon Arroio e 31 anos Gaivota",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
