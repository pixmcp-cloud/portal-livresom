import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "balneario-gaivota-ordens-servico-16-milhao-pavimentacao-lagoinha-jardim-ultramar-village-dunas"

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
assert len(local) == len(remote) + 1, (len(local), len(remote))
assert local[0] == remote[0] and local[1]["slug"] == SLUG
assert local[1]["autor"] == "Jorge Pimentel"
rem = {d["slug"]: d for d in remote}
for d in local[2:]:
    assert d == rem[d["slug"]], ("diverge fora do escopo", d["slug"])
print("catalogo reconciliado: +1 Gaivota ordens (Pimentel), resto igual")

remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 14:06 (Brasília) — Material do Maikon: Gaivota assina ordens de serviço de R$ 1,6 milhão (matéria do jornalista Jorge Pimentel) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de inserir (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; catálogo 598, Alpha fixada em 1º; sem restaurar local velho, sem force push). Release da Prefeitura enviado pelo Maikon às 14:06, com correção de autoria às 14:10: matéria do jornalista Jorge Pimentel (sem Luiz), foto redonda dele e marcação @jorg.pimentel na divulgação — não é redação.
- Matéria NOVA noticias/{SLUG}.html: quatro ordens de serviço de pavimentação assinadas na manhã de segunda (28) no gabinete do prefeito Everaldo dos Santos (Kekinha), com vice Jonatã Coelho, presidente da Câmara Jaison Leal Pereira, vereadores Dinei da Farmácia e Leonardo Dornelles, secretários, empresário Ramon Costamilan, associações AMUL/CCL de Lagoinha, empresas vencedoras e imprensa. Contratos: 57/2026 Jardim Ultramar, Rua J/Raul João Batista entre 4ª e 5ª Avenida, 421 m lajota sextavada, TSN Pré-Moldados, R$ 317.500,00, 6 meses; 59/2026 Lagoinha, Rua Palmeira, 903,50 m base de brita/meio-fio, Gaivasul, R$ 218.999,98, 3 meses; 60/2026 Lagoinha, Rua Pinto Gomes, 288 m, Gaivasul, R$ 77.999,98, 3 meses; 55/2026 Village Dunas, Avenida Emas, 382,10 m blocos sextavados, TSN, R$ 993.000,00, 8 meses. Total R$ 1.607.499,96 e 1.994,6 m. Balanço da cerimônia (120 km de pavimentação e 48 km de drenagem, segundo prefeito e vice) publicado atribuído, com a divergência nomeada: balanço de obras de 2026 da Prefeitura, também de 28/12, cita mais de 150 km pavimentados e drenados — números de materiais distintos da mesma Administração, sem somar nem cravar um só.
- Cards premium uma obra por card (valor, extensão, empresa e prazo), capa foto real do grupo no gabinete timbrada com a logo do Portal (-limpo, inteira com blur, conferida visualmente, 101 KB) + OG 1200×630, galeria das outras 4 fotos inteiras com blur timbradas, crédito Prefeitura de Balneário Gaivota/divulgação. Áudio sino 3s + narração 1.15x voz Serviço avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 76,7s, assinatura do jornalista Jorge Pimentel, player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fonte GAIVOTA2026-06 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50, 1ª entrada = ordens de serviço), sitemaps e lista municipal de Balneário Gaivota pelo gerador oficial, home-audio atualizado, catálogo 599 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.880 páginas), editorial_municipal PASS (599 registros, 0 regressões), verify_portal PASS, fonte_curta validar (465 links, 0 erros). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")

files = {}
for f in ["noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml", "home-audio.json",
          "fontes-links.json", "cidades/gaivota.html",
          "gaivota-ordens-servico-20261228.py", "sync-check-gaivota-ordens-20261228.py",
          "instagram/gaivota-ordens-20261228/gerar-cards.py",
          "instagram/gaivota-ordens-20261228/legenda.txt"]:
    files[f] = (BASE / f).read_bytes()
files[f"noticias/{SLUG}.html"] = (BASE / f"noticias/{SLUG}.html").read_bytes()
for img in ["balneario-gaivota-ordens-servico-grupo-gabinete-20261228-limpo.webp",
            "balneario-gaivota-ordens-servico-grupo-gabinete-20261228-og-limpo.jpg",
            "balneario-gaivota-ordens-servico-prefeito-documento-20261228-limpo.webp",
            "balneario-gaivota-ordens-servico-assinatura-20261228-limpo.webp",
            "balneario-gaivota-ordens-servico-grupo-documentos-20261228-limpo.webp",
            "balneario-gaivota-ordens-servico-assinatura-gabinete-20261228-limpo.webp"]:
    files[f"images/{img}"] = (BASE / "images" / img).read_bytes()
files[f"audios/{SLUG}.mp3"] = (BASE / "audios" / f"{SLUG}.mp3").read_bytes()
for card in ["card-01-capa-limpo.jpg", "card-02-limpo.jpg", "card-03-limpo.jpg", "story-limpo.jpg"]:
    files[f"instagram/gaivota-ordens-20261228/{card}"] = (BASE / "instagram/gaivota-ordens-20261228" / card).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-gaivota-ordens-20261228.py"] = Path(__file__).read_bytes()

st, commit_info = req("GET", f"{API}/git/commits/{head}"); tree_sha = commit_info["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, newtree = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "14:06 28/12/2026: Gaivota ordens de servico R$ 1,6 milhao (jornalista Jorge Pimentel)",
    "tree": newtree["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
