import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
STAGE = Path("/tmp/edicao-1500-staging")
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUGS = ["balneario-arroio-silva-celesc-quatro-equipes-prontidao-reveillon-pontos-apoio",
         "passo-de-torres-reveillon-abafadores-ruido-ambulancia-campo-beira-mar-bellatorres"]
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
assert set(novos) == set(SLUGS) and alterados == [], (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 15:00 (Brasília) — Edição das 15h: Celesc com quatro equipes no Réveillon do Arroio e abafadores de ruído em Passo de Torres (itens 1023 e 1025 do coletor) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 14:21 de 30/12, itens 1023 (Balneário Arroio do Silva, apurar/publicar) e 1025 (Passo de Torres, publicar), conferidos nas fontes primárias oficiais @prefeituradoarroio e @prefeiturapassodetorres. Base sincronizada com a main oficial {head[:12]} antes de editar (catálogo, feed, Log Mestre, Log de Regras, sitemaps, home-audio, fontes-links e index idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova; Sombrio e Balneário Gaivota sem fato novo nesta hora, conforme o coletor.
- Item 1024 (Maracajá, coleta seletiva Ano-Novo) já publicado às 14:33 pelo material do Maikon (slug maracaja-coleta-seletiva-ano-novo-31-dezembro-1-janeiro-retorna-4) — não duplicado. Item 1026 (Turvo, Telemedicina 24h) segue apurar: serviço já citado em matéria de balanço da atenção primária, sem confirmação nova de funcionamento nesta edição. Segurados seguem sem confirmação: 983, 986, 987, 992, 997, 1011, 1015, 1018, 1019 e 1020.
- Matéria NOVA de Serviço noticias/{SLUGS[0]}.html (Balneário Arroio do Silva): Celesc com quatro equipes de prontidão do meio-dia de 31/12 ao fim de 01/01, pontos de apoio Arroio lado Norte, Arroio lado Sul, Comunidade de Ilhas e Morro dos Conventos; telefone/canal de ocorrência não informado no aviso, sem afirmar. Cards premium separados. Capa foto-realista inédita timbrada logo Portal (-limpo, conferida visualmente, legenda Imagem ilustrativa) + OG 1200x630. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 43,3s, mean -21,1/max -1,3 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte CELESC2026-25 só no bloco final, sem link de saída no corpo.
- Matéria NOVA de Saúde noticias/{SLUGS[1]}.html (Passo de Torres): Secretaria Municipal de Saúde disponibilizará abafadores de ruído para pessoas com sensibilidade auditiva na ambulância do Réveillon, Campo à Beira-Mar Bellatorres, programação a partir das 23h de 31/12 com Banda Indústria Nacional; quantidade de abafadores não informada, sem afirmar gratuidade. Cards premium separados. Capa foto-realista inédita timbrada logo Portal (-limpo, conferida visualmente, legenda Imagem ilustrativa) + OG 1200x630. Áudio sino 3s + narração 1.15x mesma voz conferida, 36,9s, mean -21,6/max -2,5 dB, player compacto, travas zeradas, Fonte PASSO2026-01 só no final.
- feed.xml regenerado (50, primeira entrada = Celesc Arroio das 15h), sitemaps, home-audio e listas municipais de Arroio do Silva e Passo de Torres pelo gerador oficial atualizados, catálogo {len(staged)} com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.955 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (615 links, 0 erros), auditoria-portal capas repetidas 0 nas novas (últimas 20: Sombrio+Gaivota 30%, Criciúma 0%, demais 70%). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-1500-20261230.py", "cidades/arroio-do-silva.html", "cidades/passo-de-torres.html",
          f"noticias/{SLUGS[0]}.html", f"noticias/{SLUGS[1]}.html",
          "images/balneario-arroio-silva-celesc-equipes-reveillon-20261230-limpo.webp",
          "images/balneario-arroio-silva-celesc-equipes-reveillon-20261230-og-limpo.jpg",
          "images/passo-de-torres-reveillon-abafadores-ruido-20261230-limpo.webp",
          "images/passo-de-torres-reveillon-abafadores-ruido-20261230-og-limpo.jpg",
          f"audios/{SLUGS[0]}.mp3", f"audios/{SLUGS[1]}.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1500-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "15h 30/12/2026: Celesc quatro equipes Reveillon Arroio e abafadores Passo de Torres (coletor 1023/1025)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
