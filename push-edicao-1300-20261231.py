import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "2b50ecaba463ce29f29260e2e408c51bda99042f"
SLUG = "laguna-decreta-emergencia-vendaval-5-mil-familias-decreto-7946"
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
assert head == BASE_HEAD, f"main moveu {BASE_HEAD} -> {head}; regerar"
remote = json.loads(fetch("noticias.json", head))
staged = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"] for d in remote}
novos = [d["slug"] for d in staged if d["slug"] not in rslugs]
print("remote", len(remote), "staged", len(staged), "novos", novos)
assert novos == [SLUG] and staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
assert local_log == remote_log
marker = "## 2026-12-31 13:00 (Brasília) — Edição das 13h: Laguna decreta emergência após vendaval (coletor 1062, EXTRA SC) (Muse)"
assert marker not in local_log
entry = f"""{marker}
- Edição executa o coletor 12:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, LOG-MESTRE, fontes-links, home-audio, feed.xml, sitemap-news.xml, sitemap.xml, index.html e brasil-mundo.json idênticos aos remotos; 661 registros, Alpha fixada primeiro), sem restaurar local velho e sem force push. Sem urgência indispensável nova na AMESC.
- Item 1061 (Garota Verão) NÃO republicado por duplicidade: resultado já publicado às 09:37 na mesma URL balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv com nomes completos (Estefany da Silva Cozza Idalencio vencedora, Luciane Camile Carmazem segunda, Maria Vitória da Rosa Melo terceira); o post da GAIVA TV das 12h21 confirma o mesmo resultado, sem fato novo que exija atualização.
- Item 1062 publicado como matéria nova EXTRA SC logo depois da Alpha fixada: noticias/{SLUG}.html — Prefeitura de Laguna decretou situação de emergência nesta quinta-feira (31) após o temporal da noite de quarta-feira (30), Decreto nº 7.946/2026 assinado pelo prefeito Peterson Crippa da Silva, validade de 180 dias explícita em caixa de validade; levantamento preliminar municipal de cerca de 5 mil famílias afetadas, cerca de 50 postes danificados, entre 30 e 50 pessoas desalojadas, relatos de feridos e nenhuma morte registrada até a divulgação; comunidades Campos Verdes, Passagem da Barra, Ipuã, Cigana, Galheta, Vila Vitória e Ponta das Pedras; Celesc com 3.377 unidades sem energia às 23h40 de quarta; formulário da Defesa Civil de Laguna e telefones 199/193 no serviço; possível tornado no Cabo de Santa Marta tratado como não confirmado, dependente de avaliação técnica. Crédito em texto ao SCTODODIA e à Revista Única, sem link de saída no corpo, Fontes LAGUNA2026-01 e LAGUNA2026-02 só no bloco final, assinatura Por Maikon Cristian, cards premium separados, capa foto-realista inédita conferida visualmente (120.186 bytes, legenda Imagem ilustrativa, OG 1200x630), áudio sino 3s + narração 1.15x voz Clima Solemn Pillar avocado_v2:vdc_5723 conferida no retorno do TTS, 83,9s, mean -21,1/max -1,6 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas.
- SEGURADOS apurar, sem fato novo oficial nesta hora: ganhadores CDL Sombrio (1052), CDL Araranguá/BMW X1 2027 (1054) e confirmações dos itens 1027/1031/1038/1039/1042/1044/1046/1048.
- Catálogo 662 com Alpha fixada em 1º e Laguna em 2º, feed.xml regenerado (50, primeira entrada = Laguna das 13h), sitemap lastmod 2026-12-31, sitemap-news podado (1 entrada fora da janela de 48h removida, sem duplicadas/futuras), home-audio atualizado, finalização municipal sem derivados novos. Validações saída zero antes do push: portal_identity --check PASS (1.978 páginas), editorial_municipal PASS (662 registros, 0 regressões), verify_portal PASS, fonte_curta validar (666 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 25%, Criciúma 0%, demais 75%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram @portallivresom maior em limite diário 429 registrado nesta manhã: slug em fila para a próxima janela sem regerar nem insistir; menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-1300-20261231.py", "sync-check-edicao-1300-20261231.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}.mp3",
          f"images/{SLUG}-20261231.webp", f"images/{SLUG}-20261231-og.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1300-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 13h 31/12/2026: Laguna decreta emergencia apos vendaval, 5 mil familias (coletor 1062 EXTRA SC)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
