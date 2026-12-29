import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUGS = ["sombrio-fiat-palio-vermelho-furtado-januaria-madrugada-terca-29-dezembro",
         "ararangua-onibus-lise-turismo-pega-fogo-br-101-33-ocupantes-ilesos"]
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
assert sorted(novos) == sorted(SLUGS) and alterados == [], (novos, alterados)
assert local[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-29 09:00 (Brasília) — Edição horária das 09h: Palio furtado na Januária (Sombrio) e ônibus incendiado na BR-101 (Araranguá) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12, economia de tokens). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps, index.html e AGENTS.md idênticos aos remotos por hash de blob; catálogo 613, Alpha fixada em 1º; sem restaurar local velho, sem force push). Itens do coletor executados: 950 e 955/957, com retorno marcado para esta edição; 958 já resolvido às 08h31 pelo material do Maikon (Pomar Cooperja); 959 conferido sem atualização (local e horário do Réveillon de Passo de Torres já constam na matéria passo-torres-reveillon-industria-nacional); 960 segue com retorno antes das 18h (divergência Terceira Avenida × Beira-Mar a confirmar com a Prefeitura).
- Matéria NOVA de Segurança noticias/{SLUGS[0]}.html (Sombrio, primeiro no feed depois da Alpha fixada): Fiat Palio vermelho de placas IJY0G59 furtado na Januária na madrugada desta terça (29), por volta das 00h14, segundo o Portal C1; sem confirmação oficial PM/Polícia Civil localizada até a manhã, fato atribuído ao veículo, serviço 190 e retorno registrado para atualizar a mesma URL. Cards premium veículo/local/serviço, capa foto-realista ilustrativa inédita conferida visualmente (carro da imagem não é o furtado, dito na legenda) + OG 1200x630. Áudio sino 3s + narração 1.15x voz Polícia avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 46,6s, player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fonte SOMBRIO2026-01 no bloco final, sem link de saída no corpo.
- Matéria NOVA de Trânsito noticias/{SLUGS[1]}.html (Araranguá): ônibus da Lise Turismo com 33 ocupantes pegou fogo na noite de segunda (28) na marginal da BR-101, na Sanga da Toca, todos ilesos segundo o 2Linhas; destino Rivera/Uruguai pelo Diário do Transporte e Vitrine do Sul. DIVERGÊNCIA nomeada: horário por volta das 20h nos veículos da noite de segunda × 20h29 no 2Linhas; causa sem confirmação oficial (falha nos freios só hipótese preliminar), sem nota oficial de Bombeiros/PRF/empresa localizada até a manhã, retorno registrado. Cards premium local/ocupantes/combate/serviço, capa foto-realista ilustrativa inédita conferida visualmente (não é o incêndio de Araranguá, dito na legenda) + OG 1200x630. Áudio sino 3s + narração 1.15x voz Trânsito avocado_v2:melody conferida no retorno do TTS, 61,7s, player compacto via meta portal:audio exatamente 1, travas zeradas, Fontes ARARANGUA2026-04/05 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps e listas municipais de Sombrio e Araranguá pelo gerador oficial, home-audio atualizado, catálogo 615 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.901 páginas), editorial_municipal PASS (615 registros, 0 regressões), verify_portal PASS, fonte_curta validar (510 links, 0 erros), auditoria-portal saída zero (capas repetidas 0; filtro municipal quebrado 22 pré-existente, sem aumento; últimas 20: Sombrio+Gaivota 40%, Criciúma 5%, demais 55%). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, Instagram SOMENTE @portallivresom (conta maior; menor só emergência), sem Reel nesta rotina, sem gastos. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/sombrio.html", "cidades/ararangua.html",
          "edicao-0900-20261229.py",
          f"noticias/{SLUGS[0]}.html", f"noticias/{SLUGS[1]}.html",
          "images/sombrio-palio-vermelho-januaria-20261229-limpo.webp",
          "images/sombrio-palio-vermelho-januaria-20261229-og-limpo.jpg",
          "images/ararangua-onibus-incendio-br-101-sanga-toca-20261229-limpo.webp",
          "images/ararangua-onibus-incendio-br-101-sanga-toca-20261229-og-limpo.jpg",
          f"audios/{SLUGS[0]}.mp3", f"audios/{SLUGS[1]}.mp3",
          "instagram/edicao-0900-20261229/gerar-cards.py",
          "instagram/edicao-0900-20261229/legenda.txt",
          "instagram/edicao-0900-20261229/card-01-capa-limpo.jpg",
          "instagram/edicao-0900-20261229/card-02-limpo.jpg",
          "instagram/edicao-0900-20261229/card-03-limpo.jpg",
          "instagram/edicao-0900-20261229/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-0900-20261229.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "09h 29/12/2026: Palio furtado na Januaria em Sombrio e onibus incendiado na BR-101 em Ararangua",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
