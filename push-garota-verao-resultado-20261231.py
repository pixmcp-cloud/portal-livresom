import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "bb60dc26283ec8f9ff2e6588513967d6e336ede8"
SLUG = "balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv"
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
marker = "## 2026-12-31 09:37 (Brasília) — Garota Verão 93 FM 2026: resultado atualizado na mesma URL (Muse)"
assert marker not in local_log
entry = f"""{marker}
- Ordem do Maikon 09:36 com material dele (foto de vestido + texto fonte): matéria existente noticias/{SLUG}.html atualizada na MESMA URL com bloco datado hr09:37, texto reescrito nosso, assinatura Por Maikon Cristian — Portal LivreSom, sem crédito de autoria a terceiros; crédito @specknews só na foto e na Fonte GAROTAVERAO2026-03 no bloco final. Vencedora Estefany da Silva Cozza Idalencio (Passo de Torres, também Miss Popularidade), 2º Luciane Camile Carmazem, 3º Maria Vitória da Rosa Melo, melhor torcida Tainara Borges Tonetto, classificação em cards premium separados. Capa nova images/garota-verao-2026-vencedora-estefany-20261231.webp (foto de vestido inteira, fundo desfocado, OG 1200x630), áudio novo só do fato novo -v5 (50,4s, sino 3s + 1.15x, voz padrão Stalwart Gong conferida no retorno do TTS, mean -21,3/max -2,5 dB), player compacto exatamente 1, travas player antigo/código cru zeradas, dateModified 2026-12-31T09:37-03:00. Vídeo enviado NÃO embutido nem frame usado: vencedora menor de idade em traje de banho no material; usada somente a foto de vestido. Catálogo 661, Alpha fixada em 1º e matéria atualizada em 2º, feed regenerado, sitemap lastmod 2026-12-31, sitemap-news sem rejuvenescer matéria de 22/12. Validações saída zero: portal_identity PASS (1.974 páginas), editorial_municipal PASS (661, 0 regressões), verify_portal PASS, fonte_curta 659 links 0 erros. Sem mudança layout/identidade/feed. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml",
          "cidades/gaivota.html", "garota-verao-resultado-20261231.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v5.mp3",
          "images/garota-verao-2026-vencedora-estefany-20261231.webp",
          "images/garota-verao-2026-vencedora-estefany-20261231-og.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-garota-verao-resultado-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Garota Verao 93 FM 2026: resultado atualizado na mesma URL, Estefany vencedora",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
