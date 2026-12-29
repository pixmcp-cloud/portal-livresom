import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/turvo-convenio-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "turvo-prefeitura-convenio-15-milhao-sete-entidades-2027"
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
marker = "## 2026-12-29 17:39 (Brasília) — Material do Maikon: Turvo, convênio entidades 2027 (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 17:39 com texto e 5 fotos; duplicidade conferida, nenhuma matéria do convênio no catálogo.
- Matéria NOVA de Política noticias/{SLUG}.html (Turvo), da redação do Portal: Prefeitura assina convênio de R$ 1.510.214,10 em 2027 para sete entidades — Hospital São Sebastião, APAE, AMPARA, SOS 4 Patas, Associação Vida Nova, Associação dos Trabalhadores do Centro de Triagem de Lixo e Epagri; assinatura em 22/12 na sala de reuniões da Prefeitura; saúde, assistência social, inclusão, proteção animal, meio ambiente e agricultura. Cards premium valor/saúde-inclusão/social-ambiente-agro/assinatura separados.
- Capa grupo real inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630 + galeria assinatura Epagri, assinatura APAE, reunião e mesa, crédito Prefeitura de Turvo/divulgação. Áudio sino 3s + narração 1.15x voz Política avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k conferida no retorno do TTS, 63,4s, siglas lidas como letras, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte TURVO2026-07 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Turvo pelo gerador oficial atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.927 páginas), editorial_municipal PASS (635 registros, 0 regressões), verify_portal PASS, fonte_curta validar (545 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom marcando @prefeituradeturvo.sc, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (STAGE / f).read_bytes()
for f in ["turvo-convenio-entidades-20261229.py",
          f"noticias/{SLUG}.html",
          "cidades/turvo.html",
          "images/turvo-convenio-entidades-grupo-20261229-limpo.webp",
          "images/turvo-convenio-entidades-grupo-20261229-og-limpo.jpg",
          "images/turvo-convenio-entidades-assinatura-epagri-20261229-limpo.webp",
          "images/turvo-convenio-entidades-assinatura-apae-20261229-limpo.webp",
          "images/turvo-convenio-entidades-reuniao-20261229-limpo.webp",
          "images/turvo-convenio-entidades-mesa-20261229-limpo.webp",
          f"audios/{SLUG}.mp3",
          "instagram/turvo-convenio-20261229/gerar-cards.py",
          "instagram/turvo-convenio-20261229/legenda.txt",
          "instagram/turvo-convenio-20261229/card-01-capa-limpo.jpg",
          "instagram/turvo-convenio-20261229/card-02-limpo.jpg",
          "instagram/turvo-convenio-20261229/card-03-limpo.jpg",
          "instagram/turvo-convenio-20261229/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-turvo-convenio-20261229.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "17:39 29/12/2026: Turvo convenio R$ 1,5 milhao sete entidades 2027",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    (BASE / f).write_bytes((STAGE / f).read_bytes())
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
