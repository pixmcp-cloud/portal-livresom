import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUGS = ["bom-dia-amesc-2026-12-28",
         "balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"]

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

# --- reconciliação: local = main + só as 2 matérias da edição das 06h ---
remote_news = json.loads(fetch("noticias.json", head))
local_news = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(local_news) == len(remote_news) + 2, (len(local_news), len(remote_news))
assert [d["slug"] for d in local_news[:3]] == ["telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"] + SLUGS
assert local_news[3:] == remote_news[1:], "catalogo local diverge da main alem das 2 materias novas"
assert local_news[0] == remote_news[0], "Alpha fixada divergiu"

for nome in ["fontes-links.json", "home-audio.json"]:
    remote = json.loads(fetch(nome, head))
    local = json.loads((BASE / nome).read_text(encoding="utf-8"))
    # estrutura pode ser dict de dicts; exige superset sem alterar entradas existentes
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

remote_idx = fetch("index.html", head).decode("utf-8")
local_idx = (BASE / "index.html").read_text(encoding="utf-8")
import re
assert re.sub(r"Conteúdo atualizado em \d{2}/\d{2}/2026\.", "X", remote_idx) == \
       re.sub(r"Conteúdo atualizado em \d{2}/\d{2}/2026\.", "X", local_idx), "index diverge alem do rodape"
assert "Conteúdo atualizado em 28/12/2026." in local_idx

remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 06:00 (Brasília) — Edição regional das 06h: Bom Dia AMESC + Gaivota 31 anos (Muse)"
assert marker not in remote_log, "edicao ja registrada na main"
entry = f"""{marker}
- Retomada e conclusão da edição das 06h de 28/12/2026, que havia dado timeout antes do push: material já pronto localmente foi publicado sem regerar (reconciliação com a main {head[:12]}: catálogo local = main + 2 matérias, Alpha fixada intacta, fontes-links/home-audio superset sem divergência, index só com rodapé "Conteúdo atualizado em 28/12/2026").
- Matéria do jornalista Maikon — Bom Dia AMESC 28/12 (noticias/bom-dia-amesc-2026-12-28.html, 06:00, logo depois da Alpha fixada): Defesa Civil SC previsão nº 362/2026 das 5h (sol entre nuvens, temporal isolado à tarde, 24–28°C; terça 29 chuva a qualquer momento 28–32°C), INMET amarelo até terça 23h59, Celesc sem balanço novo (mantido 27/12 19h45: Regional Criciúma 179, Gaivota 1, Sombrio 40), BR-101 Sul melhores horários antes das 7h e depois das 19h, Gaivota atendimento normal hoje. Capa premium com data grande, cards premium separados, áudio sino 3s + 1.15x, Fontes TEMPO2026-30/BR1012026-03/GAIVOTA2026-04.
- Matéria do jornalista Maikon — Balneário Gaivota faz 31 anos nesta terça (29) com bolo de 31 metros na Beira-Mar (noticias/balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro.html), fonte primária Prefeitura da Gaivota, programação gratuita 29–31/12, capa foto-realista inédita conferida, áudio padrão, Fonte GAIVOTA2026-04.
- feed.xml regenerado (1ª entrada = Bom Dia), sitemaps e listas municipais de Sombrio/Gaivota atualizados, home-audio com as 2 matérias. Validações saída zero antes do push: portal_identity --check (1.857 páginas), editorial_municipal (588 registros, 0 regressões), verify_portal; travas de player antigo e código cru zeradas nas 2 páginas, exatamente um portal:audio em cada. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")

files = {}
for f in ["noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml", "index.html",
          "home-audio.json", "fontes-links.json", "cidades/gaivota.html", "cidades/sombrio.html",
          "edicao-06h-20261228.py"]:
    files[f] = (BASE / f).read_bytes()
for s in SLUGS:
    files[f"noticias/{s}.html"] = (BASE / f"noticias/{s}.html").read_bytes()
    files[f"images/{s}.webp"] = (BASE / f"images/{s}.webp").read_bytes()
    files[f"images/{s}-og.jpg"] = (BASE / f"images/{s}-og.jpg").read_bytes()
    files[f"audios/{s}.mp3"] = (BASE / f"audios/{s}.mp3").read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-06h-20261228.py"] = Path(__file__).read_bytes()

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
    "message": "Edição 06h 28/12/2026: Bom Dia AMESC + Balneário Gaivota 31 anos (retomada pós-timeout, sem regerar)",
    "tree": newtree["sha"], "parents": [head]})
assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
