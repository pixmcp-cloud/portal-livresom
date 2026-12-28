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
assert len(remote) == 601 and len(local) == 602, (len(remote), len(local))
assert local[0] == remote[0]
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("novos", novos, "alterados", alterados)
assert novos == ["ararangua-policia-civil-400-gramas-cocaina-enterrada-terreno-baldio"], novos
assert alterados == ["torres-justica-edital-ambulantes-orla-63-vagas-sem-cnpj-liminar"], alterados
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 17:00 (Brasília) — Edição horária das 17h: cocaína enterrada apreendida em Araranguá e edital de ambulantes de Torres com inscrições a partir de terça (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; catálogo 601, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta das 16:21 lida (itens 921–924), sem revarrer as 17 prefeituras/94 perfis (decisão de economia de 28/12); candidatos conferidos na fonte primária.
- Item 921 PUBLICADO (matéria do jornalista Maikon): noticias/ararangua-policia-civil-400-gramas-cocaina-enterrada-terreno-baldio.html — mais de 400 gramas de cocaína fracionada em porções, enterrada em vegetação de terreno baldio, apreendida pela Central de Plantão Policial na manhã de Natal (25/12), coordenação do delegado Jorge Ghiraldo, divulgada nesta segunda (28) pela Polícia Civil de Araranguá; bairro/horário não divulgados e omitidos, investigação busca responsáveis, denúncia 181. Fonte primária PCSC Araranguá, crédito em texto sem link de saída no corpo, Fontes ARARANGUA2026-02 no final. Cards premium, capa foto-realista inédita conferida visualmente (foto real da apreensão não baixável da fonte; legenda Imagem ilustrativa, WebP 1200×800 114.978 bytes + OG 1200×630), áudio sino 3s + narração 1.15x na voz de Polícia (avocado_v2:vdc_5723_pt_br_2324b424), 77,3s, player compacto via meta portal:audio exatamente 1.
- Item 922 PUBLICADO como atualização na MESMA URL (noticias/torres-justica-edital-ambulantes-orla-63-vagas-sem-cnpj-liminar.html, slug/data/posição originais de 23/12 preservados — duplicidade evitada): bloco "Atualização — 28/12/2026, às 17h00" com o Edital de Chamamento Público nº 012/2026 conferido na página oficial da Prefeitura de Torres — 63 vagas remanescentes (56 comércio em geral, 1 por pessoa/empresa; 7 fabricantes de sorvetes/picolés), pessoa física e jurídica, atuação de 06/02 a 30/04/2027, inscrições só online pelo 1Doc das 13h de 29/12 às 17h59 de 13/01/2027, auxílio presencial na secretaria (Rua José Antônio Picoral, 79, 4º andar), taxa de expediente de R$ 78,77, análise 14–15/01, habilitados 15/01, recursos até 17h de 18/01, sorteio público 19/01 às 14h com transmissão no YouTube, alvará 20–22/01 (MEI dispensado das taxas de alvará/licença), sanitário/documentos do Grupo 21 até 29/01, retirada 03–05/02, telefone (51) 3626-9150 ramal 238 com horários. Título/subtítulo/resumo de serviço atualizados, validade explícita, Fonte TORRES2026-09 somada ao bloco final, cards premium, áudio novo -v2.mp3 só com o fato novo (sino 3s + 1.15x, voz demais, 154,9s), dateModified 17h00 e lastmod do sitemap atualizado.
- Itens segurados para a apuração das 18h/21h, sem publicar sem confirmação: 923 (pavimentação da Avenida Interpraias em Torres — reel do CIDIRUR sem trecho/percentual/prazo e divergência com os itens 807/843, que registravam o 2º trecho interrompido) e 924 (Afasc Solidária/Criciúma, 8.257 atendimentos — confirmar na Afasc/Prefeitura e segurar pela meta 50/10/40). Seguem também em apuração 911 (Vando Lipert, sem confirmação oficial), 915 (Lagoinha/Gaivota sem luz e água, divergência com o balanço Celesc de 27/12 às 19h45), 916, 918 e 919. Sem urgência indispensável nova; Sombrio e Balneário Gaivota sem fato novo verificado nesta hora além do já publicado hoje.
- feed.xml regenerado (50, primeira entrada = matéria de Araranguá), sitemaps atualizados (news só últimas 48h, sem duplicata), listas municipais de Araranguá e Torres pelo gerador oficial, home-audio atualizado, catálogo 602 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.883 páginas), editorial_municipal PASS (602 registros, 0 regressões), verify_portal PASS, fonte_curta validar (474 links, 0 erros), auditoria-portal sem capa repetida nova (últimas 20: Sombrio+Gaivota 45%, Criciúma 5%, demais 50%); travas de player antigo e código cru zeradas nas 2 páginas. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Conferência ao vivo, Instagram e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/ararangua.html", "cidades/torres.html",
          "edicao-17h-20261228.py", "sync-check-edicao-17h-20261228.py",
          "noticias/ararangua-policia-civil-400-gramas-cocaina-enterrada-terreno-baldio.html",
          "noticias/torres-justica-edital-ambulantes-orla-63-vagas-sem-cnpj-liminar.html",
          "images/ararangua-policia-civil-400-gramas-cocaina-enterrada-terreno-baldio.webp",
          "images/ararangua-policia-civil-400-gramas-cocaina-enterrada-terreno-baldio-og.jpg",
          "audios/ararangua-policia-civil-400-gramas-cocaina-enterrada-terreno-baldio.mp3",
          "audios/torres-justica-edital-ambulantes-orla-63-vagas-sem-cnpj-liminar-v2.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-17h-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edição 17h 28/12/2026: cocaína enterrada apreendida em Araranguá e edital de ambulantes de Torres",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
