import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "balneario-gaivota-arena-verao-gwp-aulas-gratuitas-surf-futevolei-volei-muay-thai-zumba"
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
marker = "## 2026-12-28 20:16 (Brasília) — Material do Maikon: Arena Verão GWP em Balneário Gaivota (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial após a coleta de lixo do Pimentel subir (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; Alpha fixada em 1º; sem restaurar local velho, sem force push). Material enviado pelo Maikon às 20:16, autoria do jornalista Jorge Pimentel (sem Luiz), foto redonda e @jorg.pimentel na divulgação; cinco artes oficiais enviadas em seguida.
- Matéria NOVA de Esporte noticias/{SLUG}.html (Balneário Gaivota): Arena Verão GWP Empreendimentos, Temporada 2027, aulas gratuitas em dois pontos — Arena da Terceira Avenida (rótula/Jonatã Imóveis), terças e quintas: ginástica 3ª idade 17h15-18h, muay thai 18h-19h, zumba 18h-19h; Arena da Praia (orla, final da Terceira Avenida): surf terças e quintas 9h-10h30 com inscrições pelo WhatsApp (48) 99695-9813 e vagas limitadas, futevôlei segundas e quartas 16h30-17h30, vôlei de praia segundas e quartas 17h30-18h30. Realização Secretaria Municipal de Esportes e Prefeitura.
- Cards premium modalidade/dia/hora/local separados, capa arte oficial geral da praia timbrada com a logo do Portal (-limpo, inteira com blur, conferida visualmente) + OG 1200x630 e galeria das outras quatro artes oficiais inteiras timbradas (Terceira Avenida, surf, futevôlei, vôlei), crédito arte oficial/divulgação. Áudio sino 3s + narração 1.15x voz Esporte avocado_v2:vdc_13210_pt_br conferida no retorno do TTS, 65,7s, player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fonte GAIVOTA2026-08 no bloco final, sem link de saída no corpo.
- feed.xml regenerado (50), sitemaps e lista municipal da Gaivota pelo gerador oficial, home-audio atualizado, catálogo 607 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.893 páginas), editorial_municipal PASS (607 registros, 0 regressões), verify_portal PASS, fonte_curta validar (498 links, 0 erros). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/gaivota.html",
          "arena-verao-gwp-20261228.py",
          f"noticias/{SLUG}.html",
          "images/gaivota-arena-verao-gwp-praia-20261228-limpo.webp",
          "images/gaivota-arena-verao-gwp-praia-20261228-og-limpo.jpg",
          "images/gaivota-arena-verao-gwp-terceira-avenida-20261228-limpo.webp",
          "images/gaivota-arena-verao-gwp-surf-20261228-limpo.webp",
          "images/gaivota-arena-verao-gwp-futevolei-20261228-limpo.webp",
          "images/gaivota-arena-verao-gwp-volei-praia-20261228-limpo.webp",
          f"audios/{SLUG}.mp3",
          "instagram/gaivota-arena-verao-20261228/gerar-cards.py",
          "instagram/gaivota-arena-verao-20261228/legenda.txt",
          "instagram/gaivota-arena-verao-20261228/card-01-capa-limpo.jpg",
          "instagram/gaivota-arena-verao-20261228/card-02-limpo.jpg",
          "instagram/gaivota-arena-verao-20261228/card-03-limpo.jpg",
          "instagram/gaivota-arena-verao-20261228/story-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-arena-verao-gwp-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "20:16 28/12/2026: Gaivota Arena Verao GWP aulas gratuitas (Pimentel)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
