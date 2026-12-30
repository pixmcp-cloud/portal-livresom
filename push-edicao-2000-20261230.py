import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "7509e6ccd38a76ba35abc8fdcd505a8df7a9a220"
NOVO = "celesc-regional-criciuma-35-unidades-sem-energia-sombrio-4-morro-cipo-30-dezembro-1942"
ALTERADOS = []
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
marker = "## 2026-12-30 20:00 (Brasília) — Edição das 20h: boletim Celesc das 19h42, 35 sem energia na Regional Criciúma e 4 em Sombrio (coletor 1043) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): item 1043, boletim diário da Celesc autorizado pelo Maikon, painel oficial Informa Celesc das 19h42 de 30/12 consultado às 19h44–19h45. Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemaps, home-audio, fontes-links e cidades/sombrio idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- Matéria NOVA de Cidade noticias/{NOVO}.html (Sombrio PRIORIDADE): 35 unidades sem energia na Regional Criciúma às 19h42, todas acidentais — 31 em Criciúma e 4 em Sombrio, todas no Morro do Cipó; Gaivota e demais AMESC fora da tabela nesta consulta (não é zero, outras distribuidoras não cobertas); estado 21.703 sem energia (21.628 acidentais + 75 programadas) de 3.912.780, Lages 14.352; ontem 19h42 regional tinha 4, todas em Sombrio, sem afirmar continuidade. Cards premium separados, validade explícita (retrato das 19h42, pode mudar), causa/prazo não afirmados. Capa card de utilidade inédito com os números (-limpo, conferida visualmente, 62 KB) + OG 1200x630. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 48,5s, mean -21,1/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte CELESC2026-27 só no final.
- Itens 1038/1039/1042 e 1027/1031 seguem apurar/segurados conforme coletor, sem fato novo oficial nesta hora.
- feed.xml regenerado (50, primeira entrada = matéria das 20h), sitemaps atualizados (news 48h, 55 entradas), home-audio e listas municipais de Sombrio e Criciúma pelo gerador oficial, catálogo {len(staged)} com Alpha fixada em 1º e matéria das 20h logo depois. Validações saída zero antes do push: portal_identity --check PASS (1.965 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (643 links, 0 erros), auditoria-portal últimas 20: Sombrio+Gaivota 25%, Criciúma 0%, demais 75%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-2000-20261230.py", "sync-check-edicao-2000-20261230.py", "cidades/sombrio.html", "cidades/criciuma.html",
          f"noticias/{NOVO}.html",
          "images/energia-celesc-regional-criciuma-35-sombrio-4-20261230-1942-limpo.webp",
          "images/energia-celesc-regional-criciuma-35-sombrio-4-20261230-1942-og-limpo.jpg",
          f"audios/{NOVO}.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-2000-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "20h 30/12/2026: boletim Celesc 19h42, 35 sem energia na Regional Criciuma, 4 em Sombrio (coletor 1043)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
