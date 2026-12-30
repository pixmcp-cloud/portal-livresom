import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/espumantes-goethe-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "sul-sc-espumantes-goethe-denominacao-origem-vindima-janeiro"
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
marker = "## 2026-12-30 13:47 (Brasília) — Material do Maikon: espumantes Goethe reformulado sem jabá (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 13:47 de 30/12 (release ProGoethe, Janine Limas) com ordem expressa de reformular para não ser jabá; duplicidade conferida, nenhuma matéria de espumantes Goethe no catálogo.
- Matéria NOVA de Economia noticias/{SLUG}.html (Sul de Santa Catarina), da redação do Portal, reescrita jornalística sem linguagem promocional/venda: primeira Denominação de Origem de vinhos de SC (2025), Indicação Geográfica desde 2012, banca de dezembro com 15 rótulos aprovados e espumantes como maioria; escala de açúcar Nature até 3, Extra Brut 3-8, Brut 8-15, Sec 15-20, Demi-sec 20-60, Doce acima de 60 g/l explicada pela sommelière Luiza Mazon, percepção de doçura ligada à acidez; harmonizações e temperatura 6-8 °C do enólogo Matheus Damian; XIX Vindima Goethe de 8 a 31 de janeiro com oito vinícolas. Cards premium separados.
- Capa foto real da taça inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630, galeria com taça/garrafa, selo DO e uva na parreira, crédito ProGoethe/divulgação. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 73,7s, mean -21,2/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte GOETHE2026-01 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps e home-audio atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.952 páginas), editorial_municipal PASS (647 registros, 0 regressões), verify_portal PASS, fonte_curta validar (610 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (BASE / f).read_bytes()
for f in ["espumantes-goethe-20261230.py",
          f"noticias/{SLUG}.html",
          "images/espumantes-goethe-taca-borbulhas-20261230-limpo.webp",
          "images/espumantes-goethe-taca-borbulhas-20261230-og-limpo.jpg",
          "images/espumantes-goethe-taca-garrafa-20261230-limpo.webp",
          "images/espumantes-goethe-selo-do-20261230-limpo.webp",
          "images/espumantes-goethe-uva-parreira-20261230-limpo.webp",
          f"audios/{SLUG}.mp3",
          "instagram/espumantes-goethe-20261230/gerar-cards.py",
          "instagram/espumantes-goethe-20261230/legenda.txt",
          "instagram/espumantes-goethe-20261230/card-01-capa-limpo.jpg",
          "instagram/espumantes-goethe-20261230/card-02-limpo.jpg",
          "instagram/espumantes-goethe-20261230/card-03-limpo.jpg",
          "instagram/espumantes-goethe-20261230/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-espumantes-goethe-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "13:47 30/12/2026: espumantes Goethe reformulado sem jaba, DO e Vindima",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
pass
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
