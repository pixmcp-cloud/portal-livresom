import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "cb63a278ce9fe3fe3045acf461239a3564a1802b"
SLUG = "balneario-gaivota-dengue-boletim-31-dezembro-2026-59-notificacoes"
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
# local preserva entrada Jogos do Dia 07:55 ainda não na main; nada do remoto pode sumir
assert "## 2026-12-31 08:00 (Brasília) — Edição das 08h" in local_log
assert remote_log.rstrip().splitlines()[-1] in local_log
marker = "## 2026-12-31 09:00 (Brasília) — Edição das 09h: dengue em Balneário Gaivota fecha 2026 com 59 notificações (coletor 1058) (Muse)"
assert marker not in local_log and marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor 08:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-REGRAS, sitemap.xml, sitemap-news.xml, home-audio e fontes-links idênticos aos remotos por hash de blob; 660 registros, Alpha fixada primeiro e Bom Dia AMESC 31/12 em 2º; Log Mestre local preservando a entrada Jogos do Dia das 07:55 ainda não na main, sem restaurar local velho e sem force push). Sem urgência indispensável nova.
- Matéria nova logo depois da Alpha fixada (Balneário Gaivota PRIORIDADE, item 1058): noticias/{SLUG}.html — boletins epidemiológicos semanais de dengue e chikungunya divulgados pela Prefeitura nesta quinta-feira (31) e conferidos na fonte primária (Instagram oficial @prefeiturabalneariogaivota): dengue em 2026 com 59 notificações, 1 caso autóctone, nenhum alóctone, 1 indeterminado em investigação, 57 descartados, nenhum aguardando resultado e nenhum óbito; chikungunya com 1 notificação, nenhum caso confirmado e 1 descartado. Serviço no começo (onde/quando/como: repelente, 10 minutos por dia no pátio, eliminar criadouros, procurar unidade de saúde com sintomas), cards premium separados, assinatura Por Maikon Cristian, capa foto-realista inédita conferida visualmente (117.578 bytes, legenda Imagem ilustrativa, OG 1200x630), áudio sino 3s + narração 1.15x voz Saúde Peculiar Root avocado_v2:qvd_03311 conferida no retorno do TTS, 76,1s, mean -23,1/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fontes DENGUE2026-01 e DENGUE2026-02 só no bloco final.
- SEGURADOS apurar, sem fato novo oficial nesta hora: resultado oficial Garota Verão 2026 (1053/1051), ganhadores CDL Sombrio (1052), CDL Araranguá/BMW X1 2027 (1054) e confirmações dos itens 1027/1031/1038/1039/1042/1044/1046/1048.
- feed.xml regenerado (50, primeira entrada = matéria da dengue das 09h), sitemap-news 48h com 46 entradas sem duplicadas/futuras após prune de 3 vencidas, home-audio atualizado, catálogo 661 com Alpha fixada em 1º e dengue em 2º. Validações saída zero antes do push: portal_identity --check PASS (1.971 páginas), editorial_municipal PASS (661 registros, 0 regressões, derivado cidades/gaivota.html), verify_portal PASS, fonte_curta validar (654 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 25%, Criciúma 0%, demais 75%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram @portallivresom maior: slug em fila para a próxima janela sem regerar (rodada das 09h já saiu pela rotina própria); menor só emergência (nenhuma). Conferência ao vivo registrada a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "cidades/gaivota.html", "edicao-0900-20261231.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}.mp3",
          f"images/{SLUG}-20261231.webp", f"images/{SLUG}-20261231-og.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-0900-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 09h 31/12/2026: dengue Balneario Gaivota boletim 31/12, 59 notificacoes (coletor 1058)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
