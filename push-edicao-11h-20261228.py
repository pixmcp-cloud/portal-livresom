import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUGS = ["sombrio-balneario-gaivota-conta-agua-esgoto-impostos-marco-2027",
         "balneario-gaivota-praiano-futsal-futebol-areia-janeiro-2027",
         "timbe-do-sul-pavimentacao-vila-nova-asfalto-fevereiro-2027",
         "torres-operacao-pe-na-areia-carrinhos-comercio-ilegal-orla"]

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
assert len(local_news) == len(remote_news) + 4, (len(local_news), len(remote_news))
assert [d["slug"] for d in local_news[:5]] == ["telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"] + SLUGS
assert local_news[5:] == remote_news[1:], "catalogo local diverge da main alem das materias novas"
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
marker = "## 2026-12-28 11:00 (Brasília) — Edição horária das 11h: conta de água, praianos da Gaivota, Vila Nova e Pé na Areia (Muse)"
assert marker not in remote_log, "edicao ja registrada na main"
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, fontes-links.json, home-audio.json, feed.xml, sitemaps, index.html e brasil-mundo.json idênticos aos remotos; catálogo 589, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta horária lida até as 10:21 (itens 891–897) e legendas oficiais dos itens publicados conferidas na íntegra no Instagram; DMs dos dois Portal sem mensagem nova na checagem das 10h21, sem Reel novo da Mari Machado.
- Matérias do jornalista Maikon, Sombrio e Balneário Gaivota primeiro: (1) conta de água e esgoto de Sombrio e Balneário Gaivota com mudança de impostos só em 1º de março de 2027 (noticias/{SLUGS[0]}.html, cidades_keys sombrio+gaivota; Sombrio Saneamento Deliberação ARIS 081/2026 e Gaivota Saneamento 080/2026, decisão do STF atribuída às concessionárias; jan/fev tabela atual, CBS separada a partir de março, telefones de serviço); (2) Praiano de Futsal da Gaivota abre em 4 de janeiro às 19h (antecipado dos 06/01 da programação do verão) e Futebol de Areia em 9 de janeiro (noticias/{SLUGS[1]}.html; Prefeitura/SME, grupos e primeiras rodadas, tabelas no portal da SME); (3) pavimentação da Vila Nova, Timbé do Sul, na terraplanagem com asfalto previsto para fevereiro (noticias/{SLUGS[2]}.html; 4,7 km Vila Nova–Vila Marchesini, Líder Pavimentação, Estrada Boa Rural, fala do prefeito Vilmar Maffiolette); (4) Operação Pé na Areia em Torres apreendeu mais de 10 carrinhos em 25–26/12 (noticias/{SLUGS[3]}.html; Diretoria de Fiscalização, Guarda, Vigilância, Obras e Brigada Militar, drone, alvará e Selo Vendedor Legal).
- Cards premium separados em cada matéria, capas foto real inédita conferidas visualmente (estação Sombrio Saneamento/divulgação; Praiano de Futsal Banlek/divulgação de edição anterior; estrada da Vila Nova SC Extremo Sul/divulgação de fase anterior; fiscalização na orla Prefeitura de Torres/divulgação de operação anterior — legendas identificam arquivo/divulgação), WebP ≤120 KB + OG 1200×630, áudios sino 3s + narração 1.15x (Serviço/Cidades avocado_v2:vdc_5723_pt_br_2324b424 e Esporte avocado_v2:vdc_13210_pt_br conferidas no retorno do TTS; 123,1s/164,0s/86,9s/86,3s), player compacto via meta portal:audio exatamente 1, Fontes SANEAMENTO2026-01/02, PRAIANO2027-01/02, TIMBE2026-01 e TORRES2026-06 no bloco final, sem link de saída no corpo.
- Decisões da edição: itens 895 (Areias Claras, só veículo local, sem outro lado), 896 (MEI, Brasil e Mundo) e 897 (PCSC Jacinto Machado sem data confirmada) seguem em apuração, não publicados; pendências anteriores sem confirmação primária nova. Itens 891–894 marcados PUBLICADO no arquivo de coleta.
- feed.xml regenerado (50, 1ª entrada = conta de água), sitemaps e listas municipais de Sombrio, Gaivota, Timbé do Sul e Torres pelo gerador oficial, home-audio com as 4 matérias. Validações saída zero antes do push: portal_identity --check PASS (1.868 páginas), editorial_municipal PASS (593 registros, 0 regressões), verify_portal PASS, fonte_curta validar (439 links, 0 erros), auditoria-portal sem capa repetida nova (últimas 20: Sombrio+Gaivota 55%, Criciúma 5%, demais 40%); travas de player antigo e código cru zeradas nas 4 páginas. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")

files = {}
for f in ["noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml",
          "home-audio.json", "fontes-links.json",
          "cidades/sombrio.html", "cidades/gaivota.html",
          "cidades/timbe-do-sul.html", "cidades/torres.html",
          "edicao-11h-20261228.py", "sync-check-edicao-1100-20261228.py"]:
    files[f] = (BASE / f).read_bytes()
for slug in SLUGS:
    files[f"noticias/{slug}.html"] = (BASE / f"noticias/{slug}.html").read_bytes()
    files[f"images/{slug}.webp"] = (BASE / f"images/{slug}.webp").read_bytes()
    files[f"images/{slug}-og.jpg"] = (BASE / f"images/{slug}-og.jpg").read_bytes()
    files[f"audios/{slug}.mp3"] = (BASE / f"audios/{slug}.mp3").read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-11h-20261228.py"] = Path(__file__).read_bytes()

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
    "message": "Edição 11h 28/12/2026: conta de água Sombrio/Gaivota, praianos da Gaivota, Vila Nova e Pé na Areia",
    "tree": newtree["sha"], "parents": [head]})
assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
