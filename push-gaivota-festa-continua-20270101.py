import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/gaivota-festa-continua-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "balneario-gaivota-festa-continua-sexta-1-janeiro-21h-primeira-dama-hugo-oliveira-terceira-avenida"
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
staged = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in staged if d["slug"] not in rslugs]
alterados = [d["slug"] for d in staged if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "staged", len(staged), "novos", novos, "alterados", alterados)
assert novos == [SLUG] and alterados == [], (novos, alterados)
assert staged[0] == remote[0] and staged[1]["slug"] == SLUG
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2027-01-01 13:32 (Brasília) — Material do Maikon: festa continua em Balneário Gaivota com Primeira Dama e Hugo Oliveira (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)} -> {len(staged)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 13:32 de 01/01 (texto da Prefeitura/Secretaria de Turismo + 2 cartazes oficiais do Verão Balneário Gaivota); matéria nova da redação em noticias/{SLUG}.html, duplicidade conferida.
- Fato completo: festa continua nesta sexta-feira, 1º de janeiro de 2027, a partir das 21h, no palco da Terceira Avenida ao lado da Praça de Alimentação, com Banda Primeira Dama e Hugo Oliveira, convite da Administração Municipal por meio da Secretaria de Turismo. Cards premium de serviço separados (data/hora, atrações, local, realização).
- Capa cartaz oficial inteiro com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630, galeria com o cartaz vertical, crédito Prefeitura de Balneário Gaivota/divulgação. Áudio sino 3s + narração 1.15x voz Stalwart Gong (avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 42,8s, mean -20,6/max -2,5 dB), player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte GAIVOTA2026-19 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Balneário Gaivota pelo gerador oficial atualizados. Validações saída zero antes do push: portal_identity --check PASS (1.998 páginas), editorial_municipal PASS (672 registros, 0 regressões, verify_portal PASS), fonte_curta validar (706 links, 0 erros). Sem mudança layout/identidade/feed visual, nada na Telemensagem Alpha nem na conta menor, sem gastos. Instagram SOMENTE @portallivresom maior: carrossel 2 cards + story com link prontos em instagram/gaivota-festa-continua-20270101/ marcando @prefeiturabalneariogaivota; publicação e comentário fixado exato registrados a seguir conforme retorno do conector. Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (BASE / f).read_bytes()
for f in ["gaivota-festa-continua-primeira-dama-20270101.py",
          f"noticias/{SLUG}.html",
          "cidades/gaivota.html",
          "images/balneario-gaivota-verao-1-janeiro-primeira-dama-hugo-oliveira-cartaz-20270101-limpo.webp",
          "images/balneario-gaivota-verao-1-janeiro-primeira-dama-hugo-oliveira-cartaz-vertical-20270101-limpo.webp",
          "images/balneario-gaivota-verao-1-janeiro-primeira-dama-hugo-oliveira-cartaz-20270101-og-limpo.jpg",
          f"audios/{SLUG}.mp3",
          "instagram/gaivota-festa-continua-20270101/legenda.txt",
          "instagram/gaivota-festa-continua-20270101/card-01-capa-limpo.jpg",
          "instagram/gaivota-festa-continua-20270101/card-02-limpo.jpg",
          "instagram/gaivota-festa-continua-20270101/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-gaivota-festa-continua-20270101.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "13:32 01/01/2027: festa continua Gaivota Primeira Dama e Hugo Oliveira 21h",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
