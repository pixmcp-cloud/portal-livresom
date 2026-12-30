import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/timbe-saude-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "timbe-do-sul-saude-balanco-dezembro-encerra-30-retorna-4-janeiro"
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
marker = "## 2026-12-30 16:14 (Brasília) — Material do Maikon: Saúde de Timbé do Sul encerra dezembro com balanço (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 16:14 de 30/12 (Assessoria de Comunicação da Prefeitura Municipal de Timbé do Sul), sem foto anexada; duplicidade conferida — matéria de 17/12 era do calendário de recesso, esta é o balanço de dezembro com retorno.
- Matéria NOVA de Saúde noticias/{SLUG}.html (Timbé do Sul), da redação do Portal: atividades de 2026 encerradas quarta-feira 30/12, retorno segunda-feira 04/01/2027; dezembro com 454 pacientes e acompanhantes transportados em 88 viagens, 88 odontológicos, 21 pediátricos, 344 fisioterapia, 29 nutricionais, 102 psicológicos, 237 doses de vacinas, Farmácia Municipal 1.342 pacientes e 2.150 receitas, 426 exames e consultas via CISAMREC e 178 faltas com pedido de aviso antecipado. Cards premium separados por serviço/número.
- Capa foto real oficial da equipe em frente à Secretaria Municipal de Saúde de Timbé do Sul (site timbedosul.sc.gov.br, foto de arquivo legendada) inteira com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630, crédito Prefeitura de Timbé do Sul/divulgação. Áudio sino 3s + narração 1.15x voz Saúde avocado_v2:qvd_03311 conferida no retorno do TTS, 84,1s, mean -23,3/max -2,5 dB, siglas lidas como letras, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte TIMBE2026-03 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Timbé do Sul pelo gerador oficial atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.958 páginas), editorial_municipal PASS (653 registros, 0 regressões), verify_portal PASS, fonte_curta validar (620 links, 0 erros). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom marcando @prefeituratimbedosul, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (BASE / f).read_bytes()
for f in ["timbe-saude-balanco-dezembro-20261230.py",
          f"noticias/{SLUG}.html",
          "cidades/timbe-do-sul.html",
          "images/timbe-do-sul-saude-secretaria-equipe-20261230-limpo.webp",
          "images/timbe-do-sul-saude-secretaria-equipe-20261230-og-limpo.jpg",
          f"audios/{SLUG}.mp3",
          "instagram/timbe-saude-balanco-20261230/gerar-cards.py",
          "instagram/timbe-saude-balanco-20261230/legenda.txt",
          "instagram/timbe-saude-balanco-20261230/fonte-oficial-prefeitura.jpg",
          "instagram/timbe-saude-balanco-20261230/card-01-capa-limpo.jpg",
          "instagram/timbe-saude-balanco-20261230/card-02-limpo.jpg",
          "instagram/timbe-saude-balanco-20261230/card-03-limpo.jpg",
          "instagram/timbe-saude-balanco-20261230/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-timbe-saude-balanco-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "16:14 30/12/2026: Saude Timbe do Sul balanco dezembro retorna 4 janeiro",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
