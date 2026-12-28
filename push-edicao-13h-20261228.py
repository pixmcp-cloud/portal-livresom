import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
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
assert len(local) == len(remote) == 596
diff = [l["slug"] for l, r in zip(local, remote) if l != r]
assert diff == [SLUG], diff
assert local[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 13:00 (Brasília) — Edição horária das 13h: aviso nº 230/2026 atualiza a matéria do tempo (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; catálogo 596, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta horária lida até as 12:21 (itens 901–904), decisões seguidas sem refazer a varredura inteira; busca complementar Sombrio/Gaivota sem fato novo além da coleta.
- Item 902 PUBLICADO como atualização na mesma URL da matéria do jornalista Maikon das 12h (noticias/{SLUG}.html): bloco "Atualização — 28/12/2026, às 13h00" com o aviso nº 230/2026 da Defesa Civil SC (elaborado às 10h25, meteorologistas Pedro Souza e Eduardo Cho-Luck, confirmado na página oficial; temporais isolados de segunda 28 a quarta 30, risco moderado nas áreas em amarelo e baixo nas verdes para destelhamentos, danos na rede elétrica, queda de galhos/árvores e alagamentos, tardes/noites, todas as regiões incluindo o sul; sem afirmar a cor do mapa para Sombrio/Gaivota), validade explícita, SMS CEP 40199, emergências 199/193, card premium do aviso somado aos cards existentes, Fonte TEMPO2026-34 no bloco final, áudio novo -v2.mp3 só com o fato novo (sino 3s + 1.15x, voz Clima avocado_v2:vdc_5723 conferida no TTS, 79,6s), player compacto exatamente 1, dateModified 13h00. Título, slug, data/hora originais e capa preservados.
- Itens 901 (choque em quiosque na Gaivota, só relato em vídeo), 903 (idosa acamada em Criciúma, só Sulinfoco) e 904 (investimento SC, sem recorte AMESC) seguem em apuração para as 15h — não publicados, sem duplicar e sem inventar para preencher a hora. Sem matéria nova nesta edição, sem carrossel/story novo (atualização de matéria já divulgada às 12h nas duas contas; story das 12h segue na fila pronta por limite 429), sem Reel nesta rotina e sem texto novo de canal do WhatsApp.
- feed.xml regenerado (50), listas municipais pelo gerador oficial, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.874 páginas), editorial_municipal PASS (596 registros, 0 regressões), verify_portal PASS, fonte_curta validar (453 links, 0 erros), auditoria-portal sem capa repetida (últimas 20: Sombrio+Gaivota 50%, Criciúma 0%, demais 50%); travas de player antigo e código cru zeradas. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "cidades/sombrio.html", "cidades/gaivota.html",
          "edicao-13h-20261228.py", "sync-check-edicao-1300-20261228.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v2.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-13h-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edição 13h 28/12/2026: aviso 230/2026 da Defesa Civil atualiza matéria do tempo de Sombrio/Gaivota",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
