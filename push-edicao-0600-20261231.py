import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "e4b47337c39d22b4fb424c7a29a42cf501ebdea5"
NOVOS = ["bom-dia-amesc-2026-12-31"]
ALT = ["sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo",
       "sombrio-balneario-gaivota-br-101-operacao-ano-novo-prf-31-dezembro-3-janeiro",
       "balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv"]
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
assert head == BASE_HEAD, f"main moveu {BASE_HEAD} -> {head}; regerar"
remote = json.loads(fetch("noticias.json", head))
staged = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in staged if d["slug"] not in rslugs]
alterados = [d["slug"] for d in staged if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "staged", len(staged), "novos", novos, "alterados", alterados)
assert novos == NOVOS and sorted(alterados) == sorted(ALT), (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-31 06:00 (Brasília) — Edição das 06h: Bom Dia AMESC da virada, tempo/BR-101/Garota Verão atualizados e horóscopo sem áudios (coletor 1053/1055/1056) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor 05:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemap.xml, sitemap-news.xml, home-audio, fontes-links e horóscopo idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- Bom Dia AMESC de quinta publicado logo depois da Alpha fixada: noticias/bom-dia-amesc-2026-12-31.html — tempo Defesa Civil SC nº 364/2026 e boletim nº 233/2026 conferidos na fonte primária (frente fria hoje, chuva cessando até a metade da noite, máxima de 30°C, risco moderado; temporais isolados nas tardes/noites de quinta e sexta), alerta local da Defesa Civil de Araranguá segundo a POST TV (1055), BR-101 Sul com mais de 1 milhão de passagens até segunda (4) segundo a Motiva Costeira oficial (1056; picos quinta/sexta/domingo, cerca de 221 mil no domingo, viajar antes das 7h ou depois das 20h, 0800 255 5550; Natal com 887.076 passagens sem vítimas fatais), agenda da virada (Gaivota Terceira Avenida 21h/22h/fogos sem estampidos/00h10; Torres Praia Grande 20h e Paralamas 00h15; Passo de Torres 23h com abafadores na ambulância; Arroio do Silva 21h30), Sombrio em ponto facultativo e cinema fechado hoje/amanhã, Garota Verão sem resultado oficial localizado até as 05:21 (1053) e horóscopo Madame Astra. Capa premium de programa com data 31/12/2026 grande e horário real 06:00, conferida visualmente (faixa antiga coberta), cards premium separados, áudio sino 3s + narração 1.15x (125,6s, mean -22,2/max -2,5 dB), Fontes TEMPO2026-42, TEMPO2026-50 e BR1012026-05 só no bloco final.
- Atualizações mesma URL com bloco datado hr06:00 e áudio novo só do fato novo: tempo da virada (1055, -v17, voz Clima Solemn Pillar avocado_v2:vdc_5723 conferida no retorno do TTS, 56,7s, mean -21,0/max -1,3 dB, Fonte TEMPO2026-51); BR-101 Operação Ano Novo (1056, -v2, voz Trânsito Dynamic Sparkler avocado_v2:melody, 54,4s, mean -22,8/max -2,5 dB, Fonte BR1012026-05); Garota Verão Gaivota (1053/1051, -v4, 47,1s, mean -21,5/max -2,5 dB, Fonte GAROTAVERAO2026-02) — resultado oficial da corte segue pendente, retorno na próxima coleta/edição, sem usar o resultado de 2025.
- SEGURADO apurar: 1054 (CDL Araranguá anuncia BMW X1 para 2027 segundo o Portal Agora, sem confirmação primária da CDL), junto aos apurar anteriores 1046/1048/1042/1044/1027/1031/1038/1039 e à lista de ganhadores da CDL de Sombrio (1052).
- Horóscopo renovado sem áudios (decisão de 28/12): hoje quinta-feira 31/12/2026 (Lua minguante em Libra) e amanhã sexta-feira 01/01/2027 em texto/card, Madame Astra, sem MP3, sem vídeo de Status e sem botão Ouvir visível.
- feed.xml regenerado (50, primeira entrada = Bom Dia AMESC 31/12), sitemap-news 48h com 48 entradas sem duplicadas/futuras, catálogo {len(staged)} com Alpha fixada em 1º e Bom Dia em 2º. Validações saída zero antes do push: portal_identity --check PASS (1.970 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (651 links, 0 erros), auditoria-portal capas repetidas 0 e últimas 20: Sombrio+Gaivota 20%, Criciúma 0%, demais 80%. Travas player antigo e código cru zeradas nas 4 páginas. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina (Reel de resumo é da rotina de 4h), sem gastos. Conferência ao vivo e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "index.html", "cidades/sombrio.html", "cidades/gaivota.html",
          "horoscopo.html", "horoscopo.json", "horoscopo-amanha.json",
          "edicao-0600-20261231.py",
          "images/bom-dia-amesc-2026-12-31.webp", "images/bom-dia-amesc-2026-12-31-og.jpg"]:
    files[f] = (BASE / f).read_bytes()
for s in NOVOS + ALT:
    files[f"noticias/{s}.html"] = (BASE / f"noticias/{s}.html").read_bytes()
for a in ["bom-dia-amesc-2026-12-31.mp3",
          "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo-v17.mp3",
          "sombrio-balneario-gaivota-br-101-operacao-ano-novo-prf-31-dezembro-3-janeiro-v2.mp3",
          "balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv-v4.mp3"]:
    files[f"audios/{a}"] = (BASE / f"audios/{a}").read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-0600-20261231.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 06h 31/12/2026: Bom Dia AMESC da virada, atualizacoes tempo/BR-101/Garota Verao (1053/1055/1056) e horoscopo sem audios",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
