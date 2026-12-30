import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "27ca8857267f1b54fdb880cfaa06d114e6caaa2b"
NOVO = "hugo-guilherme-mailing-lagoa-balneario-gaivota-23-janeiro-2027"
ALTERADOS = ["sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"]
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
assert novos == [NOVO] and sorted(alterados) == sorted(ALTERADOS), (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 19:00 (Brasília) — Edição das 19h: Hugo e Guilherme na Gaivota e cuidados com idosos no calor (coletor 1040–1041) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 18:21 de 30/12. Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemaps, home-audio e fontes-links idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- Item 1038 (DJ Marlon Borges hoje na Gaivota) SEGURADO: só veículo local, Prefeitura não confirmou apresentação de hoje (programação oficial de hoje é Garota Verão + Plano B) — retorno à noite para o desfecho. Item 1039 (Entreverão 2027 Araranguá) SEGURADO apurar: sem horário/preço/organizador confirmados além da pista do Portal Agora.
- Matéria NOVA de Evento noticias/{NOVO}.html (item 1041, Balneário Gaivota PRIORIDADE): Hugo e Guilherme no Mailing Lagoa no sábado, 23/01/2027, portões às 15h, ingressos pelo Guichê Web, classificação 16 anos, camarotes (48) 99951-1111 — detalhes conferidos na divulgação oficial da casa; preço por lote/setor sem cravar valor. Cards premium separados. Capa foto-realista inédita timbrada logo Portal (-limpo, conferida visualmente, legenda Imagem ilustrativa, 94 KB) + OG 1200x630. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 36,7s, mean -21,0/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte SHOW2026-02 só no final.
- Atualização mesma URL sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo (item 1040, Sombrio+Gaivota PRIORIDADE): cuidados com idosos no calor extremo confirmados na fonte primária Ministério da Saúde/Governo Federal (28/12) — líquidos regulares mesmo sem sede, ambiente fresco e ventilado, sinais de alerta e SAMU 192 em golpe de calor. Áudio novo só do fato novo -v14 voz Clima avocado_v2:vdc_5723 conferida no retorno do TTS (44,8s, mean -21,2/max -1,6 dB), Fonte TEMPO2026-48 no bloco final.
- feed.xml regenerado (50, primeira entrada = matéria das 19h), sitemaps atualizados, home-audio e lista municipal de Balneário Gaivota pelo gerador oficial, catálogo {len(staged)} com Alpha fixada em 1º, Hugo e calor antes do lixo de Araranguá e do CDL. Validações saída zero antes do push: portal_identity --check PASS (1.964 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (638 links, 0 erros), auditoria-portal últimas 20: Sombrio+Gaivota 20%, Criciúma 0%, demais 80%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-1900-20261230.py", "sync-check-edicao-1900-20261230.py", "cidades/gaivota.html",
          f"noticias/{NOVO}.html",
          "noticias/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo.html",
          "images/hugo-guilherme-mailing-lagoa-gaivota-20261230-limpo.webp",
          "images/hugo-guilherme-mailing-lagoa-gaivota-20261230-og-limpo.jpg",
          f"audios/{NOVO}.mp3",
          "audios/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo-v14.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1900-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "19h 30/12/2026: Hugo e Guilherme na Gaivota e idosos no calor (coletor 1040-1041)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
