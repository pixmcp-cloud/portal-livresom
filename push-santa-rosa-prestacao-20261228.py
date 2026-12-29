import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro"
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
remote = json.loads(fetch("noticias.json", head))
local = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "local", len(local), "novos", novos, "alterados", alterados)
assert novos == [SLUG] and alterados == [], (novos, alterados)
assert local[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 21:29 (Brasília) — Material do Maikon: Santa Rosa do Sul, prestação de contas de 2026 e R$ 10 milhões em ordens de serviço (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; Alpha fixada em 1º; sem restaurar local velho, sem force push). Material enviado pelo Maikon às 21:29, convite à imprensa da Assessoria de Comunicação da Prefeitura de Santa Rosa do Sul, com duas artes oficiais.
- Matéria NOVA de Cidade noticias/{SLUG}.html (Santa Rosa do Sul), da redação do Portal: prestação de contas do exercício de 2026 nesta terça (29), às 16h, no auditório da Prefeitura, com entrega de ordens de serviço que somam R$ 10 milhões — Programa Estrada Boa Rural Etapa 1 (Vila Bitencourt, Lageado e Peroba) e Parque Industrial (pavimentação e construção de cinco pavilhões).
- Cards premium data/hora/local/obras separados, capa arte oficial do convite inteira timbrada com a logo do Portal (-limpo, conferida visualmente) + OG 1200x630 e galeria da arte oficial das ordens de serviço inteira timbrada, crédito arte oficial/divulgação. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 45,9s, player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fonte SANTAROSA2026-01 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps e lista municipal de Santa Rosa do Sul pelo gerador oficial, home-audio atualizado, catálogo 610 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.896 páginas), editorial_municipal PASS (610 registros, 0 regressões), verify_portal PASS, fonte_curta validar (502 links, 0 erros). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/santa-rosa-do-sul.html",
          "santa-rosa-prestacao-contas-20261228.py",
          f"noticias/{SLUG}.html",
          "images/santa-rosa-do-sul-prestacao-contas-2026-convite-20261228-limpo.webp",
          "images/santa-rosa-do-sul-prestacao-contas-2026-convite-20261228-og-limpo.jpg",
          "images/santa-rosa-do-sul-ordens-servico-10-milhoes-20261228-limpo.webp",
          f"audios/{SLUG}.mp3",
          "instagram/santa-rosa-prestacao-20261228/gerar-cards.py",
          "instagram/santa-rosa-prestacao-20261228/legenda.txt",
          "instagram/santa-rosa-prestacao-20261228/card-01-capa-limpo.jpg",
          "instagram/santa-rosa-prestacao-20261228/card-02-limpo.jpg",
          "instagram/santa-rosa-prestacao-20261228/card-03-limpo.jpg",
          "instagram/santa-rosa-prestacao-20261228/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-santa-rosa-prestacao-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "21:29 28/12/2026: Santa Rosa do Sul prestacao de contas 2026 e R$ 10 milhoes em ordens de servico",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
