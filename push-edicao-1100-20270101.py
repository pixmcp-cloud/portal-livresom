import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
ALTERADOS = ["sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo",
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
assert not novos and not faltando and sorted(alterados) == sorted(ALTERADOS), (novos, faltando, alterados)
assert staged[0] == remote[0]
remote_fontes = json.loads(fetch("fontes-links.json", head))
local_fontes = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
for k in ("TEMPO2027-01", "REVEILLON2027-01"):
    assert k not in remote_fontes["links"]
    remote_fontes["links"][k] = local_fontes["links"][k]
merged_fontes = (json.dumps(remote_fontes, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2027-01-01 11:00 (Brasília) — Edição das 11h: tempo de sexta (1º) e Torres depois da virada, atualizações na mesma URL (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor das 10:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial 8fe105963b9f antes de editar (noticias.json, feed.xml, index.html, LOG-REGRAS, sitemap.xml, sitemap-news.xml, home-audio, fontes-links e as duas páginas atualizadas idênticos aos remotos; LOG-MESTRE adotado da main no push, com a entrada das 10h; 671 registros, Alpha fixada primeiro). Sem urgência indispensável nova na AMESC; pendentes apurar mantidos sem confirmação primária (1083, 1081, 1082/1070, 1076, 1079, 1071, 1073/1074, 1063, 1065, 1067, 1068, 1054 e estimativa oficial de público do Réveillon da Gaivota).
- Item 1097 ATUALIZADO na MESMA URL noticias/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo.html: bloco datado hr11:00 com a previsão nº 001/2027 da Defesa Civil de Santa Catarina, elaborada às 5h de hoje pelo meteorologista Eduardo Cho-Luck e conferida na fonte primária — temporais isolados nesta sexta-feira (1º), chuva entre Planalto Sul e Litoral Sul nas primeiras horas, temporais ganhando força à tarde na metade leste, risco moderado a pontualmente alto (alagamentos, galhos/árvores, rede elétrica, destelhamentos), máximas de 25°C a 30°C, aviso amarelo do INMET até as 23h59, tendência de sábado (2) e domingo (3), validade explícita e emergência 199/193. Cards premium separados, áudio novo só do fato novo -v20 (voz Clima Solemn Pillar avocado_v2:vdc_5723 conferida no retorno do TTS, sino 3s + narração 1.15x, 77,0s, mean -21,5/max -1,8 dB), player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte TEMPO2027-01 só no bloco final, dateModified 2027-01-01T11:00-03:00.
- Item 1096 ATUALIZADO na MESMA URL noticias/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis.html: bloco datado hr11:00 com a divulgação da Prefeitura de Torres às 9h48 — Praia Grande limpa após a virada e trânsito liberado às 6h de hoje, antes dos bloqueios previstos até as 8h na orla e no Centro; ponte pênsil reabriu às 7h e fecha às 22h até as 7h de sábado (2); estimativa oficial de público ainda não divulgada. Cards premium separados, áudio novo só do fato novo -v12 (voz Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, sino 3s + narração 1.15x, 45,5s, mean -21,4/max -2,5 dB), player compacto via meta portal:audio exatamente 1, travas zeradas, Fonte REVEILLON2027-01 só no bloco final, dateModified 2027-01-01T11:00-03:00.
- Catálogo 671 com Alpha fixada em 1º e Garota Arroio das 10h em 2º, feed.xml regenerado (50, primeira entrada = Garota Arroio das 10h, matéria mais recente), sitemap com lastmod 2027-01-01 nas duas atualizadas, sitemap-news com 2 entradas vencidas podadas, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.994 páginas), editorial_municipal PASS (671 registros, 0 regressões), verify_portal PASS (671 registros, 675 páginas), fonte_curta validar (700 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 50%, Criciúma 0%, demais 50%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram só @portallivresom maior segue em limite diário 429 com a fila das 10h pronta sem regerar (sem carrossel novo nesta hora); menor só emergência (nenhuma na AMESC). Conferência ao vivo e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-1100-20270101.py",
          "noticias/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo.html",
          "noticias/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis.html",
          "audios/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo-v20.mp3",
          "audios/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis-v12.mp3"]:
    data = (BASE / f).read_bytes()
    remote_data = fetch(f, head)
    if remote_data is not None and blob_sha(remote_data) == blob_sha(data):
        print("igual ao remoto, fora do commit:", f); continue
    files[f] = data
files["fontes-links.json"] = merged_fontes
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1100-20270101.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "11h 01/01/2027: tempo de sexta (Defesa Civil 001/2027) e Torres pos-virada, mesma URL",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
print("OK push")
