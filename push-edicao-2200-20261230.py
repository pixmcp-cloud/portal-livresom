import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "258e9d02750127a178bd19683e921453df1735d5"
NOVO = "sombrio-cinema-fecha-31-dezembro-1-janeiro-reabre-2-janeiro"
TEMPO = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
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
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in staged if d["slug"] not in rslugs]
alterados = [d["slug"] for d in staged if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "staged", len(staged), "novos", novos, "alterados", alterados)
assert novos == [NOVO] and alterados == [TEMPO], (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 22:00 (Brasília) — Edição das 22h: cinema de Sombrio fecha na virada e temporais isolados quinta (31) e sexta (1º) (coletor 1047/1049) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor 21:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemap.xml, sitemap-news.xml, home-audio, fontes-links e cidades/sombrio idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- SEGURADOS apurar: item 1046 (árvore na SC-449 retirada segundo o 2linhas.com, sem confirmação da Defesa Civil de Sombrio), item 1048 (gustnado em alto-mar em Torres, sem confirmação meteorológica da classificação), atualizações dos itens 1042/1044 (filas e acidente na Rodovia José Tiscoski sem confirmação primária) e itens 1027/1031/1038/1039 seguem apurar — retorno na próxima coleta, nada publicado sem confirmar.
- Matéria NOVA de Cultura/Serviço noticias/{NOVO}.html (item 1047, Sombrio PRIORIDADE): Cine Mais Arte, no Shopping Outlet Japonês, fechado na quinta (31/12) e na sexta (01/01) para a virada do ano e reabre no sábado, 02/01/2027, com a programação da semana de 02 a 06/01 divulgada nos canais oficiais @cinema.sombrio (fonte primária da casa, anúncios de 30/12 às 20h31/21h00 coletados às 21:21). Títulos/horários da grade e preço não confirmados título a título nesta edição — matéria publica só o fechamento/reabertura confirmados e orienta conferir a sessão no carrossel oficial e no site de ingressos do link da bio, sem inventar grade nem preço; retorno em 02/01 para atualizar a mesma matéria. Cards premium separados, validade explícita, assinatura Por Maikon Cristian. Capa foto-realista inédita timbrada logo Portal (-limpo, 87 KB, conferida visualmente, legenda Imagem ilustrativa) + OG 1200x630 (113 KB). Áudio sino 3s + narração 1.15x voz Cultura/Curiosidades Calming Shawl avocado_v2:vd3_qvd_04433 conferida no retorno do TTS, 48,4s, mean -22,0/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fontes CINEMASOMBRIO2026-03/04 só no final.
- Atualização mesma URL noticias/{TEMPO}.html (item 1049, Sombrio+Gaivota PRIORIDADE): bloco datado hr22:00 com o boletim Defesa Civil SC nº 233/2026 das 10h de 30/12 (Augusto Pereira e Jéssica Silva), conferido na fonte primária defesacivil.sc.gov.br — temporais isolados nas tardes/noites de quinta (31) e sexta (1º), risco moderado para alagamentos, danos na rede elétrica, queda de galhos/árvores e destelhamentos; quinta com raios/rajadas/eventual granizo e chuva pontualmente intensa, sexta com chuva intensa e maior risco de alagamentos/enxurradas pontuais; validade explícita e emergências 199/193. Cards premium separados. Áudio novo só do fato novo -v16, sino 3s + narração 1.15x voz Clima avocado_v2:vdc_5723 conferida no retorno do TTS, 55,3s, mean -20,4/max -1,6 dB, player compacto via meta portal:audio exatamente 1, travas zeradas, Fonte TEMPO2026-50 só no final.
- feed.xml regenerado (50, primeira entrada = matéria nova das 22h), sitemap-news 48h com 49 entradas sem duplicadas/futuras, home-audio e lista municipal de Sombrio pelo gerador oficial, catálogo {len(staged)} com Alpha fixada em 1º, cinema novo logo depois e tempo atualizado em seguida. Validações saída zero antes do push: portal_identity --check PASS (1.969 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (647 links, 0 erros), auditoria-portal últimas 20: Sombrio+Gaivota 25%, Criciúma 0%, demais 75%, capas repetidas 0. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram @portallivresom maior em fila 429 do dia — slugs em fila sem regerar, menor só emergência (nenhuma). Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-2200-20261230.py", "sync-check-edicao-2200-20261230.py", "cidades/sombrio.html",
          f"noticias/{NOVO}.html", f"noticias/{TEMPO}.html",
          "images/sombrio-cinema-virada-ano-20261230-limpo.webp",
          "images/sombrio-cinema-virada-ano-20261230-og-limpo.jpg",
          f"audios/{NOVO}.mp3", f"audios/{TEMPO}-v16.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-2200-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "22h 30/12/2026: cinema de Sombrio fecha na virada (1047) e temporais isolados quinta/sexta (1049); 1046/1048/1042/1044 segurados",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
