import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
G = "balneario-gaivota-31-anos-balanco-2026-150-km-obras-120-cameras"
A = "ararangua-pm-apreende-3-kg-drogas-revolver-oficina-mecanica"
C = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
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
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "local", len(local), "novos", novos, "alterados", alterados)
assert len(remote) == 607 and len(local) == 609 and novos == [G, A] and alterados == [C], (novos, alterados)
assert local[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 21:00 (Brasília) — Edição horária das 21h: Gaivota 31 anos (balanço 2026), PM apreende drogas e revólver em Araranguá e INMET laranja na terça (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 20:21, itens 939–942. Base sincronizada com a main oficial 307f25af042d antes de editar (noticias.json, feed.xml, sitemaps, fontes-links.json, home-audio.json, Log Mestre, Log de Regras, index.html e AGENTS.md idênticos aos remotos por hash de blob; catálogo 607, Alpha fixada em 1º; sem restaurar local velho, sem force push, sem sobrescrever trabalho simultâneo; Log Mestre mesclado do remoto).
- Item 939 PUBLICADO (PRIORIDADE Gaivota): matéria NOVA noticias/{G}.html — Balneário Gaivota completa 31 anos nesta terça (29); balanço de 2026 divulgado pela Prefeitura com tudo atribuído ao balanço oficial (emancipação 1995/instalação 1997, cerca de 20 mil moradores e 150 mil no verão, mais de 150 km de pavimentação e drenagem com vias citadas, 47 passarelas e título Cidade das Passarelas Lei Estadual 19.578, 120 câmeras, Posto Guarda-Vidas Central 160 m² R$ 464.889,96 entregue aos Bombeiros em dezembro, Plano Diretor Participativo, TAC Lagoinhas mais de R$ 13 milhões até 2037, TAC Praia Ouro Verde/MPSC, creche Areias Claras cerca de R$ 3,22 milhões FNDE em andamento, SHE Unidade Central, Família Acolhedora, Capela Mortuária, Bem-Estar Animal e 1.100 castrações), cards premium separados, capa foto real inédita da Beira-Mar/passarelas com crédito Prefeitura de Balneário Gaivota conferida visualmente (WebP 110 KB + OG 1200x630, sem portal de entrada, sem desenho), áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS (105,4s), Fonte GAIVOTA2026-09 só no bloco final.
- Item 940 PUBLICADO: matéria NOVA noticias/{A}.html — legenda primária do 19º BPM conferida no conector (reel das 20h02): tarde de 28/12, denúncia de peças de motocicletas de origem ilícita em oficina mecânica de Araranguá, cão Argo do Canil Setorial, apreendidos 3,32 kg de maconha, 95 g de cocaína, 9,7 g de anfetaminas, 37 comprimidos de ecstasy, revólver .38, dez munições, três balanças e materiais de acondicionamento; uma mulher conduzida à Delegacia de Polícia Civil, sem identificação, bairro não afirmado (não confirmado na PM), desfecho omitido com retorno registrado, cards premium, capa foto-realista inédita conferida visualmente com legenda Imagem ilustrativa (WebP 118 KB + OG 1200x630), áudio sino + 1.15x voz Polícia avocado_v2:vdc_5723_pt_br_2324b424 (76,2s), Fonte ARARANGUA2026-03 no bloco final.
- Item 941 ATUALIZADO (PRIORIDADE) na MESMA URL noticias/{C}.html: bloco datado 28/12 hr21:00 + cards premium de alerta — INMET elevou para laranja (perigo) o alerta de tempestade de terça (29), das 0h às 23h59, Sul de SC incluindo Sombrio e Balneário Gaivota e Oeste, chuva 30–60 mm/h ou 50–100 mm/dia, ventos 60–100 km/h, granizo, risco de corte de energia, queda de árvores e alagamentos; segunda (28) e quarta (30) seguem amarelo; validade explícita, áudio novo -v5 só do fato novo (sino + 1.15x, voz Clima avocado_v2:vdc_5723, 67,3s), Fonte TEMPO2026-37 somada no bloco final, dateModified 21:00.
- Item 942 (testes de som do Réveillon de Torres) NÃO publicado agora: fato pequeno, URL de Torres atualizada às 20h, retorno 30/12. Itens antigos em apuração 911, 915, 916, 918, 919, 923, 924, 925, 927, 929–934, 936, 937 e 938 seguem segurados sem confirmação nova, sem inventar pauta. Sem urgência indispensável nova.
- Pipeline: noticias.json 609 com Alpha fixada em 1º e Gaivota primeiro depois dela, feed.xml regenerado (50, 1ª entrada = Gaivota 31 anos), sitemaps atualizados com prune de 48h, listas municipais de Gaivota e Araranguá pelo finalizador oficial, home-audio atualizado, travas de player antigo e código cru zeradas nas três páginas, player compacto via meta portal:audio exatamente 1 em cada uma. Validações saída zero antes do push: portal_identity --check PASS (1.895 páginas), editorial_municipal PASS (609 registros, 0 regressões), verify_portal PASS, fonte_curta validar (501 links, 0 erros), auditoria-portal saída zero (capas repetidas 0; últimas 20: Sombrio+Gaivota 45%, Criciúma 5%, demais 50%). Sem mudança de layout/identidade/feed homologado, nada na Telemensagem Alpha, sem Reel nesta rotina, conta única @portallivresom (menor só emergência), sem gastos. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/gaivota.html", "cidades/ararangua.html",
          "edicao-2100-20261228.py",
          f"noticias/{G}.html", f"noticias/{A}.html", f"noticias/{C}.html",
          "images/balneario-gaivota-beira-mar-passarelas-balanco-2026-20261228-limpo.webp",
          "images/balneario-gaivota-beira-mar-passarelas-balanco-2026-20261228-limpo-og-limpo.jpg",
          "images/ararangua-pm-apreensao-oficina-mecanica-20261228-limpo.webp",
          "images/ararangua-pm-apreensao-oficina-mecanica-20261228-limpo-og-limpo.jpg",
          f"audios/{G}.mp3", f"audios/{A}.mp3", f"audios/{C}-v5.mp3",
          "instagram/log.json", "instagram/fotos-usadas.json",
          "instagram/rodada-20261228-21h/legenda.txt",
          "instagram/rodada-20261228-21h/carrossel-20261229-0007-1-limpo.jpg",
          "instagram/rodada-20261228-21h/carrossel-20261229-0007-2-limpo.jpg",
          "instagram/rodada-20261228-21h/story-20261229-0007-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-2100-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 21h 28/12/2026: Gaivota 31 anos balanco 2026, PM Ararangua e INMET laranja terca (itens 939-941 do coletor)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
