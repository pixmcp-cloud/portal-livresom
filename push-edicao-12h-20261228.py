import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUGS = ["sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo",
         "santa-catarina-60-feminicidios-2026-como-denunciar-violencia-mulher"]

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
assert len(local_news) == len(remote_news) + 2, (len(local_news), len(remote_news))
assert [d["slug"] for d in local_news[:3]] == ["telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"] + SLUGS
assert local_news[3:] == remote_news[1:], "catalogo local diverge da main alem das materias novas"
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
marker = "## 2026-12-28 12:00 (Brasília) — Edição horária das 12h: calor de quarta e virada em Sombrio/Gaivota e 60 feminicídios em SC (Muse)"
assert marker not in remote_log, "edicao ja registrada na main"
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, fontes-links.json, home-audio.json, feed.xml, sitemaps, index.html e brasil-mundo.json idênticos aos remotos; catálogo 593, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta horária lida até as 11:21 (itens 898–900), decisões da rodada seguidas sem refazer varredura inteira.
- Matérias do jornalista Maikon, Sombrio e Balneário Gaivota primeiro: (1) calor forte na quarta (30) e previsão da virada (noticias/{SLUGS[0]}.html, cidades_keys sombrio+gaivota; Defesa Civil SC previsão nº 362/2026 das 5h — segunda 24–28°C, terça muitas nuvens/temporais 28–32°C no Litoral, quarta vento norte acima de 30°C; Epagri/Ciram 27/12 — quarta 32–39°C, quinta 33–40°C com melhora no fim do dia; Piter Scheuer via Sulinfoco 11h02 — até 40°C no sul na quarta, virada seca predominante sem descartar pancadas, chuva no fim de semana; divergência de teto atribuída fonte a fonte, sem cravar 40°C oficial em Sombrio/Gaivota; INMET amarelo até 23h59 de terça (29), caixa de validade, SMS CEP 40199, emergência 199/193); (2) EXTRA SC/serviço: SC chega a 60 feminicídios em 2026 (noticias/{SLUGS[1]}.html, cidade Santa Catarina/regiao, cidades_keys ararangua pela deputada da região; levantamento SC Contra o Feminicídio do Grupo ND confirmado na fonte aberta — 4 mortes no Natal em Faxinal dos Guedes, Arvoredo, Joinville e Biguaçu, 52 em todo 2025, Oeste 18, Sul 11, 9 com medida protetiva vigente, 86% companheiros/ex; Geovania de Sá repercutiu 28/12 às 11h10 citando a Lei 13.882/2019; serviço Ligue 180, emergência 190, Disque-Denúncia 181; sem sensacionalismo, sem foto de vítima).
- Cards premium separados em cada matéria, capas foto real inédita conferidas visualmente (praia de Balneário Gaivota cheia em dia de sol, Asset Imobiliária/divulgação; ato contra violência às mulheres em Florianópolis em março/2026, Conecta SC/divulgação, legenda identifica arquivo), WebP ≤120 KB + OG 1200×630, áudios sino 3s + narração 1.15x (Clima avocado_v2:vdc_5723 e Segurança avocado_v2:vdc_5723_pt_br_2324b424 conferidas no retorno do TTS; 208,5s/137,1s), player compacto via meta portal:audio exatamente 1, Fontes TEMPO2026-31/32/33 e FEMINICIDIO2026-01/02 no bloco final, sem link de saída no corpo.
- Decisão da edição: item 898 (Maracajá, motoristas de aplicativo, só Sulinfoco no Instagram, sem confirmação PM/PC na busca web) segue em apuração, não publicado e sem marcação no arquivo de coleta. Itens 899/900 marcados PUBLICADO com slug no coletor-noticias.md.
- feed.xml regenerado (50, 1ª entrada = calor/virada), sitemaps e listas municipais de Sombrio, Gaivota e Araranguá pelo gerador oficial, home-audio com as 2 matérias. Validações saída zero antes do push: portal_identity --check PASS (1.873 páginas), editorial_municipal PASS (595 registros, 0 regressões), verify_portal PASS, fonte_curta validar (0 erros), auditoria-portal sem capa repetida (últimas 20: Sombrio+Gaivota 50%, Criciúma 5%, demais 45%); travas de player antigo e código cru zeradas nas 2 páginas. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos, sem Reel nesta rotina. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")

files = {}
for f in ["noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml",
          "home-audio.json", "fontes-links.json",
          "cidades/sombrio.html", "cidades/gaivota.html", "cidades/ararangua.html",
          "edicao-12h-20261228.py", "sync-check-edicao-1200-20261228.py"]:
    files[f] = (BASE / f).read_bytes()
for slug in SLUGS:
    files[f"noticias/{slug}.html"] = (BASE / f"noticias/{slug}.html").read_bytes()
    files[f"images/{slug}.webp"] = (BASE / f"images/{slug}.webp").read_bytes()
    files[f"images/{slug}-og.jpg"] = (BASE / f"images/{slug}-og.jpg").read_bytes()
    files[f"audios/{slug}.mp3"] = (BASE / f"audios/{slug}.mp3").read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-12h-20261228.py"] = Path(__file__).read_bytes()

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
    "message": "Edição 12h 28/12/2026: calor de quarta e virada em Sombrio/Gaivota e 60 feminicídios em SC",
    "tree": newtree["sha"], "parents": [head]})
assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
