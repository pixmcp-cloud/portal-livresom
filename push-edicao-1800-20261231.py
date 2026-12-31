import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "42e607ec3d8500439b4aa870b42233998c29957d"
SLUG1 = "torres-fiscalizacao-venda-fogos-estampido-proibido-virada-31-dezembro"
SLUG2 = "policia-civil-sc-daniel-regis-delegado-geral-marcelo-nogueira-adjunto"
RSLUG = "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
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
assert set(novos) == {SLUG1, SLUG2} and staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
assert local_log == remote_log
marker = "## 2026-12-31 18:00 (Brasília) — Edição das 18h: Torres fiscaliza venda de fogos na virada, novo delegado-geral da PCSC e Praia Grande já recebe público (coletor 1075/1077/1078) (Muse)"
assert marker not in local_log
entry = f"""{marker}
- Edição executa o coletor 17:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, LOG-MESTRE, fontes-links, home-audio, feed.xml, sitemap-news.xml, sitemap.xml, index.html e brasil-mundo.json idênticos aos remotos; 665 registros, Alpha fixada primeiro), sem restaurar local velho e sem force push. Sem urgência indispensável nova na AMESC.
- Item 1075 publicado como matéria nova de Serviço logo depois da Alpha fixada: noticias/{SLUG1}.html — Prefeitura de Torres intensificou a fiscalização da venda de fogos de artifício para a virada; operação da Diretoria de Fiscalização com a Guarda Municipal na tarde de quarta-feira (30) em conveniências, mercados, bazares e lojas de caça e pesca, conferida na fonte primária @prefeituratorres; venda só com autorização municipal (Lei Municipal nº 51/1949 e Lei Estadual nº 15.364/2019) e fogos com estampido proibidos (Lei Municipal nº 5.415/2024 e Lei Estadual nº 15.366/2019, alterada pela Lei Estadual nº 16.453/2025), sem inventar multas (não informadas). Cards premium separados, serviço onde/quando/como no corpo, crédito em texto à Prefeitura, sem link de saída no corpo, Fonte TORRES2026-15 só no bloco final, assinatura Por Maikon Cristian, capa foto-realista inédita conferida visualmente (86.670 bytes WebP, legenda Imagem ilustrativa, OG 1200x630), áudio sino 3s + narração 1.15x voz Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 49,6s, mean -22,5/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas.
- Item 1078 publicado como matéria nova de Polícia: noticias/{SLUG2}.html — governador Jorginho Mello nomeou nesta quinta-feira (31) Daniel Sá Fortes Régis como delegado-geral da Polícia Civil de SC e Marcelo Sampaio Nogueira como adjunto, oficializado em Diário Oficial extraordinário do Estado e anunciado pelo Governo de SC (nota oficial reproduzida; site noticias.sc.gov.br inacessível na conferência, fonte curta aponta a reprodução com crédito ao Governo). Régis comandava a DEIC desde janeiro de 2023; trajetória e fala de posse da nota oficial, alcance para as delegacias da AMESC. Cards premium separados, Fonte DELEGADO2026-01 só no final, capa foto-realista inédita conferida visualmente (58.380 bytes WebP, Imagem ilustrativa, OG 1200x630; primeira versão rejeitada por texto ilegível na fachada), áudio sino 3s + 1.15x voz Stalwart Gong conferida no TTS, 54,9s, mean -22,1/max -2,5 dB, player compacto exatamente 1, travas zeradas.
- Item 1077 atualizado na MESMA URL noticias/{RSLUG}.html, sem matéria nova: bloco datado hr18:00 com o movimento da Praia Grande já recebendo público, tendas montadas e passagem de som, atribuído ao @torreseuamoeucuido, sem afirmar esquema de segurança (sem confirmação da Prefeitura/Brigada nesta hora); shows a partir das 20h e Paralamas à 00h15 já publicados. Áudio novo só do fato novo -v8, sino 3s + 1.15x voz Stalwart Gong conferida no TTS, 38,4s, mean -21,1/max -2,5 dB, player compacto exatamente 1, travas zeradas, Fonte REVEILLON2026-11 só no final, dateModified 18:00, lastmod do sitemap atualizado para 2026-12-31.
- SEGURADOS apurar: painel de LED na praça central do Arroio do Silva (1076, só story oficial, sem custo/prazo/função) e licença do IMA para revitalização da orla do Arroio do Silva (1079, página oficial sem data), além dos pendentes anteriores (1070 ACIBG/Celesc, 1071 incêndio Arroio, 1073/1074 Torres, 1063 água Sombrio, 1065 CBMSC, 1067 SAER, 1068 perfil falso, 1054 CDL Araranguá/BMW X1).
- Catálogo 667 com Alpha fixada em 1º, Torres fogos em 2º, delegado-geral em 3º e Réveillon de Torres atualizado em 4º, feed.xml regenerado (50, primeira entrada = Torres fogos das 18h), sitemap-news podado (30 mantidas, sem duplicadas/futuras), home-audio atualizado, finalização municipal com derivado cidades/torres.html. Validações saída zero antes do push: portal_identity --check PASS (1.983 páginas), editorial_municipal PASS (667 registros, 0 regressões), verify_portal PASS (667 registros, 671 páginas), fonte_curta validar (677 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 35%, Criciúma 0%, demais 65%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram só @portallivresom maior: slugs novos em fila para a próxima janela sem regerar nem duplicar; menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "cidades/torres.html", "edicao-1800-20261231.py", "sync-check-edicao-1800-20261231.py",
          f"noticias/{SLUG1}.html", f"audios/{SLUG1}.mp3",
          f"images/{SLUG1}-20261231.webp", f"images/{SLUG1}-20261231-og.jpg",
          f"noticias/{SLUG2}.html", f"audios/{SLUG2}.mp3",
          f"images/{SLUG2}-20261231.webp", f"images/{SLUG2}-20261231-og.jpg",
          f"noticias/{RSLUG}.html", f"audios/{RSLUG}-v8.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1800-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 18h 31/12/2026: Torres fiscaliza fogos na virada + novo delegado-geral PCSC + Reveillon Torres atualizado (coletor 1075/1077/1078)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
