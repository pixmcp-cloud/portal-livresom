import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/cersul-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "cersul-internet-sorteio-natal-boas-conexoes-20-premios-4-janeiro"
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
marker = "## 2026-12-29 14:00 (Brasília) — Material do Maikon: CERSUL Internet, sorteio Natal de Boas Conexões (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º; edição simultânea das 14h preservada, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 14:00 com texto e 3 fotos da CERSUL Internet; duplicidade conferida, nenhuma matéria do sorteio no catálogo.
- Matéria NOVA de Economia noticias/{SLUG}.html (Região), da redação do Portal: campanha Natal de Boas Conexões sorteia 20 prêmios (dez celulares, cinco cadeiras de praia, cinco coolers) entre clientes com faturas em dia em 2026, dia 4 de janeiro ao vivo no Instagram @cersul.internet; fala do gerente Vanio Piescth; ação Conexão de Boas-vindas para novos clientes com dez celulares em dezembro. Cards premium prêmios/participação/data separados.
- Capa fachada real da CERSUL inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630 + galeria atendimento e recepção, crédito CERSUL Internet/divulgação. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 48,9s, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte CERSUL2026-02 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps e home-audio atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.918 páginas), editorial_municipal PASS (0 regressões), fonte_curta validar (0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom marcando @cersul.internet, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (STAGE / f).read_bytes()
for f in ["cersul-sorteio-natal-boas-conexoes-20261229.py",
          f"noticias/{SLUG}.html",
          "images/cersul-internet-fachada-sorteio-20261229-limpo.webp",
          "images/cersul-internet-fachada-sorteio-20261229-og-limpo.jpg",
          "images/cersul-internet-atendimento-sorteio-20261229-limpo.webp",
          "images/cersul-internet-recepcao-sorteio-20261229-limpo.webp",
          f"audios/{SLUG}.mp3",
          "instagram/cersul-sorteio-20261229/gerar-cards.py",
          "instagram/cersul-sorteio-20261229/legenda.txt",
          "instagram/cersul-sorteio-20261229/card-01-capa-limpo.jpg",
          "instagram/cersul-sorteio-20261229/card-02-limpo.jpg",
          "instagram/cersul-sorteio-20261229/card-03-limpo.jpg",
          "instagram/cersul-sorteio-20261229/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-cersul-sorteio-20261229.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "14:00 29/12/2026: CERSUL Internet sorteio Natal de Boas Conexoes 20 premios",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
# sincroniza local com o que subiu
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    (BASE / f).write_bytes((STAGE / f).read_bytes())
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
