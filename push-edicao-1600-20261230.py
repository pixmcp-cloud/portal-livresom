import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "0331e84981f1cf925a1a6c251519c0504ecbc0cf"
NOVO = "balneario-arroio-silva-aulao-praia-gratuito-2-3-janeiro-orla-central"
ATUALIZADOS = ["sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo",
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
assert novos == [NOVO] and set(alterados) == set(ATUALIZADOS), (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 16:00 (Brasília) — Edição das 16h: aulão gratuito no Arroio, horários do Réveillon de Torres e alerta amarelo do INMET para 01/01 em Sombrio e Gaivota (itens 1028, 1029 e 1030 do coletor) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 15:21 de 30/12, itens 1028 (Balneário Arroio do Silva, publicar), 1029 (Torres, atualizar) e 1030 (tempo Sombrio/Gaivota, atualizar), conferidos nas fontes primárias (Prefeitura de Torres no site oficial; aviso do INMET com Sombrio e Balneário Gaivota na lista de municípios; post oficial @prefeituradoarroio). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemaps, home-audio e fontes-links idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- Item 1027 (Balneário Gaivota, bastidor Jarbas Vieira sobre o primeiro prefeito) segue apurar: sem declaração do citado, especulação não publica. Segurados seguem sem confirmação: 983, 986, 987, 992, 997, 1011, 1015, 1018, 1019 e 1020.
- Item 1030 ATUALIZADO na MESMA URL noticias/{ATUALIZADOS[0]}.html: bloco datado 30/12 hr16:00 com o alerta amarelo (perigo potencial) de tempestade do INMET para sexta-feira, 01/01/2027, até as 23h59, incluindo Sombrio e Balneário Gaivota (1.033 municípios, chuva de 20 a 30 mm/h ou até 50 mm/dia, vento de 40 a 60 km/h e granizo), validade explícita, cards premium, áudio novo -v13 só do fato novo (57,3s, voz Clima avocado_v2:vdc_5723 conferida no retorno do TTS, mean -21,1/max -1,9 dB), Fonte TEMPO2026-47 somada só no bloco final.
- Matéria NOVA de Esporte noticias/{NOVO}.html (Balneário Arroio do Silva): Aulão na Praia gratuito na Orla Central, sábado 02/01 com Drika Munhoz e domingo 03/01 com Letícia Luiz, às 9h, roupa esportiva, inscrição não informada no aviso. Cards premium separados. Capa foto-realista inédita timbrada logo Portal (-limpo, conferida visualmente, legenda Imagem ilustrativa) + OG 1200x630. Áudio sino 3s + narração 1.15x voz Esporte avocado_v2:vdc_13210_pt_br conferida, 34,1s, mean -21,0/max -1,8 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte ARROIO2026-01 só no final.
- Item 1029 ATUALIZADO na MESMA URL noticias/{ATUALIZADOS[1]}.html: bloco datado 30/12 hr16:00 com os horários completos do Réveillon de Torres na Praia Grande — hoje (30) DJ Rômulo Guedes 19h, Go Back 20h, Claus e Vanessa 21h, Indústria Nacional 22h30, encerramento DJ Jeff Dubs; quinta (31) Cardoso DJ 20h, Night Glow com Balões 21h, Banda dos 80 22h, Os Paralamas do Sucesso 00h15, encerramento DJ Henrique Matos; gratuito, horários podem mudar. Cards premium, áudio novo -v6 só do fato novo (40,6s, mean -20,1/max -1,5 dB), Fonte REVEILLON2026-09 somada só no final.
- feed.xml regenerado (50, primeira entrada = aulão das 16h), sitemaps atualizados (sitemap-news podado de 1 entrada vencida de 28/12 16h), home-audio e lista municipal de Arroio do Silva pelo gerador oficial, catálogo {len(staged)} com Alpha fixada em 1º e tempo de Sombrio/Gaivota logo depois. Validações saída zero antes do push: portal_identity --check PASS (1.957 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (619 links, 0 erros), auditoria-portal capas repetidas 0 (últimas 20: Sombrio+Gaivota 20%, Criciúma 0%, demais 80%). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-1600-20261230.py", "sync-check-edicao-1600-20261230.py", "cidades/arroio-do-silva.html",
          f"noticias/{NOVO}.html", f"noticias/{ATUALIZADOS[0]}.html", f"noticias/{ATUALIZADOS[1]}.html",
          "images/balneario-arroio-silva-aulao-praia-20261230-limpo.webp",
          "images/balneario-arroio-silva-aulao-praia-20261230-og-limpo.jpg",
          f"audios/{NOVO}.mp3", f"audios/{ATUALIZADOS[0]}-v13.mp3", f"audios/{ATUALIZADOS[1]}-v6.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1600-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "16h 30/12/2026: aulao gratuito Arroio, horarios Reveillon Torres e alerta amarelo INMET 01/01 Sombrio/Gaivota (coletor 1028/1029/1030)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
