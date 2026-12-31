import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "cb75fb488fd2a6c07c3434b16dcad2a20f757667"
SLUG = "balneario-arroio-silva-vias-centro-interditadas-17h-reveillon-31-dezembro"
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
marker = "## 2026-12-31 15:00 (Brasília) — Edição das 15h: vias do Centro do Arroio do Silva interditadas a partir das 17h para o Réveillon (coletor 1066) (Muse)"
assert marker not in local_log
entry = f"""{marker}
- Edição executa o coletor 14:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, LOG-MESTRE, fontes-links, home-audio, feed.xml, sitemap-news.xml, sitemap.xml, index.html e brasil-mundo.json idênticos aos remotos; 663 registros, Alpha fixada primeiro), sem restaurar local velho e sem force push. Sem urgência indispensável nova na AMESC.
- Item 1066 publicado como matéria nova de serviço logo depois da Alpha fixada: noticias/{SLUG}.html — vias da região central de Balneário Arroio do Silva temporariamente interditadas a partir das 17h desta quinta-feira (31) para as comemorações da Virada de Ano, aviso da Prefeitura/DEMUT conferido na fonte primária (@prefeituradoarroio), com caixa de validade explícita, sem inventar nomes de vias nem horário de liberação (não informados), orientação de sair com antecedência e usar rotas alternativas (onde/quando/como logo no começo, cards premium separados). Crédito em texto à Prefeitura/DEMUT, sem link de saída no corpo, Fonte ARROIOREVEILLON2026-02 só no bloco final, assinatura Por Maikon Cristian, capa foto-realista inédita conferida visualmente (88.006 bytes WebP, legenda Imagem ilustrativa, OG 1200x630), áudio sino 3s + narração 1.15x voz Trânsito Dynamic Sparkler avocado_v2:melody conferida no retorno do TTS, 53,3s, mean -22,8/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas. Retorno: lista de vias e liberação, se a Prefeitura divulgar.
- Retorno da água em Sombrio (1063): conferido o perfil oficial @sombriosaneamento às 15h — nenhum comunicado novo de normalização publicado até esta edição; a matéria das 14h já traz validade até as 15h e segue sem afirmar normalização sem confirmação. Retorno mantido para a próxima edição.
- SEGURADOS apurar, sem fonte primária nesta hora: balanço CBMSC do vendaval de 30/12 (1065, números atribuídos ao CBMSC em veículos, sem confirmação primária localizada), transferência SAER de Meleiro (1067, data/hora incompatível), perfil falso do vereador Paulinho (1068, @ falso não identificado), ganhadores CDL Sombrio (1052), CDL Araranguá/BMW X1 2027 (1054) e confirmações dos itens 1027/1031/1038/1039/1042/1044/1046/1048.
- Catálogo 664 com Alpha fixada em 1º e Arroio do Silva em 2º, feed.xml regenerado (50, primeira entrada = Arroio das 15h), sitemap lastmod 2026-12-31, sitemap-news podado (3 entradas fora da janela de 48h removidas, sem duplicadas/futuras), home-audio atualizado, finalização municipal com derivado cidades/arroio-do-silva.html. Validações saída zero antes do push: portal_identity --check PASS (1.980 páginas), editorial_municipal PASS (664 registros, 0 regressões), verify_portal PASS, fonte_curta validar (667 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 30%, Criciúma 0%, demais 70%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram @portallivresom maior em limite diário 429 registrado nesta manhã: slug em fila para a próxima janela sem regerar nem insistir; menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "cidades/arroio-do-silva.html", "edicao-1500-20261231.py", "sync-check-edicao-1500-20261231.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}.mp3",
          f"images/{SLUG}-20261231.webp", f"images/{SLUG}-20261231-og.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1500-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 15h 31/12/2026: Arroio do Silva vias do Centro interditadas a partir das 17h para o Reveillon (coletor 1066)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
