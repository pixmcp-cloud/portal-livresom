import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "turvo-8124-faltas-consultas-saude-2026-como-desmarcar"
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
remote = json.loads(fetch("noticias.json", head))
local = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "local", len(local), "novos", novos, "alterados", alterados)
assert novos == [] and alterados == [SLUG], (novos, alterados)
assert local[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 16:15 (Brasília) — Material do Maikon: Turvo fecha 2026 com 10.457 faltas em consultas (atualização na mesma URL) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; catálogo 601, Alpha fixada em 1º; sem restaurar local velho, sem force push). Release da Prefeitura/Secretaria de Saúde de Turvo enviado pelo Maikon às 16:15, com foto real do CEMISS Frei José Milanez.
- DUPLICIDADE EVITADA: a matéria já estava no ar desde as 10h de hoje (noticias/{SLUG}.html) com 8.124 faltas (5.441 clínico geral + 2.683 odontológicas, especialistas citados à parte). Atualizada na MESMA URL com o total fechado do release: 10.457 faltas em 2026 (5.441 clínico geral, 2.683 odontológicas, 2.333 especialistas), bloco "Atualização — 28/12/2026, às 16h15", título/subtítulo/resumo novos, orientação de avisar por telefone a unidade onde a consulta foi marcada e recado para 2027 ("agendou, compareça; sua falta faz falta para alguém"), mantido o contexto do balanço da rede (55.814 consultas, 5.923 odontológicas, 74.837 exames, 480 telemedicina). Slug, data/hora originais e posição no feed preservados; dateModified 16h15.
- Cards premium números separados (total, clínico geral, odontológicas, especialistas, como avisar, recado 2027), capa foto real do CEMISS/Secretaria de Saúde timbrada com a logo do Portal (-limpo, inteira com blur, conferida visualmente) + OG 1200×630, crédito Prefeitura de Turvo/divulgação. Áudio novo -v2.mp3 só com o fato atualizado (sino 3s + 1.15x, voz Saúde avocado_v2:qvd_03311 conferida no retorno do TTS, 74,6s), player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fonte TURVO2026-06 somada ao bloco final, sem link de saída no corpo. Matéria da redação do Portal (assinatura Maikon Cristian).
- feed.xml regenerado (50), sitemap-news e lista municipal de Turvo pelo gerador oficial, home-audio atualizado, catálogo 601 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.882 páginas), editorial_municipal PASS (601 registros, 0 regressões), verify_portal PASS, fonte_curta validar (472 links, 0 erros). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap-news.xml", "cidades/turvo.html",
          "turvo-faltas-20261228.py", "sync-check-turvo-faltas-20261228.py",
          f"noticias/{SLUG}.html",
          "images/turvo-cemiss-secretaria-saude-faltas-consultas-20261228-limpo.webp",
          "images/turvo-cemiss-secretaria-saude-faltas-consultas-20261228-og-limpo.jpg",
          f"audios/{SLUG}-v2.mp3",
          "instagram/turvo-faltas-20261228/gerar-cards.py",
          "instagram/turvo-faltas-20261228/legenda.txt",
          "instagram/turvo-faltas-20261228/card-01-capa-limpo.jpg",
          "instagram/turvo-faltas-20261228/card-02-limpo.jpg",
          "instagram/turvo-faltas-20261228/card-03-limpo.jpg",
          "instagram/turvo-faltas-20261228/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-turvo-faltas-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "16:15 28/12/2026: Turvo 10.457 faltas em consultas (atualizacao mesma URL)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
