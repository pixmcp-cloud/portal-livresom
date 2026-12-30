import base64, json, re, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
GAIVOTA = "reveillon-gaivota-tres-dias"
MORRO = "morro-grande-prefeitura-ponto-facultativo-24-31-dezembro"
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
remote = json.loads(fetch("noticias.json", head)); local = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = sorted(d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]])
print("remote", len(remote), "local", len(local), "novos", novos, "alterados", alterados)
assert len(remote) == 646 and len(local) == 646 and novos == [] and alterados == sorted([GAIVOTA, MORRO]), (novos, alterados)
assert local[0] == remote[0]
# Arquivos compartilhados: fundir só as mudanças desta edição sobre o remoto
# (rodada Brasil e Mundo das 12h mexe localmente em fontes/sitemap/log).
fontes = json.loads(fetch("fontes-links.json", head))
fontes_local = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
for k in ("GAIVOTA2026-16", "MORRO2026-02"):
    assert k in fontes_local["links"]
    if k in fontes["links"]:
        assert fontes["links"][k] == fontes_local["links"][k], k
    fontes["links"][k] = fontes_local["links"][k]
sm = fetch("sitemap.xml", head).decode("utf-8")
for slug in (GAIVOTA, MORRO):
    sm2 = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug + r'\.html</loc>\s*<lastmod>)[^<]+',
                 r'\g<1>2026-12-30', sm)
    assert sm2 != sm, slug; sm = sm2
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 12:00 (Brasília) — Edição das 12h: Réveillon da Gaivota na Terceira Avenida com DJ e fogos sem estampidos e Prefeitura de Morro Grande reabre na segunda (4) (itens 1016 e 1017 do coletor) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 11:21 de 30/12, itens 1016 (Balneário Gaivota, PRIORIDADE, atualizar) e 1017 (Morro Grande, serviço). Base sincronizada com a main oficial ae0360380e3c antes de editar (catálogo, feed, home, Log Mestre, Log de Regras, sitemaps, home-audio e fontes-links idênticos aos remotos por hash de blob; 646 registros, Alpha fixada primeiro; página do Réveillon local estava velha, sem o leitor compacto, e foi sincronizada da main antes da atualização; sem restaurar local velho, sem force push). Sem urgência indispensável nova; segurados 983/986/987/992/997/1011/1015 seguem sem confirmação nova, conforme o coletor.
- Item 1016 ATUALIZADO na mesma URL noticias/{GAIVOTA}.html, bloco datado "Atualização — 30/12/2026 hr12:00" + cards premium: Prefeitura de Balneário Gaivota divulgou nesta quarta (30) a programação oficial do Réveillon 2027 na quinta-feira (31), na Terceira Avenida — DJ Marlon Borges às 21h, Novos Garotos às 22h, fogos sem estampidos à meia-noite e Elton & Éverton às 00h10, conferido na publicação oficial @prefeiturabalneariogaivota; gratuidade não afirmada (não informada no aviso). Áudio novo só do fato novo (sino 3s + narração 1.15x, voz padrão avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 46,0s, mean -21,7 dB/max -2,5 dB, arquivo -v2), player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fonte GAIVOTA2026-16 só no bloco final.
- Item 1017 ATUALIZADO na mesma URL noticias/{MORRO}.html (anti-duplicidade: o recesso de quinta-feira 31 já estava publicado em 21/12, ponto facultativo 24 e 31 pelo Decreto nº 120/2026; matéria nova duplicaria o fato), bloco datado "Atualização — 30/12/2026 hr12:00" + cards premium: Prefeitura de Morro Grande confirmou nesta quarta (30) o sem expediente de quinta (31) e avisou a volta na segunda-feira, 4 de janeiro de 2027, conferido na publicação oficial @pref.morrogrande; plantão de serviços essenciais não detalhado no aviso, sem afirmar. Áudio novo só do fato novo (sino 3s + 1.15x, mesma voz conferida, 46,1s, mean -22,0 dB/max -2,5 dB, arquivo -v2), player compacto, travas zeradas, Fonte MORRO2026-02 só no final.
- Pipeline: noticias.json 646 com Alpha fixada em 1º (atualizadas logo depois da fixada, datas originais preservadas), feed.xml regenerado (50 matérias, primeira entrada = Verão Unesc 11:22, sem matéria nova nesta edição), sitemap com lastmod das duas atualizadas, sitemap-news podado das entradas fora de 48h (2 removidas), listas municipais pelo gerador oficial sem derivados novos, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.951 páginas), editorial_municipal PASS (646 registros, 0 regressões), verify_portal PASS, fonte_curta validar 0 erros, auditoria-portal capas repetidas 0 (últimas 20: Sombrio+Gaivota 35%, Criciúma 0%, demais 65%). Arquivos compartilhados fundidos sobre a main remota, sem atropelar a rodada Brasil e Mundo das 12h. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "sitemap-news.xml",
          "edicao-1200-20261230.py", "sync-check-edicao-1200-20261230.py",
          f"noticias/{GAIVOTA}.html", f"audios/{GAIVOTA}-v2.mp3",
          f"noticias/{MORRO}.html", f"audios/{MORRO}-v2.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["fontes-links.json"] = (json.dumps(fontes, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
files["sitemap.xml"] = sm.encode("utf-8")
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1200-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}); print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Edicao 12h 30/12/2026: Reveillon da Gaivota na Terceira Avenida com DJ e fogos sem estampidos e Prefeitura de Morro Grande reabre na segunda (4) (itens 1016 e 1017 do coletor)", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
