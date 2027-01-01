import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/edicao-1600-20270101-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "balneario-arroio-silva-ii-torneio-arremesso-tarrafa-31-janeiro-inscricoes-abertas"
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
marker = "## 2027-01-01 16:00 (Brasília) — Edição das 16h: II Torneio de Arremesso de Tarrafa no Arroio do Silva (item 1105 do coletor, Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição horária executando o coletor das 15:21, sem revarrer (decisão 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)} -> {len(staged)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Item 1105 conferido na fonte primária: Prefeitura de Balneário Arroio do Silva anunciou inscrições abertas em 01/01 às 15h; calendário oficial de verão confirma II Torneio de Arremesso de Tarrafa domingo 31/01/2027 às 9h na Orla Central. Custo/gratuidade não informado pela fonte, omitido. Matéria nova em noticias/{SLUG}.html, duplicidade conferida (nenhuma matéria de tarrafa no catálogo). Itens 1106/1107/1109 seguem apurar sem confirmação primária; 1108 aguarda confirmação da Prefeitura de Torres; sem urgência indispensável nesta hora.
- Serviço completo em cards premium separados: domingo 31/01 às 9h, Orla Central, inscrições já abertas com regulamento no site da Prefeitura, informações (48) 99637-0097. Capa foto-realista inédita timbrada logo Portal (-limpo, 93 KB, conferida visualmente: pescador arremessando tarrafa na orla) + OG 1200x630, legenda Imagem ilustrativa. Áudio sino 3s + narração 1.15x voz Esporte Bantering Waterfall (avocado_v2:vdc_13210_pt_br conferida no retorno do TTS, 44,5s, mean -20,9/max -1,5 dB), player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte ARROIO2026-02 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50, primeira entrada = matéria das 16h), sitemaps (sitemap-news podado fora das 48h), home-audio e lista municipal de Balneário Arroio do Silva pelo gerador oficial atualizados. Validações saída zero antes do push: portal_identity --check PASS (1.999 páginas), editorial_municipal PASS (673 registros, 0 regressões), verify_portal PASS (673/677), auditoria-portal capas repetidas 0 e últimas 20 Sombrio+Gaivota 55%. Sem mudança layout/identidade/feed visual, nada na Telemensagem Alpha nem na conta menor, sem gastos, sem Reel nesta rotina. Instagram SOMENTE @portallivresom maior: carrossel 2 cards + story prontos em instagram/edicao-1600-20270101/ marcando @prefeituradoarroio; publicação registrada a seguir conforme retorno do conector (429 = fila sem regerar). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (BASE / f).read_bytes()
for f in ["edicao-1600-20270101.py",
          f"noticias/{SLUG}.html",
          "cidades/arroio-do-silva.html",
          "images/balneario-arroio-silva-torneio-arremesso-tarrafa-20270101-limpo.webp",
          "images/balneario-arroio-silva-torneio-arremesso-tarrafa-20270101-og-limpo.jpg",
          f"audios/{SLUG}.mp3",
          "instagram/edicao-1600-20270101/legenda.txt",
          "instagram/edicao-1600-20270101/card-01-capa-limpo.jpg",
          "instagram/edicao-1600-20270101/card-02-limpo.jpg",
          "instagram/edicao-1600-20270101/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1600-20270101.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "16h 01/01/2027: II Torneio de Arremesso de Tarrafa Arroio do Silva 31/01 (item 1105)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
