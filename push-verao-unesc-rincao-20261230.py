import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/verao-unesc-rincao-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "balneario-rincao-verao-unesc-2027-esporte-lazer-2-31-janeiro"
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
marker = "## 2026-12-30 11:22 (Brasília) — Material do Maikon: Verão Unesc 2027 Balneário Rincão (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 11:22 de 30/12 com link da Agecom/Unesc e foto; fonte lida integral (publicada 30/12 às 11h); duplicidade conferida, nenhuma matéria do Verão Unesc 2027 no catálogo.
- Matéria NOVA de Turismo noticias/{SLUG}.html (Balneário Rincão, lista municipal de Criciúma), da redação do Portal: Verão Unesc 2027 de 2 a 31 de janeiro, sábados e domingos (datas conferidas no calendário), atividades esportivas, recreativas e de saúde para todas as idades; ritmos 10h–11h, funcional, vôlei de areia, beach tennis, futebol de areia, infláveis, camas elásticas, oficinas, Área Kids; falas da reitora em exercício Gisele Silveira Coelho Lopes e da secretária de Estado da Educação e reitora licenciada Luciane Bisognin Ceretta; Container Verão Unesc 16h–22h no Container Food Park, Centro, com Biblioteca de Verão, jogos de tabuleiro e auriculoterapia. Cards premium separados.
- Capa foto real da aula de ritmos inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630, crédito Unesc/Agecom/divulgação. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 65,5s, mean -21,5/max -2,0 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte UNESC2026-01 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Criciúma pelo gerador oficial atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.948 páginas), editorial_municipal PASS (646 registros, 0 regressões), verify_portal PASS, fonte_curta validar (599 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom marcando @unescoficial (perfil da Prefeitura de Balneário Rincão não confirmado na busca do conector, sem inventar @), sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (BASE / f).read_bytes()
for f in ["verao-unesc-rincao-20261230.py",
          f"noticias/{SLUG}.html",
          "cidades/criciuma.html",
          "images/balneario-rincao-verao-unesc-aula-ritmos-20261230-limpo.webp",
          "images/balneario-rincao-verao-unesc-aula-ritmos-20261230-og-limpo.jpg",
          f"audios/{SLUG}.mp3",
          "instagram/verao-unesc-rincao-20261230/gerar-cards.py",
          "instagram/verao-unesc-rincao-20261230/legenda.txt",
          "instagram/verao-unesc-rincao-20261230/card-01-capa-limpo.jpg",
          "instagram/verao-unesc-rincao-20261230/card-02-limpo.jpg",
          "instagram/verao-unesc-rincao-20261230/card-03-limpo.jpg",
          "instagram/verao-unesc-rincao-20261230/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-verao-unesc-rincao-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "11:22 30/12/2026: Verao Unesc 2027 Balneario Rincao 2 a 31 janeiro",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
pass
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
