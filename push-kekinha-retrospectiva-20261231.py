import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/kekinha-retrospectiva-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "balneario-gaivota-prefeito-kekinha-retrospectiva-2026-desafios-entregas-compromisso-2027"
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
marker = "## 2026-12-31 19:05 (Brasília) — Material do Maikon: prefeito Kekinha faz retrospectiva de 2026 e projeta 2027 (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo {len(remote)} -> {len(staged)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Material enviado pelo Maikon às 19:05 de 31/12 (texto da Prefeitura + vídeo oficial 105,4s, 432x768, prefeito dirigindo pela orla; Pergunta 01 Como foi 2026, Pergunta 02 O que Gaivota pode esperar em 2027) com ordem de marcar o prefeito; matéria nova da redação em noticias/{SLUG}.html, duplicidade conferida.
- Falas transcritas do vídeo e incorporadas: 2026 de desafios, superação e entregas, ano difícil com imprevistos, agradecimento a Deus, passarelas enfeitadas, cidade limpa e segura, moradores e turistas no calçadão, sexto ano como prefeito e pretende fazer muito mais; 2027 com pé no acelerador como desde o primeiro ano, melhorar a vida dos gaivotenses e de quem quer investir, dois anos ainda de mandato, desenvolver ainda mais o município; mensagem de saúde, paz e prosperidade, forte abraço e bênção. Cards premium separados e vídeo oficial incorporado 9:16 na matéria.
- Capa frame real do vídeo (80s) inteiro com blur timbrada logo Portal (-limpo, conferida visualmente) + OG 1200x630, crédito Prefeitura de Balneário Gaivota/divulgação. Áudio sino 3s + narração 1.15x voz Política Irked Stewpot (avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k conferida no retorno do TTS, 59,2s, mean -22,4/max -2,5 dB), player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte GAIVOTA2026-17 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps, home-audio e lista municipal de Balneário Gaivota pelo gerador oficial atualizados. Validações saída zero antes do push: portal_identity --check PASS (1.985 páginas), editorial_municipal PASS (668 registros, 0 regressões), verify_portal PASS, fonte_curta validar (684 links, 0 erros). Sem mudança layout/identidade/feed visual, nada na Telemensagem Alpha nem na conta menor, sem gastos. Instagram SOMENTE @portallivresom maior: Reel 1080x1920 com logo Portal e capa fiel, marcando @prefeito_kekinha (perfil oficial confirmado na bio Prefeito de Balneário Gaivota; sem selo verificado no retorno do conector) e @prefeiturabalneariogaivota, gate de áudio início/meio/fim audível; story e comentário fixado exato registrados a seguir conforme retorno do conector. Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml"]:
    files[f] = (BASE / f).read_bytes()
for f in ["kekinha-retrospectiva-2026-20261231.py",
          f"noticias/{SLUG}.html",
          "cidades/gaivota.html",
          "images/balneario-gaivota-kekinha-retrospectiva-2026-20261231-limpo.webp",
          "images/balneario-gaivota-kekinha-retrospectiva-2026-20261231-og-limpo.jpg",
          "videos/balneario-gaivota-kekinha-retrospectiva-2026-20261231.mp4",
          f"audios/{SLUG}.mp3",
          "instagram/kekinha-retrospectiva-20261231/legenda.txt",
          "instagram/kekinha-retrospectiva-20261231/capa-reel-limpo.jpg",
          "instagram/kekinha-retrospectiva-20261231/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-kekinha-retrospectiva-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "19:05 31/12/2026: Kekinha retrospectiva 2026 e projeta 2027 Gaivota com video",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
