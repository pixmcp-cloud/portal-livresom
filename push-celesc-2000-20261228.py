import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x:
            return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st == 200, (f, st)
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]
print("main", head)
remote = json.loads(fetch("noticias.json", head))
local = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
print("remoto", len(remote), "local", len(local))
assert len(remote) == 604 and len(local) == 605, (len(remote), len(local))
assert local[0] == remote[0]
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("novos", novos, "alterados", alterados)
assert novos == ["balneario-gaivota-sombrio-celesc-139-58-unidades-sem-energia-segunda-28-dezembro"], novos
assert alterados == [], alterados
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 20:00 (Brasília) — Celesc: Gaivota 139 e Sombrio 58 unidades sem energia; Regional Criciúma 1.777 (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Boletim diário autorizado pelo Maikon, recebido por e-mail (contato@livresom.com, consulta da LIA) para a edição das 20h: painel oficial da Celesc de 28/12/2026 às 19h42. Decisão editorial: matéria NOVA do dia, sem duplicar nem alterar a matéria de 27/12 (a mais recente da Celesc no feed): noticias/balneario-gaivota-sombrio-celesc-139-58-unidades-sem-energia-segunda-28-dezembro.html — Balneário Gaivota 139 unidades consumidoras sem energia, todas na Praia Jardim Ultramar; Sombrio 58, todas na Vila Boa Esperança; Regional Criciúma 1.777, todas em desligamentos acidentais, com Araranguá 1.446, Maracajá 99 e Criciúma 35 (soma dos municípios exibidos = 1.777). Comparativo com 27/12 às 19h45: regional 179 → 1.777, Gaivota 1 → 139, Sombrio 40 → 58. Área de concessão da Celesc: 5.807 unidades sem energia (5.792 acidentais e 15 programadas), 0,15% de 3.912.511. Sem inferir causa, previsão de restabelecimento, continuidade do evento de sábado nem situação de cooperativas; municípios não exibidos no detalhamento não tratados como zero. Serviço 0800 048 0196, Defesa Civil 199 e Bombeiros 193. Fonte citada em texto no corpo e bloco Fontes no final com CELESC2026-24 (painel oficial celgeoweb.celesc.com.br), sem link de saída no meio do texto.
- Cards premium separados por município/regional/serviço, capa inédita de utilidade pública com os números das 19h42 conferida visualmente (WebP 1200×675 + OG 1200×630), áudio só do balanço novo (sino 3s + locução imediata a 1.15x, voz Serviço avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 82,3s), player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas no HTML novo.
- Base sincronizada com a main oficial `94a6fee57482` antes de editar (noticias.json, feed.xml, sitemaps, fontes-links.json, home-audio.json, Log Mestre, Log de Regras, index.html e AGENTS.md idênticos aos remotos por hash de blob; catálogo 604, Alpha fixada em 1º; sem restaurar local velho, sem force push). feed.xml regenerado (50, primeira entrada = matéria da Celesc), sitemaps atualizados, listas municipais de Gaivota, Sombrio, Araranguá, Maracajá e Criciúma pelo finalizador oficial, home-audio atualizado, catálogo 605 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.888 páginas), editorial_municipal PASS (605 registros, 0 regressões), verify_portal PASS, fonte_curta validar (489 links, 0 erros), auditoria-portal saída zero (últimas 20: Sombrio+Gaivota 45%, Criciúma 5%, demais 50%). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem redes sociais nesta tarefa, sem gastos. Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
slug = "balneario-gaivota-sombrio-celesc-139-58-unidades-sem-energia-segunda-28-dezembro"
capa = "energia-amesc-celesc-gaivota-139-sombrio-58-regional-1777-20261228-1942"
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/ararangua.html",
          "cidades/criciuma.html", "cidades/gaivota.html", "cidades/maracaja.html",
          "cidades/sombrio.html", "celesc-2000-20261228.py",
          "sync-check-celesc-2000-20261228.py",
          f"noticias/{slug}.html", f"images/{capa}.webp", f"images/{capa}-og.jpg",
          f"audios/{slug}.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-celesc-2000-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Celesc 19h42 28/12/2026: Gaivota 139 e Sombrio 58 unidades sem energia; Regional Criciuma 1.777 (edicao 20h)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
