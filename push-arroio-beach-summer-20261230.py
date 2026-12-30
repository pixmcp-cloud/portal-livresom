import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/beach-summer-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "balneario-arroio-silva-8-beach-summer-carros-antigos-domingo-3-janeiro-praca-central"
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
marker = "## 2026-12-30 15:10 (Brasília) — Material do Maikon: 8º Beach Summer Arroio do Silva (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 15:10 de 30/12 (Prefeitura de Balneário Arroio do Silva) com foto; duplicidade conferida — Beach Summer só citado na programação de verão, sem matéria dedicada.
- Matéria NOVA de Turismo noticias/{SLUG}.html (Balneário Arroio do Silva), da redação do Portal: 8º Beach Summer, Encontro de Carros Antigos, domingo 03/01/2027 (dia conferido no calendário), Praça Central, 9h às 16h, visitação aberta, atrações musicais, expositores com 1 kg de alimento não perecível por carro em ação solidária. Cards premium separados.
- Capa foto real dos carros antigos inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630, crédito Prefeitura de Balneário Arroio do Silva/divulgação. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 33,8s, mean -21,3/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte ARROIOBEACH2026-01 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Arroio do Silva pelo gerador oficial atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.956 páginas), editorial_municipal PASS (651 registros, 0 regressões), verify_portal PASS, fonte_curta validar (616 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom marcando @prefeituradoarroio, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (BASE / f).read_bytes()
for f in ["arroio-beach-summer-20261230.py",
          f"noticias/{SLUG}.html",
          "cidades/arroio-do-silva.html",
          "images/arroio-beach-summer-carros-antigos-20261230-limpo.webp",
          "images/arroio-beach-summer-carros-antigos-20261230-og-limpo.jpg",
          f"audios/{SLUG}.mp3",
          "instagram/arroio-beach-summer-20261230/gerar-cards.py",
          "instagram/arroio-beach-summer-20261230/legenda.txt",
          "instagram/arroio-beach-summer-20261230/card-01-capa-limpo.jpg",
          "instagram/arroio-beach-summer-20261230/card-02-limpo.jpg",
          "instagram/arroio-beach-summer-20261230/card-03-limpo.jpg",
          "instagram/arroio-beach-summer-20261230/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-arroio-beach-summer-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "15:10 30/12/2026: Arroio do Silva 8o Beach Summer carros antigos domingo 3 janeiro",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
pass
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
