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
assert len(remote) == 596 and len(local) == 598, (len(remote), len(local))
assert local[0] == remote[0]
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("novos", novos, "alterados", alterados)
assert novos == ["sombrio-qualidade-vida-ips-brasil-2026-penultimo-amesc",
                 "torres-14-salvamentos-operacao-verao-guaritas-guarita-cal"], novos
assert alterados == ["sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"], alterados
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 14:00 (Brasília) — Edição horária das 14h: IPS Brasil em Sombrio, salvamentos em Torres e INMET amarelo de quarta na matéria do tempo (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; catálogo 596, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta das 13:21 lida na íntegra (itens 905–910), decisões seguidas sem refazer a varredura inteira.
- Item 907 PUBLICADO (matéria do jornalista Maikon, prioridade Sombrio, 1ª nova do feed): noticias/sombrio-qualidade-vida-ips-brasil-2026-penultimo-amesc.html — IPS Brasil 2026, Sombrio 58,73 pontos, 14º entre 15 da AMESC (à frente só de São João do Sul), entre as 38 últimas de SC (só 37 abaixo), média catarinense 62,86, Santa Rosa do Sul lidera a AMESC com 65,52 (64ª em SC), Balneário Gaivota uma posição acima com 0,12 a mais, Oportunidades 35,80/294º, inclusão social 25,71/287º, água e saneamento 48,46/262º, fundamentos do bem-estar 70,01 acima de Santa Rosa (69,68), meio ambiente 39º e moradia 50º em SC; 57 indicadores com anos diferentes, sem comparação direta entre edições (alerta do IPS). Fonte: levantamento do XM News sobre as notas do IPS Brasil 2026, conferido na página aberta, crédito em texto sem link de saída no corpo, Fontes IPS2026-01/02 no final; registrado que o Portal atualizará com o posicionamento da Prefeitura de Sombrio. Cards premium por dimensão, capa foto real inédita do Centro de Sombrio (Avenida Getúlio Vargas/Calçadão, Wikimedia Commons/divulgação, conferida visualmente, sem repetição), áudio voz Serviço/Cidades avocado_v2:vdc_5723_pt_br_2324b424, sino 3s + 1.15x, 203,0s.
- Item 908 PUBLICADO (matéria do jornalista Maikon): noticias/torres-14-salvamentos-operacao-verao-guaritas-guarita-cal.html — 10ª Operação Verão do CBMRS, 75 salvamentos de 19 a 27/12 (53 Litoral Norte, 4 Sul, 18 águas internas), Torres e Capão da Canoa 14 cada, domingo 27 foram 19 resgates no estado, 53.218 ações de prevenção e 8.567 lesões por águas-vivas; guaritas de maior salvamento em Torres: Guarita 11 (Praia da Guarita, corrente de retorno permanente) e Guarita 10 (Praia da Cal, formações rochosas), segundo o CBMRS; serviço: banho perto de guaritas com guarda-vidas (8h30–18h30), emergência 193. Fontes: Folha do Litoral Norte/Da Praia News com informações do CBMRS, conferido na página aberta, crédito em texto, Fontes VERAO2026-01/02 no final. Capa foto real inédita da Praia da Guarita cheia (ANNTE/divulgação, conferida visualmente), áudio voz Serviço, sino 3s + 1.15x, 143,4s.
- Item 910 PUBLICADO como atualização na mesma URL da matéria do tempo (noticias/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo.html): bloco "Atualização — 28/12/2026, às 14h00" com o aviso amarelo de tempestade (perigo potencial) do INMET para quarta 30/12, publicado 27/12 às 21h, válido até 30/12 às 23h59, 882 municípios (252 em SC), Sombrio e Balneário Gaivota confirmados na lista do aviso (RadarAlerta/INMET), chuva 20–30 mm/h ou até 50 mm/dia, ventos 40–60 km/h, possível granizo, validade explícita, SMS CEP 40199, 199/193, card do aviso somado, Fonte TEMPO2026-35 no bloco final, áudio novo -v3.mp3 só com o fato novo (sino 3s + 1.15x, voz Clima avocado_v2:vdc_5723, 84,1s), dateModified 14h00. Título, slug, data/hora originais, capa e posição no feed preservados.
- Itens 905 (Gaivota pavimentação, sem lista oficial da Prefeitura, retorno 15h), 906 (poste no Caverazinho/Araranguá, sem confirmação Celesc/Defesa Civil) e 909 (Criciúma Imperatriz, sem confirmação PM e meta 50/10/40) seguem em apuração — não publicados, sem duplicar e sem inventar para preencher a hora.
- feed.xml regenerado (50, primeira entrada = matéria do IPS), sitemaps atualizados (news só últimas 48h, sem duplicata), listas municipais pelo gerador oficial (sombrio/torres), home-audio atualizado, catálogo 598 com Alpha fixada em 1º e Sombrio primeiro entre as novas. Validações saída zero antes do push: portal_identity --check PASS (1.879 páginas), editorial_municipal PASS (598 registros, 0 regressões), verify_portal PASS, fonte_curta validar (458 links, 0 erros), auditoria-portal sem capa repetida (últimas 20: Sombrio+Gaivota 45%, Criciúma 0%, demais 55%); travas de player antigo e código cru zeradas nas 3 páginas, player compacto exatamente 1 em cada. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Conferência ao vivo, Instagram e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml",
          "cidades/sombrio.html", "cidades/torres.html",
          "edicao-14h-20261228.py", "sync-check-edicao-1400-20261228.py",
          "noticias/sombrio-qualidade-vida-ips-brasil-2026-penultimo-amesc.html",
          "noticias/torres-14-salvamentos-operacao-verao-guaritas-guarita-cal.html",
          "noticias/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo.html",
          "images/sombrio-qualidade-vida-ips-brasil-2026-penultimo-amesc.webp",
          "images/sombrio-qualidade-vida-ips-brasil-2026-penultimo-amesc-og.jpg",
          "images/torres-14-salvamentos-operacao-verao-guaritas-guarita-cal.webp",
          "images/torres-14-salvamentos-operacao-verao-guaritas-guarita-cal-og.jpg",
          "audios/sombrio-qualidade-vida-ips-brasil-2026-penultimo-amesc.mp3",
          "audios/torres-14-salvamentos-operacao-verao-guaritas-guarita-cal.mp3",
          "audios/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo-v3.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-14h-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edição 14h 28/12/2026: IPS Brasil Sombrio penúltimo na AMESC, 14 salvamentos em Torres e INMET amarelo de quarta",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
