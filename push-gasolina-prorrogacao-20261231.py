import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "0aaea9255d0ed10d4729e9f7ec0de7b5aa660512"
SLUG = "gasolina-sem-imposto-federal-ate-quinta-31-dezembro-preco-pode-subir-janeiro"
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
marker = "## 2026-12-31 18:00 (Brasília) — Brasil e Mundo: desoneração da gasolina prorrogada até 31/01/2027 (Decreto 13.226), matéria atualizada na mesma URL (Muse)"
assert marker not in local_log
entry = f"""{marker}
- Checagem ordenada pelo Maikon às 09:28 de 31/12 sobre prorrogação da desoneração que vencia hoje (Decreto 13.200/2026): prorrogação CONFIRMADA em fonte primária — Decreto 13.226, de 30/12/2026, publicado no DOU de 31/12; texto no Planalto fixa a Cide da gasolina zerada de 10/10/2026 até 31/01/2027. Ministério da Fazenda via Reuters e UOL Economia: desconto na gasolina A cai de R$ 0,89 para R$ 0,79/litro em janeiro (PIS/Cofins voltam em parte, cerca de R$ 0,10/litro), etanol hidratado segue com PIS/Cofins zerados, impacto fiscal estimado de R$ 1,78 bilhão.
- Matéria atualizada na MESMA URL brasil-e-mundo/{SLUG}.html, sem matéria nova e fora do feed AMESC/RSS: título/subtítulo novos, bloco datado das 18h de 31/12 abrindo o corpo, cards premium novos (prorrogado até 31/01, R$ 0,79, volta de cerca de R$ 0,10, etanol sem mudança), texto original preservado abaixo como histórico, dateModified 18:00, catálogo brasil-mundo.json e card da área atualizados, sitemap lastmod 2026-12-31.
- Áudio novo só do fato novo {SLUG}-v2.mp3, sino 3s + narração 1.15x voz Astonished Cello avocado_v2:vd2_suave_cello conferida no retorno do TTS, 50,2s, mean -21,8/max -2,5 dB, player compacto único via meta portal:audio exatamente 1. Fontes COMBUSTIVEL2026-04/05/06 só no bloco final. Assinatura Por Maikon Cristian.
- Base sincronizada com a main oficial {head[:12]} antes de editar, sem restaurar local velho e sem force push. Validações saída zero antes do push: portal_identity --check PASS (1.983 páginas), editorial_municipal PASS (0 regressões), fonte_curta validar (677 links, 0 erros). Sem mudança de layout/identidade/feed, sem gastos. Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (local_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in [f"brasil-e-mundo/{SLUG}.html", f"audios/{SLUG}-v2.mp3", "brasil-mundo.json",
          "brasil-e-mundo.html", "fontes-links.json", "sitemap.xml",
          "gasolina-prorrogacao-20261231.py"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-gasolina-prorrogacao-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Brasil e Mundo 31/12/2026 18h: desoneracao gasolina prorrogada ate 31/01/2027 (Decreto 13.226), mesma URL",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
