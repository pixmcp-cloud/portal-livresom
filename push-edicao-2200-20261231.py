import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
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
staged = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}; sslugs = {d["slug"]: d for d in staged}
novos = [d["slug"] for d in staged if d["slug"] not in rslugs]
faltando = [s for s in rslugs if s not in sslugs]
alterados = [s for s in sslugs if s in rslugs and sslugs[s] != rslugs[s]]
print("remote", len(remote), "staged", len(staged), "novos", novos, "faltando", faltando, "alterados", alterados)
assert not novos and not faltando and alterados == [SLUG], (novos, faltando, alterados)
assert staged[0] == remote[0]
remote_fontes = json.loads(fetch("fontes-links.json", head))
local_fontes = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
assert "REVEILLON2026-12" not in remote_fontes["links"]
remote_fontes["links"]["REVEILLON2026-12"] = local_fontes["links"]["REVEILLON2026-12"]
merged_fontes = (json.dumps(remote_fontes, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-31 22:00 (Brasília) — Edição das 22h: movimento do Réveillon de Torres atualizado na mesma URL (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor 21:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-REGRAS, sitemaps, home-audio, fontes-links e cidades idênticos aos remotos por blob SHA; 669 registros, Alpha fixada primeiro; LOG-MESTRE local divergia por trabalho simultâneo e foi mesclado sobre o remoto no push, sem restaurar local velho e sem force push). Sem urgência indispensável nova na AMESC.
- Item 1080 ATUALIZADO na MESMA URL noticias/{SLUG}.html, sem matéria nova: bloco datado hr22:00 com o movimento da Praia Grande ganhando público para a virada, em registro das 20h57 atribuído ao @torreseuamoeucuido, sem estimar público; programação (Banda dos 80 às 22h, fogos sem estampido à meia-noite, Paralamas à 00h15, acesso livre) e bloqueios até as 8h de 01/01 já publicados e mantidos. Cards premium separados (onde/registro/programação/trânsito), áudio novo só do fato novo -v9, sino 3s + narração 1.15x voz Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 35,1s, mean -20,7/max -1,6 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte REVEILLON2026-12 só no bloco final, dateModified 2026-12-31T22:00-03:00.
- Catálogo {len(staged)} com Alpha fixada em 1º, feed.xml regenerado (50), sitemap-news podado (31 mantidas, sem duplicadas/futuras), home-audio atualizado, finalização municipal com derivado cidades/torres.html. Validações saída zero antes do push: portal_identity --check PASS (1.989 páginas), editorial_municipal PASS (669 registros, 0 regressões), verify_portal PASS (669 registros, 673 páginas), fonte_curta validar (689 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 45%, Criciúma 0%, demais 55%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram só @portallivresom maior em limite diário 429: slug em fila sem regerar nem insistir; menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "sitemap-news.xml",
          "edicao-2200-20261231.py", "cidades/torres.html",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v9.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["fontes-links.json"] = merged_fontes
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-2200-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "22h 31/12/2026: movimento do Reveillon de Torres as 20h57 atualizado na mesma URL",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
print("OK push")
