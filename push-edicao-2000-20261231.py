import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
NOVO = "celesc-regional-criciuma-576-unidades-sem-energia-balneario-gaivota-313-reveillon-31-dezembro-1954"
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
staged = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
sslugs = {d["slug"]: d for d in staged}
novos = [d["slug"] for d in staged if d["slug"] not in rslugs]
faltando = [s for s in rslugs if s not in sslugs]
alterados = [s for s in sslugs if s in rslugs and sslugs[s] != rslugs[s]]
print("remote", len(remote), "staged", len(staged), "novos", novos, "faltando", faltando, "alterados", alterados)
assert novos == [NOVO] and not faltando and not alterados, (novos, faltando, alterados)
assert staged[0] == remote[0]
# fontes: mesclar só a nossa entrada sobre o remoto (preserva Brasil e Mundo simultâneo)
remote_fontes = json.loads(fetch("fontes-links.json", head))
local_fontes = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
assert "CELESC2026-28" not in remote_fontes["links"]
remote_fontes["links"]["CELESC2026-28"] = local_fontes["links"]["CELESC2026-28"]
merged_fontes = (json.dumps(remote_fontes, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
# sitemap: mesclar nossa URL sobre o remoto
remote_sm = fetch("sitemap.xml", head).decode("utf-8")
u = f"https://portal.livresom.com/noticias/{NOVO}.html"
if u not in remote_sm:
    remote_sm = remote_sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-31</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
merged_sm = remote_sm.encode("utf-8")
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-31 20:00 (Brasília) — Edição das 20h: boletim Celesc das 19h54, 576 sem energia na Regional Criciúma e 313 em Balneário Gaivota (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Atualização recebida por e-mail da LIA às 19h59 de 31/12 (rotina editorial autorizada pelo Maikon), com dados do painel oficial Informa Celesc das 19h54 BRT conferidos às 19h57. Duplicidade conferida antes de publicar: última matéria Celesc no catálogo era a de 30/12 (35 unidades), nenhuma de 31/12. Base sincronizada com a main oficial antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemap-news, home-audio e cidades de Gaivota/Passo de Torres/Sombrio/Criciúma idênticos aos remotos por hash de blob; sitemap.xml e fontes-links.json divergiam só pelo trabalho simultâneo Brasil e Mundo das 20h, preservado na mesclagem do push; sem restaurar local velho, sem force push).
- Matéria NOVA de Serviço noticias/{NOVO}.html (Balneário Gaivota PRIORIDADE), logo depois da Alpha fixada: 576 unidades sem energia na Regional Criciúma às 19h54 da noite de Réveillon, todas em desligamentos acidentais e nenhuma programada — Balneário Gaivota 313 (Anita Garibaldi 151, Rio Novo 120, Estiva do Rodrigues 42), Passo de Torres 147 (São Francisco/Furacão 130, Estiva do Rodrigues 17), Criciúma 112 (Bosque do Repouso) e Sombrio 4 (Morro do Cipó); três municípios AMESC listados somam 464; área de concessão 25.884 sem energia (25.883 acidentais + 1 programada, 0,66% de 3.913.522); ontem à noite a regional tinha 35. Causa, previsão de retorno e situação de cooperativas não afirmados. Cards premium separados por município, validade explícita (retrato das 19h54, pode mudar). Capa card de utilidade inédito com os números (-limpo, conferida visualmente) + OG 1200x630. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 55,0s, mean -21,8/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte CELESC2026-28 só no final.
- feed.xml regenerado (50), sitemaps atualizados (news 48h, 32 entradas), home-audio e listas municipais de Gaivota, Passo de Torres, Sombrio e Criciúma pelo gerador oficial, catálogo {len(staged)} com Alpha fixada em 1º e matéria das 20h logo depois. Validações saída zero antes do push: portal_identity --check PASS, editorial_municipal PASS (0 regressões), verify_portal PASS, fonte_curta validar (688 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "sitemap-news.xml",
          "edicao-2000-20261231.py", "sync-check-edicao-2000-20261231.py",
          "cidades/gaivota.html", "cidades/passo-de-torres.html", "cidades/sombrio.html", "cidades/criciuma.html",
          f"noticias/{NOVO}.html",
          "images/energia-celesc-regional-criciuma-576-gaivota-313-20261231-1954-limpo.webp",
          "images/energia-celesc-regional-criciuma-576-gaivota-313-20261231-1954-og-limpo.jpg",
          f"audios/{NOVO}.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["fontes-links.json"] = merged_fontes
files["sitemap.xml"] = merged_sm
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-2000-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "20h 31/12/2026: boletim Celesc 19h54, 576 sem energia na Regional Criciuma, 313 em Balneario Gaivota",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_bytes()
if local_log.decode("utf-8") == remote_log:
    (BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
    print("log local sincronizado")
else:
    print("log local divergia (trabalho simultâneo); não sobrescrito")
print("OK push")
