import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "57efef7eedda0a4724ceb4f71cb070e9af4039ef"
SLUG = "sombrio-cdl-caminhao-de-premios-ganhadores-tv-60-polegadas-ar-condicionado"
GSLUG = "balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv"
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
marker = "## 2026-12-31 17:00 (Brasília) — Edição das 17h: CDL de Sombrio divulga ganhadoras do Caminhão de Prêmios e Garota Verão atualizada com a palavra da vencedora (coletor 1069/1072) (Muse)"
assert marker not in local_log
entry = f"""{marker}
- Edição executa o coletor 16:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, LOG-MESTRE, fontes-links, home-audio, feed.xml, sitemap-news.xml, sitemap.xml, index.html e brasil-mundo.json idênticos aos remotos; 664 registros, Alpha fixada primeiro), sem restaurar local velho e sem force push. Sem urgência indispensável nova na AMESC.
- Item 1069 publicado como matéria nova de Comércio logo depois da Alpha fixada: noticias/{SLUG}.html — CDL de Sombrio divulgou nesta quinta-feira (31) cinco ganhadoras do Caminhão de Prêmios (Rosimere de Lima, TV de 60 polegadas; Cristiane Machado, ar-condicionado de 12.000 BTUs; Rosane Cardoso, patinete elétrico; Edna Borges, panela elétrica de pressão; Ingrid Antonio, vale-compras de R$ 1.000,00), conferidas uma a uma na fonte primária @cdlsombrio, sem post novo de ganhador depois das 16h14; sorteio de terça-feira (29), às 16h, na Rua Coberta, com presidente Marcos Cardoso, vice Paloma Corvalan e prefeita Gislaine Cunha, também da fonte primária. Cards premium separados por ganhadora, serviço onde/quando/como logo no corpo, telefone (48) 3533-1000 da bio oficial, sem inventar prazo/local de retirada (não informados), crédito em texto à CDL, sem link de saída no corpo, Fontes CDLSOMBRIO2026-01/02 só no bloco final, assinatura Por Maikon Cristian, capa foto-realista inédita conferida visualmente (52.874 bytes WebP, legenda Imagem ilustrativa, OG 1200x630), áudio sino 3s + narração 1.15x voz Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 49,0s, mean -21,6/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas. Retorno: novos ganhadores ou orientações de retirada, se a CDL divulgar.
- Item 1072 atualizado na MESMA URL noticias/{GSLUG}.html, sem matéria nova: bloco datado hr17:00 com o pronunciamento de Estefany da Silva Cozza Idalencio (Passo de Torres) sobre os dois títulos — primeiro lugar pelos jurados e Popularidade pelo voto do público, este já registrado na atualização das 09h37 — e o depoimento de Maria Vitória da Rosa Melo, segunda princesa, divulgado pela Gaiva TV, conferidos nas fontes primárias. Áudio novo só do fato novo -v6, sino 3s + narração 1.15x voz Stalwart Gong conferida no retorno do TTS, 38,7s, mean -21,5/max -2,5 dB, player compacto exatamente 1, travas zeradas, Fontes GAROTAVERAO2026-03/04 só no bloco final, dateModified 17:00.
- SEGURADOS apurar, sem fonte primária nesta hora: ofício ACIBG/Celesc (1070, só legenda da Gaiva TV), incêndio na Praia do Pescador, Arroio do Silva (1071, só relato do Portal Agora, sem confirmação de Bombeiros/PM), fiscalização com guincho em Torres (1073) e motorista localizada após colisões em Torres (1074, relatos de perfil comunitário, sem confirmação da Brigada Militar/Polícia Civil), além dos pendentes anteriores (água de Sombrio 1063 sem normalização confirmada, CBMSC 1065, SAER 1067, perfil falso 1068 com cidade a confirmar, CDL Araranguá/BMW X1 1054).
- Catálogo 665 com Alpha fixada em 1º, CDL Sombrio em 2º e Garota Verão em 3º, feed.xml regenerado (50, primeira entrada = CDL das 17h), sitemap lastmod 2026-12-31, sitemap-news podado (4 entradas fora da janela de 48h removidas, 32 mantidas, sem duplicadas/futuras), home-audio atualizado, finalização municipal com derivado cidades/sombrio.html. Validações saída zero antes do push: portal_identity --check PASS (1.981 páginas), editorial_municipal PASS (665 registros, 0 regressões), verify_portal PASS (665 registros, 669 páginas), fonte_curta validar (671 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 35%, Criciúma 0%, demais 65%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram só @portallivresom maior: slug da CDL em fila para a próxima janela sem regerar nem duplicar; menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "cidades/sombrio.html", "edicao-1700-20261231.py", "sync-check-edicao-1700-20261231.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}.mp3",
          f"images/{SLUG}-20261231.webp", f"images/{SLUG}-20261231-og.jpg",
          f"noticias/{GSLUG}.html", f"audios/{GSLUG}-v6.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1700-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 17h 31/12/2026: CDL Sombrio ganhadoras Caminhao de Premios + Garota Verao atualizada (coletor 1069/1072)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
