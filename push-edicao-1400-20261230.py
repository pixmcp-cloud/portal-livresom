import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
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
assert len(remote) == 647 and len(local) == 647 and novos == [] and alterados == [SLUG], (novos, alterados)
assert local[0] == remote[0]
fontes = json.loads(fetch("fontes-links.json", head))
fontes_local = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
for k in ("TEMPO2026-45", "TEMPO2026-46"):
    assert k in fontes_local["links"]
    if k in fontes["links"]:
        assert fontes["links"][k] == fontes_local["links"][k], k
    fontes["links"][k] = fontes_local["links"][k]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 14:00 (Brasília) — Edição das 14h: alerta laranja do INMET em 7 cidades da AMESC e amarelo em Sombrio/Gaivota (item 1021 do coletor) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 13:21 de 30/12, item 1021 (tempo AMESC, atualizar mesma URL). Base sincronizada com a main oficial 9f47d6567211 antes de editar (catálogo, feed, home, Log Mestre, Log de Regras, sitemaps, home-audio, fontes-links e a página do tempo idênticos aos remotos por hash de blob; 647 registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova além do aviso de tempo vigente.
- Item 1020 (Balneário Gaivota, PRIORIDADE, animais mortos/suspeita de envenenamento nas ruas W6 e W7) segue apurar: sem confirmação da PM, da Polícia Civil ou da Prefeitura localizada nesta edição, sem publicar só pelo relato do veículo local. Item 1022 (90 kg de maconha) confirmado como Tubarão/BR-101, fora dos 17 municípios — ignorado. Segurados seguem sem confirmação: 983, 986, 987, 992, 997, 1011, 1015, 1018 e 1019; local/gratuidade do Garota Verão de hoje (item 1009) segue retorno antes da noite.
- Item 1021 ATUALIZADO na mesma URL noticias/{SLUG}.html, bloco datado "Atualização — 30/12/2026 hr14:00" + cards premium por cidade: INMET mantém alerta laranja (perigo) de tempestade hoje (30), das 9h05 às 23h59, em Jacinto Machado, Morro Grande, Passo de Torres, Praia Grande, São João do Sul, Timbé do Sul e Turvo (7 dos 26 municípios catarinenses do aviso), chuva de 30 a 60 mm/h, acumulados de 50 a 100 mm/dia, rajadas de 60 a 100 km/h e granizo; Sombrio e Balneário Gaivota seguem no amarelo (perigo potencial), das 9h às 23h59, chuva de 20 a 30 mm/h ou até 50 mm/dia, vento de 40 a 60 km/h e granizo — divergência de severidade por cidade nomeada. Validade explícita até as 23h59 de 30/12/2026. cidades_keys ampliadas com as 7 cidades do laranja e listas municipais regeneradas pelo gerador oficial. Áudio novo só do fato novo (sino 3s + narração 1.15x, voz Clima avocado_v2:vdc_5723 conferida no retorno do TTS, 66,9s, mean -21,4 dB/max -2,1 dB, arquivo -v12), player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fontes TEMPO2026-45 e TEMPO2026-46 só no bloco final, sem link de saída no corpo.
- Pipeline: noticias.json 647 com Alpha fixada em 1º (tempo atualizado logo depois da fixada, data original preservada), feed.xml regenerado (50 matérias, primeira entrada = espumantes Goethe das 13:47, sem matéria nova nesta edição), sitemap/sitemap-news e listas municipais das 7 cidades pelo gerador oficial, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.952 páginas), editorial_municipal PASS (647 registros, 0 regressões), verify_portal PASS, fonte_curta validar (612 links, 0 erros), auditoria-portal capas repetidas 0 (últimas 20: Sombrio+Gaivota 35%, Criciúma 0%, demais 65%). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-1400-20261230.py", "sync-check-edicao-1400-20261230.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v12.mp3",
          "cidades/jacinto-machado.html", "cidades/morro-grande.html",
          "cidades/passo-de-torres.html", "cidades/praia-grande.html",
          "cidades/sao-joao-do-sul.html", "cidades/timbe-do-sul.html", "cidades/turvo.html"]:
    files[f] = (BASE / f).read_bytes()
files["fontes-links.json"] = (json.dumps(fontes, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1400-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}); print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Edicao 14h 30/12/2026: alerta laranja do INMET em 7 cidades da AMESC e amarelo em Sombrio/Gaivota (item 1021 do coletor)", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
