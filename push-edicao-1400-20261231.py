import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "69b7ea57c5274875340ec907d9e1d9f74d8906ce"
SLUG = "sombrio-manutencao-emergencial-agua-seis-bairros-normalizacao-15h-31-dezembro"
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
marker = "## 2026-12-31 14:00 (Brasília) — Edição das 14h: água em Sombrio, seis bairros até as 15h (coletor 1063) (Muse)"
assert marker not in local_log
entry = f"""{marker}
- Edição executa o coletor 13:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, LOG-MESTRE, feed.xml, index.html e página do Garota Verão idênticos aos remotos por blob SHA; 662 registros, Alpha fixada primeiro), sem restaurar local velho e sem force push. Sem urgência indispensável nova na AMESC.
- Item 1064 (correção de crédito da foto do Garota Verão) já executado às 13h29 na mesma URL, com crédito retirado e legenda do carrossel das 12h editada; nesta edição só conferência, sem republicar nem atribuir novo autor sem prova.
- Item 1063 publicado como matéria nova de serviço logo depois da Alpha fixada: noticias/{SLUG}.html — manutenção emergencial no abastecimento de água de Sombrio nesta quinta-feira (31), comunicado oficial da Sombrio Saneamento das 12h38 conferido na fonte primária (@sombriosaneamento), bairros Guarita, São Pedro, São Francisco, Centro, Parque das Avenidas e São Luís, normalização prevista até as 15h com caixa de validade explícita, uso consciente da água e atendimento 24h 0800-048-0820 no serviço (onde/quando/como logo no começo, cards premium separados); causa não afirmada. Crédito em texto à Sombrio Saneamento, sem link de saída no corpo, Fonte SOMBRIO2026-09 só no bloco final, assinatura Por Maikon Cristian, capa foto-realista inédita conferida visualmente (116.318 bytes WebP, legenda Imagem ilustrativa, OG 1200x630), áudio sino 3s + narração 1.15x voz padrão Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 49,4s, mean -21,3/max -2,2 dB, audível início/meio/fim, mono 24 kHz 64 kbps, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas. Retorno às 15h para confirmar a normalização na mesma matéria.
- SEGURADOS apurar, sem fato novo oficial nesta hora: ganhadores CDL Sombrio (1052), CDL Araranguá/BMW X1 2027 (1054) e confirmações dos itens 1027/1031/1038/1039/1042/1044/1046/1048.
- Catálogo 663 com Alpha fixada em 1º e Sombrio/água em 2º, feed.xml regenerado (50, primeira entrada = Sombrio das 14h), sitemap lastmod 2026-12-31, sitemap-news podado (4 entradas fora da janela de 48h removidas, sem duplicadas/futuras), home-audio atualizado, finalização municipal com derivado cidades/sombrio.html. Validações saída zero antes do push: portal_identity --check PASS (1.979 páginas), editorial_municipal PASS (663 registros, 0 regressões), verify_portal PASS, fonte_curta validar (666 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 30%, Criciúma 0%, demais 70%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram @portallivresom maior em limite diário 429 registrado nesta manhã: slug em fila para a próxima janela sem regerar nem insistir; menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "cidades/sombrio.html", "edicao-1400-20261231.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}.mp3",
          f"images/{SLUG}-20261231.webp", f"images/{SLUG}-20261231-og.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1400-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 14h 31/12/2026: Sombrio manutencao emergencial agua seis bairros ate 15h (coletor 1063)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
