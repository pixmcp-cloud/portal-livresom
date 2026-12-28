import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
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
assert len(remote) == 603 and len(local) == 604, (len(remote), len(local))
assert local[0] == remote[0]
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("novos", novos, "alterados", alterados)
assert novos == ["maracaja-motoristas-aplicativo-esfaqueados-assaltos-corridas-domingo"], novos
assert alterados == ["prf-operacao-natal-2026-br-101-sul-fluxo-restricao-carga"], alterados
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 18:00 (Brasília) — Edição horária das 18h: motoristas de aplicativo esfaqueados em Maracajá e balanço da Operação Natal da PRF (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `cded663287fd` antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; catálogo 603, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta das 17:21 lida (itens 925–929), sem revarrer as 17 prefeituras/94 perfis (decisão de economia de 28/12); candidatos conferidos nas fontes.
- Item 926 PUBLICADO (matéria do jornalista Maikon): noticias/maracaja-motoristas-aplicativo-esfaqueados-assaltos-corridas-domingo.html — dois motoristas de aplicativo assaltados e esfaqueados em Maracajá no domingo (27): madrugada, motorista de 42 anos ferido na perna, deixado às margens da BR-101 e Renault Kwid branco recuperado ao meio-dia pelo 29º BPM em Içara (Poço Oito); 23h10, motorista de 37 anos esfaqueado no abdômen perto de restaurante em corrida Criciúma–Araranguá, socorrido pela concessionária e levado ao Hospital Regional de Araranguá, carro levado pela BR-101 sentido sul. Estado de saúde e segundo veículo sem divulgação oficial, omitidos; ninguém apontado como autor. Fontes com informações atribuídas à Polícia Militar (Portal Conexão Sul e Revista Única), crédito em texto sem link de saída no corpo, Fontes MARACAJA2026-01/02 no final. Cards premium separados, capa foto-realista inédita conferida visualmente (foto real do fato não localizada; legenda Imagem ilustrativa, WebP 1200×800 112.580 bytes + OG 1200×630), áudio sino 3s + narração 1.15x voz Polícia avocado_v2:vdc_5723_pt_br_2324b424, 172,0s, player compacto via meta portal:audio exatamente 1.
- Item 928 PUBLICADO como atualização na MESMA URL (noticias/prf-operacao-natal-2026-br-101-sul-fluxo-restricao-carga.html, slug/data/posição originais de 22/12 preservados): bloco "Atualização — 28/12/2026, às 18h00" com o encerramento da Operação Natal (23h59 de domingo 27) e a Operação Ano Novo de quinta (31) a domingo (3). DIVERGÊNCIA NOMEADA valor a valor: balanço PRF/SC 84 acidentes, 128 feridos e 3 mortes (ano passado 149/173/4, um dia a mais; flagrantes 362 velocidade, 235 ultrapassagem proibida, 213 sem cinto, 74 álcool) contra balanço nacional preliminar da PRF com 98 sinistros, 149 feridos e as mesmas 3 mortes para SC, estatísticas preliminares em consolidação — os dois mantidos lado a lado, retorno registrado para consolidar. Mortes na BR-116/Água Doce e BR-280/Rio Negrinho, fora da cobertura, citadas só como balanço estadual. Fontes PRF2026-01/02 no bloco final, cards premium, áudio novo -v2.mp3 só com o fato novo (sino 3s + 1.15x, voz Trânsito avocado_v2:melody, 127,6s), dateModified 18h00.
- Itens segurados para apuração, sem publicar sem confirmação oficial: 925 (poste/fiação caídos na Rua João Batista, Jardim Ultramar, Balneário Gaivota — relato de perfil local, busca sem confirmação de Celesc/Prefeitura/Bombeiros e divergência com o balanço Celesc de 27/12 às 19h45, 1 unidade na Gaivota), 927 (protesto de casal na CEEE Equatorial de Torres — sem bairro, protocolos nem resposta da concessionária) e 929 (Lei Municipal nº 1.102/2021 de fogos com estampido na Gaivota — lei/multa/canal de denúncia não confirmados na Prefeitura/Câmara; matéria estadual já no ar). Seguem em apuração 911, 915, 916, 918, 919, 923 e 924. Sem urgência indispensável nova; Sombrio e Balneário Gaivota sem fato novo verificado nesta hora além do já publicado hoje.
- feed.xml regenerado (50, primeira entrada = matéria de Maracajá), sitemaps atualizados (news só últimas 48h, sem duplicata), listas municipais pelo gerador oficial, home-audio atualizado, catálogo 604 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.886 páginas), editorial_municipal PASS (604 registros, 0 regressões), verify_portal PASS, fonte_curta validar (482 links, 0 erros), auditoria-portal sem capa repetida nova (últimas 20: Sombrio+Gaivota 45%, Criciúma 5%, demais 50%); travas de player antigo e código cru zeradas nas 2 páginas. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Conferência ao vivo, Instagram e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/ararangua.html", "cidades/arroio-do-silva.html",
          "cidades/criciuma.html", "cidades/gaivota.html", "cidades/maracaja.html",
          "cidades/passo-de-torres.html", "cidades/sombrio.html",
          "edicao-18h-20261228.py",
          "noticias/maracaja-motoristas-aplicativo-esfaqueados-assaltos-corridas-domingo.html",
          "noticias/prf-operacao-natal-2026-br-101-sul-fluxo-restricao-carga.html",
          "images/maracaja-motoristas-aplicativo-esfaqueados-assaltos-corridas-domingo.webp",
          "images/maracaja-motoristas-aplicativo-esfaqueados-assaltos-corridas-domingo-og.jpg",
          "audios/maracaja-motoristas-aplicativo-esfaqueados-assaltos-corridas-domingo.mp3",
          "audios/prf-operacao-natal-2026-br-101-sul-fluxo-restricao-carga-v2.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-18h-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edição 18h 28/12/2026: motoristas de aplicativo esfaqueados em Maracajá e balanço da Operação Natal da PRF",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
