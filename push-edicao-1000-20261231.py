import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "d2bdf6318852ecc17bcedd10344e35fd0974150b"
SLUG = "balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica"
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
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
assert local_log == remote_log
marker = "## 2026-12-31 10:00 (Brasília) — Edição das 10h: IPTU 2027 de Balneário Gaivota atualizado com a Taxa de Coleta de Lixo do SAMAE (coletor 1059) (Muse)"
assert marker not in local_log
entry = f"""{marker}
- Edição executa o coletor 09:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, LOG-MESTRE, fontes-links, home-audio, feed.xml, sitemaps e index.html idênticos aos remotos; 661 registros, Alpha fixada primeiro), sem restaurar local velho e sem force push. Sem urgência indispensável nova.
- Item 1059 (Balneário Gaivota PRIORIDADE) conferido na fonte primária (Instagram oficial @prefeiturabalneariogaivota, 31/12 às 09h19) e publicado como atualização na MESMA URL noticias/{SLUG}.html, bloco datado hr10:00, histórico preservado: Prefeitura reforçou o IPTU 2027 pelo site a partir de 01/01/2027 e presencial desde 04/01 no Setor de Tributos (Bloco C, Avenida Guanabara, 452, Turimar); descontos da cota única conferidos dígito a dígito 50% de 01/01 a 29/01, 40% de 01/02 a 26/02 e 30% de 01/03 a 26/03/2027 (Lei Municipal nº 1.158/2021), parcelamento escalonado; fato novo: boletos da Taxa de Coleta de Lixo 2027 do SAMAE a partir de 04/01 na sede (Bloco C) ou pelo WhatsApp (48) 7602-8154; pagamento nas agências credenciadas da guia, na Secretaria de Indústria e Comércio (anexa à Secretaria de Esportes, Centro) e na Agência Lotérica; informações (48) 3583-1408, (48) 3583-1443 e WhatsApp (48) 7602-8158. Crédito Assessoria da Prefeitura de Balneário Gaivota, sem nome de pessoa da assessoria; cards premium separados de serviço; capa já publicada reaproveitada na mesma URL; áudio novo só do fato novo -v6 (80,8s, sino 3s + narração 1.15x, voz padrão Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, mean -22,4/max -2,5 dB), player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, dateModified 2026-12-31T10:00-03:00, Fonte IPTU2027-02 só no bloco final.
- SEGURADOS apurar, sem fato novo oficial nesta hora: ganhadores CDL Sombrio (1052), CDL Araranguá/BMW X1 2027 (1054) e confirmações dos itens 1027/1031/1038/1039/1042/1044/1046/1048. Resultado Garota Verão 2026 já publicado às 09:37 na mesma URL.
- Catálogo 661 com Alpha fixada em 1º e IPTU atualizado em 2º, feed.xml regenerado (50; primeira entrada segue a matéria mais recente por data, dengue das 09h, sem rejuvenescer matéria de 23/12), sitemap lastmod 2026-12-31, sitemap-news podado sem entradas vencidas removidas e sem rejuvenescer o IPTU, home-audio atualizado, derivado cidades/gaivota.html. Validações saída zero antes do push: portal_identity --check PASS (1.974 páginas), editorial_municipal PASS (661 registros, 0 regressões), verify_portal PASS, fonte_curta validar (660 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 25%, Criciúma 0%, demais 75%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram @portallivresom maior em limite diário 429 registrado às 09:26: slug em fila para a próxima janela sem regerar nem insistir; menor só emergência (nenhuma). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml",
          "cidades/gaivota.html", "edicao-1000-20261231.py", "sync-check-edicao-1000-20261231.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v6.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1000-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 10h 31/12/2026: IPTU 2027 Balneario Gaivota atualizado com taxa de lixo SAMAE (coletor 1059)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
