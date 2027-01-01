import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
NOVO = "bom-dia-amesc-2027-01-01"
ALTERADOS = ["reveillon-gaivota-tres-dias", "arroio-silva-reveillon-jonas-thiago",
             "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"]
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
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}")
    if st != 200: return None
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200, (f, st)
    return base64.b64decode(b["content"])
def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
remote = json.loads(fetch("noticias.json", head))
staged = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}; sslugs = {d["slug"]: d for d in staged}
novos = [d["slug"] for d in staged if d["slug"] not in rslugs]
faltando = [s for s in rslugs if s not in sslugs]
alterados = [s for s in sslugs if s in rslugs and sslugs[s] != rslugs[s]]
print("remote", len(remote), "staged", len(staged), "novos", novos, "faltando", faltando, "alterados", alterados)
assert novos == [NOVO] and not faltando and sorted(alterados) == sorted(ALTERADOS), (novos, faltando, alterados)
assert staged[0] == remote[0]
remote_fontes = json.loads(fetch("fontes-links.json", head))
local_fontes = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
for k in ["GAIVOTA2026-18", "ARROIOREVEILLON2026-04", "REVEILLON2026-14"]:
    assert k not in remote_fontes["links"], k
    remote_fontes["links"][k] = local_fontes["links"][k]
merged_fontes = (json.dumps(remote_fontes, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2027-01-01 06:00 (Brasília) — Edição das 06h: Bom Dia AMESC de Ano-Novo e desfechos da virada em Gaivota, Arroio do Silva e Torres (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor completo das 05:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemaps, home-audio, fontes-links e cidades idênticos aos remotos por blob SHA; 669 registros, Alpha fixada primeiro). Sem urgência indispensável nova na AMESC; item 1083 (óbito SAER sem cidade) segue segurado sem confirmação primária, sem publicar sem local.
- Bom Dia AMESC de sexta-feira publicado logo depois da Alpha fixada: noticias/{NOVO}.html — virada lotada na orla (Gaivota, Arroio do Silva e Torres, mesmo com chuva, sem estimativa oficial de público), tempo de hoje (manhã firme, temporais a partir do início da tarde, risco moderado e pontualmente alto, Defesa Civil SC nº 365/2026 e atualização nº 233/2026 de 31/12, aviso amarelo INMET, validade explícita 01/01), balneabilidade IMA 6 de 7 pontos próprios na Gaivota com recomendação pós-chuva, BR-101 Sul com pico hoje e Operação Ano Novo da PRF até domingo (3), feriado em Sombrio/Gaivota (cinema reabre sábado 2; IPTU 2027 da Gaivota com desconto na cota única até 29/01; bloqueios de Torres até as 8h e ponte pênsil reabrindo às 7h), energia Celesc do boletim das 19h54 de 31/12 (313 unidades na Gaivota, sem boletim novo até o fechamento) e horóscopo de Madame Astra. Cards premium separados, capa de programa premium com data grande SEXTA 01/01/2027 06:00 conferida visualmente (108.606 bytes WebP, OG 1200x630), áudio sino 3s + narração 1.15x voz Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 97,6s, mean -21,7/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fontes só no bloco final, assinatura Por Maikon Cristian.
- Item 1087 ATUALIZADO na MESMA URL noticias/reveillon-gaivota-tres-dias.html: bloco datado hr06:00 com o desfecho da virada (multidão na Terceira Avenida/Avenida Beira-Mar mesmo com chuva, Gaiva TV e Jorge Pimentel, prefeito Kekinha e vice Jonatã Coelho presentes), sem publicar os "mais de 150 mil" de veículo local como fato — estimativa oficial de público e balanço de ocorrências pendentes, retorno registrado. Áudio novo só do fato novo -v3, 45,0s, mean -20,7/max -1,6 dB, Fonte GAIVOTA2026-18 só no bloco final, dateModified 2027-01-01T06:00-03:00.
- Item 1088 ATUALIZADO nas MESMAS URLs noticias/arroio-silva-reveillon-jonas-thiago.html (Prefeitura: praça central e orla movimentadas mesmo com chuva, áudio -v4, 32,5s, Fonte ARROIOREVEILLON2026-04) e noticias/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis.html (turismo oficial: espetáculo de luzes na Praia Grande, bloqueios até as 8h, ponte pênsil reabre às 7h, áudio -v11, 34,8s, Fonte REVEILLON2026-14), sem estimar público, player compacto e travas zeradas nas três.
- Item 1089 (tempo/BR-101, já temos) usado no Bom Dia com validade explícita, sem matéria nova duplicada. Horóscopo renovado sem áudios: hoje 01/01/2027 e amanhã 02/01/2027, Madame Astra, texto/card, sem MP3 nem botão Ouvir.
- Catálogo {len(staged)} com Alpha fixada em 1º e Bom Dia em 2º, feed.xml regenerado (50, primeira entrada = Bom Dia das 06h), sitemap com lastmod 2027-01-01 nas atualizadas, sitemap-news com o Bom Dia, home-audio atualizado, finalização municipal com derivados index.html, cidades/gaivota.html e cidades/sombrio.html. Validações saída zero antes do push: portal_identity --check PASS (1.990 páginas), editorial_municipal PASS (670 registros, 0 regressões), verify_portal PASS (670 registros, 674 páginas), fonte_curta validar (694 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 50%, Criciúma 0%, demais 50%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram só @portallivresom maior (carrossel+story+horóscopo na rodada das 06h, registro próprio); menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "sitemap.xml", "sitemap-news.xml",
          "index.html", "cidades/gaivota.html", "cidades/sombrio.html",
          "horoscopo.html", "horoscopo.json", "horoscopo-amanha.json",
          "edicao-0600-20270101.py",
          f"noticias/{NOVO}.html", "noticias/reveillon-gaivota-tres-dias.html",
          "noticias/arroio-silva-reveillon-jonas-thiago.html",
          "noticias/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis.html",
          f"images/{NOVO}.webp", f"images/{NOVO}-og.jpg",
          f"audios/{NOVO}.mp3", "audios/reveillon-gaivota-tres-dias-v3.mp3",
          "audios/arroio-silva-reveillon-jonas-thiago-v4.mp3",
          "audios/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis-v11.mp3"]:
    data = (BASE / f).read_bytes()
    remote_data = fetch(f, head)
    if remote_data is not None and blob_sha(remote_data) == blob_sha(data):
        print("igual ao remoto, fora do commit:", f); continue
    files[f] = data
files["fontes-links.json"] = merged_fontes
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-0600-20270101.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "06h 01/01/2027: Bom Dia AMESC de Ano-Novo e desfechos da virada em Gaivota, Arroio e Torres",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
print("OK push")
