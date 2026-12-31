import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "8415415e64b0e640174cc552031ec786a707c11d"
SLUG = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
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
assert novos == [] and alterados == [SLUG], (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
local_log = (BASE / "LOG-MESTRE-PORTAL.md").read_text(encoding="utf-8")
# preservar entrada local das 20:20 (Instagram) ausente na main, sem apagar a auditoria LIA remota
marker_ig = "## 2026-12-30 20:20 — Instagram: cards sem foto na menor arquivados + regra nova da menor"
if marker_ig not in remote_log and marker_ig in local_log:
    trecho = local_log[local_log.index(marker_ig):].strip()
    remote_log = remote_log.rstrip("\n") + "\n\n" + trecho + "\n"
    print("entrada local 20:20 preservada no merge do Log")
marker = "## 2026-12-30 21:00 (Brasília) — Edição das 21h: nuvens em Sombrio e temporais até a madrugada (coletor 1045) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor 20:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-REGRAS, sitemap.xml, home-audio, fontes-links e cidades/sombrio idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; Log Mestre e sitemap-news divergiam por auditoria LIA das 20:08 na main — reconciliados sem apagar trabalho alheio, entrada local das 20:20 preservada; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- Item 1044 (motociclista ferido na Rodovia José Tiscoski por volta das 18h, pista do 2linhas.com) SEGURADO apurar: busca web nesta hora não localizou confirmação primária (PMRv/Bombeiros/SAMU) de gravidade, atendimento ou interdição — não publicar sem confirmar, retorno na próxima coleta. Itens 1038/1039/1042 e 1027/1031 seguem apurar/segurados; Garota Verão (1009) em andamento desde as 20h, desfecho ainda não divulgado.
- Atualização mesma URL noticias/{SLUG}.html (item 1045, Sombrio+Gaivota PRIORIDADE): nuvens de aspecto imponente no céu de Sombrio no fim da tarde desta quarta (30), registros em direção ao litoral e ao centro segundo o 2linhas.com, fotos creditadas a Romildo Black (foto não copiada sem autorização; capa existente mantida). Aviso oficial conferido na fonte primária Defesa Civil SC nº 231/2026 das 9h (temporais até o início da madrugada de quinta 31, risco moderado a alto, raios/rajadas/granizo), com validade explícita e emergências 199/193. Cards premium separados. Áudio novo só do fato novo -v15, sino 3s + narração 1.15x voz Clima avocado_v2:vdc_5723 conferida no retorno do TTS, 47,9s, mean -20,9/max -1,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte TEMPO2026-49 só no final.
- feed.xml regenerado (50; primeira entrada segue a matéria das 20h da Celesc, pois atualização não muda a data original), sitemap-news 48h com 52 entradas (vencidas retiradas, Celesc das 20h presente), home-audio atualizado, catálogo {len(staged)} com Alpha fixada em 1º e tempo atualizado logo depois. Validações saída zero antes do push: portal_identity --check PASS (1.968 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (644 links, 0 erros), auditoria-portal últimas 20: Sombrio+Gaivota 25%, Criciúma 0%, demais 75%, capas repetidas 0. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram em fila 429 do dia — slug em fila sem regerar, só @portallivresom maior; menor só emergência. Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-2100-20261230.py", "sync-check-edicao-2100-20261230.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v15.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-2100-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "21h 30/12/2026: nuvens em Sombrio, temporais ate a madrugada (coletor 1045); 1044 segurado sem confirmacao primaria",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
