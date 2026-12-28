import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
CDL = "ararangua-cdl-sorteio-natal-premiado-quarta-30-dezembro-16h-scooters-bikes"
ATUALIZADAS = {"timbe-do-sul-pavimentacao-vila-nova-asfalto-fevereiro-2027",
               "balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"}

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
local = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(local) == len(remote) + 1, (len(local), len(remote))
assert local[0] == remote[0] and local[1]["slug"] == CDL
rem = {d["slug"]: d for d in remote}
for d in local[2:]:
    if d["slug"] in ATUALIZADAS: continue
    assert d == rem[d["slug"]], ("diverge fora do escopo", d["slug"])
print("catalogo reconciliado: +1 CDL, 2 atualizadas, resto igual")

remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 12:17 (Brasília) — Material do Maikon: Timbé e Gaivota atualizadas nas mesmas URLs + CDL Araranguá (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, fontes-links.json, home-audio.json, feed.xml, sitemaps, index.html e brasil-mundo.json idênticos aos remotos por MD5; catálogo 595, Alpha fixada em 1º; sem restaurar local velho, sem force push). Ordem do Maikon às 12:17 com três releases e fotos; conferência de duplicidade antes de publicar.
- (1) Timbé do Sul — mesmo fato já publicado às 11h: ATUALIZADA na mesma URL noticias/timbe-do-sul-pavimentacao-vila-nova-asfalto-fevereiro-2027.html com as 3 fotos reais de Eduarda P. Benhardt/Prefeitura timbradas com a logo do Portal (-limpo, inteiras com blur): capa nova do rolo na terraplanagem, galeria estrada da Vila Nova e máquinas do asfalto, cards premium da obra (4,7 km Vila Nova–Vila Marchesini, Líder Pavimentação, Estrada Boa Rural, asfalto no início de fevereiro/2027, prefeito Vilmar Maffiolette). Áudio original mantido (mesmo fato).
- (2) Balneário Gaivota 31 anos — festa já publicada às 06h: ATUALIZADA na mesma URL noticias/balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro.html com o release completo da Prefeitura: festa terça (29) às 19h30 no palco da Terceira Avenida (local atualizado conforme o release), bolo de 31 metros, homenagens, show da GDO, entrada gratuita, história (emancipada de Sombrio em 1995, instalada em 1997, Kekinha/Jonatã Coelho, 20 mil moradores/150 mil no verão, Cidade das Passarelas Lei 19.578, 47 acessos) e balanço de 2026 integral (mais de 150 km pavimentados/drenados, 120 câmeras, Posto de Guarda-Vidas Central, TAC Lagoinhas +R$ 13 mi até 2037, TAC Praia Ouro Verde/MPSC, Plano Diretor, creche Areias Claras R$ 3,22 mi/FNDE, 1.100 castrações, Capela Mortuária, Família Acolhedora, SHE, Banda Darcy Ribeiro, eventos e esporte), preservando Garota Verão (30) e Réveillon (31) já publicados. Capas/galeria fotos reais timbradas -limpo (aérea da orla, passarelas, bolo em edição anterior sem identificar pessoas além do contexto), cards premium por tema, áudio novo -v2.mp3 só com festa+balanço (sino 3s + 1.15x, voz Serviço avocado_v2:vdc_5723_pt_br_2324b424 conferida no TTS, 69,0s), Fonte GAIVOTA2026-05 somada à GAIVOTA2026-04.
- (3) CDL Araranguá — matéria NOVA noticias/{CDL}.html: sorteio do Natal Premiado 2026 nesta quarta (30) às 16h na sede da CDL (Av. Getúlio Vargas, 429), 15 scooters e 10 bicicletas elétricas, R$ 15 mil para uma empresa participante, vales de R$ 300 para vendedores, transmissão ao vivo pelo Instagram oficial, apoio Abimar/Sicredi/Center Shopping, cupom a cada R$ 100 até 29/12 e certificado SPA/ME 06.052576/2026 da arte oficial. Capa arte da CDL timbrada -limpo inteira com blur + OG 1200×630, cards premium do sorteio, áudio sino 3s + 1.15x voz Serviço (51,1s), Fonte CDLARARANGUA2026-01. Ângulo novo (convite do sorteio) sem duplicar a matéria de 23/12 do horário do comércio.
- Player compacto via meta portal:audio exatamente 1 nas 3 páginas; travas de player antigo e código cru zeradas. feed.xml regenerado (1ª entrada = CDL), sitemaps e listas municipais de Timbé do Sul, Gaivota e Araranguá pelo gerador oficial, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.874 páginas), editorial_municipal PASS (596 registros, 0 regressões), verify_portal PASS, fonte_curta validar (452 links, 0 erros). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")

files = {}
for f in ["noticias.json", "feed.xml", "sitemap.xml", "sitemap-news.xml", "home-audio.json",
          "fontes-links.json", "cidades/timbe-do-sul.html", "cidades/gaivota.html", "cidades/ararangua.html",
          "materias-1217-20261228.py"]:
    files[f] = (BASE / f).read_bytes()
for slug in ATUALIZADAS | {CDL}:
    files[f"noticias/{slug}.html"] = (BASE / f"noticias/{slug}.html").read_bytes()
for img in ["timbe-do-sul-vila-nova-terraplanagem-rolo-20261228-limpo.webp",
            "timbe-do-sul-vila-nova-terraplanagem-rolo-20261228-og-limpo.jpg",
            "timbe-do-sul-vila-nova-estrada-terra-20261228-limpo.webp",
            "timbe-do-sul-vila-nova-asfalto-maquinas-20261228-limpo.webp",
            "balneario-gaivota-orla-aerea-31-anos-20261228-limpo.webp",
            "balneario-gaivota-orla-aerea-31-anos-20261228-og-limpo.jpg",
            "balneario-gaivota-passarelas-orla-20261228-limpo.webp",
            "balneario-gaivota-bolo-aniversario-prefeito-vice-20261228-limpo.webp",
            "ararangua-cdl-natal-premiado-sorteio-20261228-limpo.webp",
            "ararangua-cdl-natal-premiado-sorteio-20261228-og-limpo.jpg"]:
    files[f"images/{img}"] = (BASE / "images" / img).read_bytes()
for mp3 in ["balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro-v2.mp3", CDL + ".mp3"]:
    files[f"audios/{mp3}"] = (BASE / "audios" / mp3).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-materias-1217-20261228.py"] = Path(__file__).read_bytes()

st, commit_info = req("GET", f"{API}/git/commits/{head}"); tree_sha = commit_info["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, newtree = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "12:17 28/12/2026: Timbé e Gaivota 31 anos atualizadas nas mesmas URLs + sorteio CDL Araranguá",
    "tree": newtree["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
