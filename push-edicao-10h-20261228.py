import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "turvo-8124-faltas-consultas-saude-2026-como-desmarcar"

def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data:
        r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=300) as x:
            return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try:
            return e.code, read_json_response(e)
        except Exception:
            return e.code, {}

def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}")
    assert st == 200, (f, st)
    if c.get("content"):
        return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}")
    assert st == 200, (f, st)
    return base64.b64decode(b["content"])

st, ref = req("GET", API + "/git/ref/heads/main")
head = ref["object"]["sha"]
print("main", head)

remote_news = json.loads(fetch("noticias.json", head))
local_news = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(local_news) == len(remote_news) + 1, (len(local_news), len(remote_news))
assert [d["slug"] for d in local_news[:2]] == ["telemensagem-alpha-homenagem-ao-vivo-criancas-amesc", SLUG]
assert local_news[2:] == remote_news[1:], "catalogo local diverge da main alem da materia nova"
assert local_news[0] == remote_news[0], "Alpha fixada divergiu"

for nome in ["fontes-links.json", "home-audio.json"]:
    remote = json.loads(fetch(nome, head))
    local = json.loads((BASE / nome).read_text(encoding="utf-8"))
    def achata(d, prefixo=""):
        out = {}
        if isinstance(d, dict):
            for k, v in d.items():
                out.update(achata(v, prefixo + "/" + str(k)))
        else:
            out[prefixo] = d
        return out
    ra, la = achata(remote), achata(local)
    divergentes = [k for k in ra if k in la and ra[k] != la[k]]
    removidas = [k for k in ra if k not in la]
    print(nome, "remoto", len(ra), "local", len(la), "divergentes", divergentes[:5], "removidas", removidas[:5])
    assert not divergentes and not removidas, nome

remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 10:00 (Brasília) — Edição horária das 10h: Turvo registra 8.124 faltas em consultas de saúde em 2026 (Muse)"
assert marker not in remote_log, "edicao ja registrada na main"
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, fontes-links.json, home-audio.json, feed.xml, sitemaps, index.html e brasil-mundo.json idênticos aos remotos; catálogo 588, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta horária lida até as 09:21 (item 890) e DMs dos dois Instagram do Portal sem mensagem nova (checagem das 09h21, sem Reel novo da Mari Machado).
- Matéria do jornalista Maikon — Turvo registra 8.124 faltas em consultas de saúde em 2026; veja como desmarcar e liberar a vaga (noticias/{SLUG}.html, 10:00, logo depois da Alpha fixada): 5.441 faltas médicas, 2.683 odontológicas e 2.333 com especialista apresentadas no mesmo balanço pela Prefeitura de Turvo (Instagram oficial, 28/12 às 08h48, legenda conferida na íntegra); contexto do Balanço da Saúde 2026 (55.814 consultas médicas, 5.923 odontológicas, 74.837 exames, 480 de telemedicina); serviço completo (onde/quando/gratuito/como avisar a unidade). Cards premium separados, capa foto real inédita da ESF I São Luís de Turvo (Portal Litoral Sul/divulgação, conferida visualmente, WebP 64 KB + OG 1200×630), áudio sino 3s + narração 1.15x na voz de Saúde (avocado_v2:qvd_03311 conferida no retorno do TTS, 140,6s), player compacto via meta portal:audio exatamente 1, Fontes TURVO2026-04/05 no bloco final, sem link de saída no corpo.
- Decisões da edição: itens 887 (Gaivota atendimento normal hoje), 888 (BR-101/Motiva na virada) e 889 (limpeza da orla do Morro dos Conventos) já publicados/atualizados — sem duplicar; pendências 875/876/877/878/882/883/885 seguem em apuração sem confirmação primária nova nas buscas desta hora (morte em trilha em Jacinto Machado, criança atropelada em Turvo e criança ferida com rojão em Criciúma sem nota oficial localizada); escolta da PRF a menino de Criciúma para transplante em Porto Alegre (27/12) só em veículos secundários, sem fonte primária localizada — em apuração, não publicada. Sombrio e Balneário Gaivota sem fato novo verificado nesta hora além do já publicado no Bom Dia AMESC.
- feed.xml regenerado (50, 1ª entrada = matéria de Turvo), sitemaps e lista municipal de Turvo atualizados pelo gerador oficial, home-audio com a matéria. Validações saída zero antes do push: portal_identity --check PASS (1.861 páginas), editorial_municipal PASS (589 registros, 0 regressões), verify_portal PASS, fonte_curta validar (433 links, 0 erros), auditoria-portal sem capa repetida nova (últimas 20: Sombrio+Gaivota 55%, Criciúma 5%, demais 40%); travas de player antigo e código cru zeradas na página nova. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")

files = {}
for f in ["noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml",
          "home-audio.json", "fontes-links.json", "cidades/turvo.html",
          "edicao-10h-20261228.py", "sync-check-edicao-1000-20261228.py"]:
    files[f] = (BASE / f).read_bytes()
files[f"noticias/{SLUG}.html"] = (BASE / f"noticias/{SLUG}.html").read_bytes()
files[f"images/{SLUG}.webp"] = (BASE / f"images/{SLUG}.webp").read_bytes()
files[f"images/{SLUG}-og.jpg"] = (BASE / f"images/{SLUG}-og.jpg").read_bytes()
files[f"audios/{SLUG}.mp3"] = (BASE / f"audios/{SLUG}.mp3").read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-10h-20261228.py"] = Path(__file__).read_bytes()

st, commit_info = req("GET", f"{API}/git/commits/{head}")
tree_sha = commit_info["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs",
                   {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, newtree = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree})
assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edição 10h 28/12/2026: Turvo registra 8.124 faltas em consultas de saúde em 2026",
    "tree": newtree["sha"], "parents": [head]})
assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
