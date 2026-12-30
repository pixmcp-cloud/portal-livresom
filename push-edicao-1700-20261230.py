import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "b1302202ffa280a21461f659af325b2c882d6e5c"
NOVO = "torres-prefeito-delci-dimer-recebe-comitiva-cpsinos-consorcio-vale-sinos"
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
assert novos == [NOVO] and alterados == [], (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 17:00 (Brasília) — Edição das 17h: prefeito de Torres recebe comitiva do CPSinos (item 1033 do coletor) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 16:21 de 30/12. Item 1033 (Torres, publicar) conferido na fonte primária (site oficial da Prefeitura de Torres, matéria de 30/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-REGRAS, sitemaps, home-audio e fontes-links idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- Item 1032 (tempo Sombrio/Gaivota, observação Defesa Civil das 15h37) SEGURADO nesta edição: a observação não foi localizada no site da Defesa Civil SC nesta conferência (só os boletins das 5h nº 364/2026 e das 9h nº 231/2026, já publicados) e o coletor exigia confirmar na fonte primária antes de publicar; os avisos vigentes já estão na matéria de tempo. Itens 1031 (Gaivota, trânsito) e 1027 (Gaivota, bastidor) seguem apurar, sem feridos/declaração confirmados. Segurados antigos seguem sem confirmação: 983, 986, 987, 992, 997, 1011, 1015, 1018, 1019 e 1020.
- Matéria NOVA de Política noticias/{NOVO}.html (Torres): prefeito Delci Dimer recebeu na manhã de quarta (30), no gabinete, a comitiva do Consórcio Público do Vale do Sinos (CPSinos) — presidente Diego Francisco (prefeito de Estância Velha) e diretora executiva Michele Recktenwald — com os secretários Mauro Marcelo Dias de Jesus (Obras) e Rubem Enedir Machado Silveira (Planejamento); consórcio fundado em agosto de 2016, 18 municípios conveniados; nenhum acordo, adesão, valor ou prazo anunciado, sem inventar desdobramento. Cards premium separados. Capa foto-realista inédita timbrada logo Portal (-limpo, conferida visualmente, legenda Imagem ilustrativa) + OG 1200x630. Áudio sino 3s + narração 1.15x voz Política avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k conferida no retorno do TTS, 52,8s, mean -22,3/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte TORRES2026-14 só no final.
- feed.xml regenerado (50, primeira entrada = matéria das 17h), sitemaps atualizados, home-audio e lista municipal de Torres pelo gerador oficial, catálogo {len(staged)} com Alpha fixada em 1º e matéria de tempo de Sombrio/Gaivota antes da nova. Validações saída zero antes do push: portal_identity --check PASS (1.960 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (625 links, 0 erros), auditoria-portal capas repetidas 0 (últimas 20: Sombrio+Gaivota 20%, Criciúma 0%, demais 80%). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-1700-20261230.py", "sync-check-edicao-1700-20261230.py", "cidades/torres.html",
          f"noticias/{NOVO}.html",
          "images/torres-cpsinos-reuniao-gabinete-20261230-limpo.webp",
          "images/torres-cpsinos-reuniao-gabinete-20261230-og-limpo.jpg",
          f"audios/{NOVO}.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1700-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "17h 30/12/2026: prefeito de Torres recebe comitiva do CPSinos (coletor 1033)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
