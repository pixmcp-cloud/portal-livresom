import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/maracaja-parque-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "maracaja-parque-ecologico-fecha-ano-novo-reabre-sabado-2-janeiro"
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
marker = "## 2026-12-29 17:15 (Brasília) — Material do Maikon: Parque Ecológico de Maracajá, Ano-Novo (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 17:15 com texto e 7 fotos; duplicidade conferida, nenhuma matéria do fechamento no catálogo. Datas conferidas: 31/12/2026 quinta, 01/01/2027 sexta, reabre sábado 02/01 e domingo 03/01/2027.
- Matéria NOVA de Turismo noticias/{SLUG}.html (Maracajá), da redação do Portal: Parque Ecológico fechado 31/12 e 01/01 pelo Ano-Novo, reabre 02 e 03/01 das 9h às 17h; trilhas, macacos, quiosques, churrasqueiras e parque infantil; falas do secretário Edinei Pedro Rocha e do prefeito Aníbal Brambila; terça a domingo 9h-17h, ingresso R$ 25, moradores R$ 12 com comprovante/título, até 5 anos grátis, dinheiro/Pix/cartões com acréscimo no cartão. Cards premium fechado/reabre/ingressos/pagamento separados.
- Capa aérea real inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630 + galeria tucano, torre, macacos, arara, ponte (marca Ativar Windows removida por crop) e filhote, crédito Prefeitura de Maracajá/divulgação. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 74,7s, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte MARACAJA2026-03 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Maracajá pelo gerador oficial atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.926 páginas), editorial_municipal PASS (634 registros, 0 regressões), fonte_curta validar (544 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom marcando @prefeiturademaracaja, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (STAGE / f).read_bytes()
for f in ["maracaja-parque-ecologico-ano-novo-20261229.py",
          f"noticias/{SLUG}.html",
          "cidades/maracaja.html",
          "images/maracaja-parque-ecologico-aerea-20261229-limpo.webp",
          "images/maracaja-parque-ecologico-aerea-20261229-og-limpo.jpg",
          "images/maracaja-parque-ecologico-tucano-20261229-limpo.webp",
          "images/maracaja-parque-ecologico-torre-20261229-limpo.webp",
          "images/maracaja-parque-ecologico-macacos-20261229-limpo.webp",
          "images/maracaja-parque-ecologico-arara-20261229-limpo.webp",
          "images/maracaja-parque-ecologico-ponte-20261229-limpo.webp",
          "images/maracaja-parque-ecologico-filhote-20261229-limpo.webp",
          f"audios/{SLUG}.mp3",
          "instagram/maracaja-parque-20261229/gerar-cards.py",
          "instagram/maracaja-parque-20261229/legenda.txt",
          "instagram/maracaja-parque-20261229/card-01-capa-limpo.jpg",
          "instagram/maracaja-parque-20261229/card-02-limpo.jpg",
          "instagram/maracaja-parque-20261229/card-03-limpo.jpg",
          "instagram/maracaja-parque-20261229/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-maracaja-parque-20261229.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "17:15 29/12/2026: Parque Ecologico Maracaja fecha Ano-Novo reabre sabado",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    (BASE / f).write_bytes((STAGE / f).read_bytes())
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
