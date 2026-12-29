import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "timbe-do-sul-verao-natureza-cachoeiras-canions-turismo-ferias"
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
assert novos == [SLUG] and alterados == [], (novos, alterados)
assert local[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-29 09:23 (Brasília) — Material do Maikon: verão em Timbé do Sul, natureza e turismo nas férias (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar, depois de Bombeiros Nova Veneza e Sombrio 73 anos já publicados (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps, index.html e AGENTS.md idênticos aos remotos por hash de blob; catálogo {len(remote)}, Alpha fixada em 1º; sem restaurar local velho, sem force push). Material enviado pelo Maikon às 09:23, release da Assessoria de Comunicação da Prefeitura de Timbé do Sul com 8 fotos.
- Matéria NOVA de Turismo noticias/{SLUG}.html (Timbé do Sul), da redação do Portal: verão como convite para viver a natureza — Balneário Poço do Caixão, Cascata do Padre, Poço do Violão, Cachoeira da Cortina, Cânion Rio Fortuna e corredeiras; trilhas do Cânion Rio Fortuna e do Portal do Palmiro e paleotocas; asa-delta, balão, rapel, escalada, trekking e banhos de cachoeira com condutores capacitados; hospedagem crescente (cabanas, pousadas, hostel, camping); BR-285/Serra da Rocinha pavimentada; Portal do Turismo turismo.timbedosul.sc.gov.br, @euamotimbe e Secretaria Municipal de Turismo, Esporte e Cultura no (48) 99180-1605.
- Cards premium atrativo/contato separados, capa foto real da cachoeira inteira com blur timbrada com a logo do Portal (-limpo, conferida visualmente) + OG 1200x630, galeria com as outras 7 fotos reais timbradas inteiras com blur (poço cristalino, voo, paleotoca, cânion/trilha, camping à noite, rio verde, mirante de bike), crédito Prefeitura de Timbé do Sul/divulgação. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 79,0s, player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fonte TIMBE2026-02 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps e lista municipal de Timbé do Sul pelo gerador oficial, home-audio atualizado, catálogo {len(local)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.907 páginas), editorial_municipal PASS ({len(local)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (519 links, 0 erros). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom (conta maior; menor só emergência), sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/timbe-do-sul.html",
          "timbe-verao-turismo-20261229.py",
          "sync-check-timbe-verao-20261229.py",
          f"noticias/{SLUG}.html",
          "images/timbe-do-sul-verao-cachoeira-turismo-20261229-limpo.webp",
          "images/timbe-do-sul-verao-cachoeira-turismo-20261229-og-limpo.jpg",
          "images/timbe-do-sul-verao-poco-cristalino-20261229-limpo.webp",
          "images/timbe-do-sul-verao-voo-aventura-20261229-limpo.webp",
          "images/timbe-do-sul-verao-paleotoca-20261229-limpo.webp",
          "images/timbe-do-sul-verao-canion-trilha-20261229-limpo.webp",
          "images/timbe-do-sul-verao-camping-noite-20261229-limpo.webp",
          "images/timbe-do-sul-verao-rio-verde-20261229-limpo.webp",
          "images/timbe-do-sul-verao-mirante-bike-20261229-limpo.webp",
          f"audios/{SLUG}.mp3",
          "instagram/timbe-verao-20261229/gerar-cards.py",
          "instagram/timbe-verao-20261229/legenda.txt",
          "instagram/timbe-verao-20261229/card-01-capa-limpo.jpg",
          "instagram/timbe-verao-20261229/card-02-limpo.jpg",
          "instagram/timbe-verao-20261229/card-03-limpo.jpg",
          "instagram/timbe-verao-20261229/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-timbe-verao-20261229.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "09:23 29/12/2026: Verao em Timbe do Sul, cachoeiras canions e turismo nas ferias",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
