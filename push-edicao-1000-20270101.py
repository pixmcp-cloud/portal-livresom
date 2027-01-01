import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
NOVO = "garota-arroio-2027-inscricoes-abertas-balneario-arroio-silva-15-janeiro"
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
assert novos == [NOVO] and not faltando and not alterados, (novos, faltando, alterados)
assert staged[0] == remote[0]
remote_fontes = json.loads(fetch("fontes-links.json", head))
local_fontes = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
assert "GAROTAARROIO2027-01" not in remote_fontes["links"]
remote_fontes["links"]["GAROTAARROIO2027-01"] = local_fontes["links"]["GAROTAARROIO2027-01"]
merged_fontes = (json.dumps(remote_fontes, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2027-01-01 10:00 (Brasília) — Edição das 10h: Garota Arroio 2027 com inscrições abertas no Arroio do Silva (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor das 09:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial antes de editar (noticias.json, feed.xml, index.html, LOG-REGRAS, sitemap.xml, home-audio e fontes-links idênticos aos remotos por blob SHA; LOG-MESTRE e sitemap-news adotados da main após Brasil e Mundo das 09h; 670 registros, Alpha fixada primeiro). Sem urgência indispensável nova na AMESC; pendentes apurar mantidos sem confirmação primária (1083, 1081, 1082/1070, 1076, 1079, 1071, 1073/1074, 1063, 1065, 1067, 1068, 1054 e estimativa oficial de público do Réveillon da Gaivota).
- Item 1094 publicado como matéria nova de serviço logo depois da Alpha fixada: noticias/{NOVO}.html — inscrições do concurso Garota Arroio 2027 abertas de 1º a 15 de janeiro no CAT de Balneário Arroio do Silva, para moradoras de 18 a 30 anos, concurso em 23/01 às 19h no palco central, informações pelo WhatsApp (48) 99637-0097, conforme anúncio oficial da Prefeitura (@prefeituradoarroio, 01/01 às 09h) conferido pelo coletor na fonte primária; custo da inscrição não afirmado (não informado pela Prefeitura). Cards premium separados (inscrições/quem pode/concurso/informações), caixa de validade explícita até 15/01 e concurso 23/01, capa foto-realista inédita conferida visualmente (99.314 bytes WebP, legenda Imagem ilustrativa, OG 1200x630), áudio sino 3s + narração 1.15x voz Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 51,5s, mean -22,2/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, crédito em texto à Prefeitura sem link de saída no corpo, Fonte GAROTAARROIO2027-01 só no bloco final, assinatura Por Maikon Cristian. Retornos: 15/01 (fim das inscrições) e 23/01 (desfecho do concurso na mesma URL).
- Catálogo {len(staged)} com Alpha fixada em 1º e Garota Arroio em 2º, feed.xml regenerado (50, primeira entrada = Garota Arroio das 10h), sitemap com lastmod 2027-01-01, sitemap-news com a matéria nova e 1 entrada vencida podada, home-audio atualizado, finalização municipal com derivado cidades/arroio-do-silva.html. Validações saída zero antes do push: portal_identity --check PASS (1.994 páginas), editorial_municipal PASS (671 registros, 0 regressões), verify_portal PASS (671 registros, 675 páginas), fonte_curta validar (698 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 50%, Criciúma 0%, demais 50%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram só @portallivresom maior (carrossel+story desta edição, registro próprio); menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "sitemap.xml", "sitemap-news.xml",
          "cidades/arroio-do-silva.html", "edicao-1000-20270101.py",
          f"noticias/{NOVO}.html", f"images/{NOVO}-20270101.webp", f"images/{NOVO}-20270101-og.jpg",
          f"audios/{NOVO}.mp3"]:
    data = (BASE / f).read_bytes()
    remote_data = fetch(f, head)
    if remote_data is not None and blob_sha(remote_data) == blob_sha(data):
        print("igual ao remoto, fora do commit:", f); continue
    files[f] = data
files["fontes-links.json"] = merged_fontes
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1000-20270101.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "10h 01/01/2027: Garota Arroio 2027 com inscricoes abertas no Arroio do Silva",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
print("OK push")
