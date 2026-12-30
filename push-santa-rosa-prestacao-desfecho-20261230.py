import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/santa-rosa-prestacao-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro"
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
assert novos == [] and alterados == [SLUG], (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 16:14 (Brasília) — Material do Maikon: desfecho prestação de contas Santa Rosa do Sul (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 16:14 de 30/12 (Prefeitura de Santa Rosa do Sul) com 4 fotos; matéria ATUALIZADA na mesma URL noticias/{SLUG}.html, sem duplicar.
- Desfecho de terça-feira (29): cerca de R$ 40 milhões em investimentos em 2026, prestação conduzida pelo prefeito Almides Roberg Silva da Rosa com secretários, autoridades, servidores e comunidade; ordens do Estrada Boa Rural para pavimentar 8,17 km entre Vila Bitencourt, Lageado e Peroba, aproximadamente R$ 7 milhões metade Governo de SC e metade município; perspectivas 2027 de cerca de R$ 19,5 milhões com Estrada Boa, calçadas, ciclovia, lagoa, cancha de laço, eficiência energética, iluminação pública e Defesa Civil. Cards premium separados e histórico preservado.
- Capa nova foto real do prefeito inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630, galeria com apresentação, assinatura e equipe, crédito Prefeitura de Santa Rosa do Sul/divulgação. Áudio novo só do fato novo -v3 (sino 3s + narração 1.15x, voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 56,7s, mean -21,7/max -2,5 dB), player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte SANTAROSA2026-04 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Santa Rosa do Sul pelo gerador oficial atualizados, catálogo {len(staged)} com Alpha fixada em 1º e matéria atualizada logo depois. Validações saída zero antes do push: portal_identity --check PASS (1.958 páginas), editorial_municipal PASS (652 registros, 0 regressões), verify_portal PASS, fonte_curta validar (620 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom marcando @prefeiturasantarosadosul, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (BASE / f).read_bytes()
for f in ["santa-rosa-prestacao-desfecho-20261230.py",
          f"noticias/{SLUG}.html",
          "cidades/santa-rosa-do-sul.html",
          "images/santa-rosa-prestacao-contas-prefeito-20261230-limpo.webp",
          "images/santa-rosa-prestacao-contas-prefeito-20261230-og-limpo.jpg",
          "images/santa-rosa-prestacao-contas-apresentacao-20261230-limpo.webp",
          "images/santa-rosa-prestacao-contas-assinatura-20261230-limpo.webp",
          "images/santa-rosa-prestacao-contas-equipe-20261230-limpo.webp",
          f"audios/{SLUG}-v3.mp3",
          "instagram/santa-rosa-prestacao-20261230/gerar-cards.py",
          "instagram/santa-rosa-prestacao-20261230/legenda.txt",
          "instagram/santa-rosa-prestacao-20261230/card-01-capa-limpo.jpg",
          "instagram/santa-rosa-prestacao-20261230/card-02-limpo.jpg",
          "instagram/santa-rosa-prestacao-20261230/card-03-limpo.jpg",
          "instagram/santa-rosa-prestacao-20261230/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-santa-rosa-prestacao-desfecho-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "16:14 30/12/2026: Santa Rosa do Sul prestacao contas desfecho 40 milhoes Estrada Boa",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
pass
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
