import base64, hashlib, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m, u, data=None):
    r = urllib.request.Request(u, method=m, data=json.dumps(data).encode() if data else None)
    r.add_header("Accept", "application/vnd.github+json"); r.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data: r.add_header("Content-Type", "application/json")
    add_surrogate_to_request(r, "custom.github", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r, timeout=600) as x: return x.status, read_json_response(x)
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
assert not novos and not faltando and alterados == ["reveillon-gaivota-tres-dias"], (novos, faltando, alterados)
assert staged[0] == remote[0]
# artigo remoto precisa ser a base conhecida (sem bloco do vídeo)
remote_art = fetch("noticias/reveillon-gaivota-tres-dias.html", head).decode("utf-8")
assert "reveillon-gaivota-2027-completo-web.mp4" not in remote_art
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2027-01-01 12:06 (Brasília) — Virada da Gaivota: vídeo completo de campo na matéria do Réveillon (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Autorização: Maikon aprovou em 01/01/2027 às 12:01 a prévia completa de 12min e o Reel de 3min ("publica o completo na matéria e o de 3 min como Reel"), após ajuste pedido por ele (mais fogos, mais show, Pietro falando feliz ano novo). Material de campo dele da virada em Balneário Gaivota, sem publicação antes da aprovação.
- MESMA URL noticias/reveillon-gaivota-tres-dias.html atualizada com bloco datado hr12:06 no topo do corpo, reconciliado com o desfecho das 06h já publicado: vídeo completo de 12min embutido (versão web 540x960 em videos/campo/reveillon-gaivota-2027/reveillon-gaivota-2027-completo-web.mp4, poster da capa real dos fogos dele; master 1080x1920 preservado fora do repo pelo tamanho), capa nova real dos fogos filmados por ele (images/reveillon-gaivota-virada-2027-fogos-capa-20270101.webp, arquivo novo, crédito Imagens e reportagem: Maikon Cristian), OG 1200x630 novo, foto da família Maikon, Marilda e Pietro no corpo com legenda, texto fiel (espumante sem álcool, encontro com o colunista Jorge Pimentel, ele no palco mostrando banda e multidão, fogos de perto do início ao fim), sem linguagem de processo ao leitor.
- Áudio de atualização só do fato novo: audios/reveillon-gaivota-tres-dias-v4.mp3 (sino 3s + narração 1.15x, voz padrão Stalwart Gong avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno, 34,4s, mean -20,8/max -1,7 dB), player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas. Catálogo 671 com Alpha fixada em 1º, resumo/label/capa/áudio do registro atualizados, feed.xml regenerado.
- Validações saída zero antes do push: portal_identity --check PASS (1.994 páginas), editorial_municipal PASS (671 registros, 0 regressões), verify_portal PASS (671 registros, 675 páginas). Sem mudança de identidade/layout/feed, nada na Telemensagem Alpha, sem gastos. Distribuição do Reel de 3min registrada nos logs de redes.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "virada-gaivota-video-20270101.py",
          "noticias/reveillon-gaivota-tres-dias.html",
          "audios/reveillon-gaivota-tres-dias-v4.mp3",
          "images/reveillon-gaivota-virada-2027-fogos-capa-20270101.webp",
          "images/reveillon-gaivota-virada-2027-og-20270101.jpg",
          "images/familia-maikon-marilda-pietro-ano-novo-2027-20270101.webp",
          "videos/campo/reveillon-gaivota-2027/reveillon-gaivota-2027-completo-web.mp4"]:
    data = (BASE / f).read_bytes()
    remote_data = fetch(f, head)
    if remote_data is not None and blob_sha(remote_data) == blob_sha(data):
        print("igual ao remoto, fora do commit:", f); continue
    files[f] = data
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-virada-gaivota-video-20270101.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st, blob)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Virada Gaivota 01/01/2027: video completo de campo do Maikon na materia do Reveillon, mesma URL",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
print("OK push")
