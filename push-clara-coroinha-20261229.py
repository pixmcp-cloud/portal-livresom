import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/clara-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "forquilhinha-clara-5-anos-deficiencia-visual-coroinha-diocese-criciuma-campanha-fraternidade-2027"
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
base_head = (STAGE / "HEAD.txt").read_text().strip()
assert head == base_head, f"main moveu {base_head} -> {head}; regerar staging"
remote = json.loads(fetch("noticias.json", head))
staged = json.loads((STAGE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in staged if d["slug"] not in rslugs]
alterados = [d["slug"] for d in staged if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "staged", len(staged), "novos", novos, "alterados", alterados)
assert novos == [SLUG] and alterados == [], (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-29 21:55 (Brasília) — Clara coroinha, Diocese de Criciúma (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Link da Diocese de Criciúma enviado pelo Maikon às 21:55; fonte integral lida; duplicidade conferida, nenhuma matéria da Clara no catálogo.
- Matéria NOVA de Comunidade noticias/{SLUG}.html (Forquilhinha, lista de Criciúma), da redação do Portal: Clara Rodrigues Monsani, 5 anos, com deficiência visual, formação de coroinhas da Paróquia Nossa Senhora da Saúde e envio ao serviço do altar em 27/12 com outras 25 crianças; primeira criança com deficiência visual na formação na Diocese de Criciúma, levantamento apura se é a primeira do Estado (informação do Maikon, sem cravar); formadoras Eliane e Daiana, padre Rafael Chaves Lima, Campanha da Fraternidade 2027 tema Fraternidade e o Cuidado das Crianças, lema Mt 18,5. Cards premium Clara/27-12/primeira/Fraternidade separados.
- Capa foto real da Clara inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630, crédito Diocese de Criciúma/divulgação. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 60,4s, mean -21,4/max -1,8 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte DIOCESE2026-01 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Criciúma pelo gerador oficial atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.934 páginas), editorial_municipal PASS (638 registros, 0 regressões), verify_portal PASS, fonte_curta validar (564 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (STAGE / f).read_bytes()
for f in ["clara-coroinha-diocese-criciuma-20261229.py",
          f"noticias/{SLUG}.html",
          "cidades/criciuma.html",
          "images/clara-coroinha-forquilhinha-20261229-limpo.webp",
          "images/clara-coroinha-forquilhinha-20261229-og-limpo.jpg",
          f"audios/{SLUG}.mp3",
          "instagram/clara-coroinha-20261229/gerar-cards.py",
          "instagram/clara-coroinha-20261229/legenda.txt",
          "instagram/clara-coroinha-20261229/card-01-capa-limpo.jpg",
          "instagram/clara-coroinha-20261229/card-02-limpo.jpg",
          "instagram/clara-coroinha-20261229/card-03-limpo.jpg",
          "instagram/clara-coroinha-20261229/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-clara-coroinha-20261229.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "21:55 29/12/2026: Clara 5 anos deficiencia visual coroinha Forquilhinha Diocese Criciuma",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    (BASE / f).write_bytes((STAGE / f).read_bytes())
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
