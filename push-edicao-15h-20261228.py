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
assert len(remote) == 599 and len(local) == 600, (len(remote), len(local))
assert local[0] == remote[0]
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("novos", novos, "alterados", alterados)
assert novos == ["torres-esf-rio-verde-suspenso-ate-3-janeiro-onde-buscar-atendimento"], novos
assert alterados == ["br-101-sul-2-2-milhoes-veiculos-natal-ano-novo-melhores-horarios"], alterados
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 15:00 (Brasília) — Edição horária das 15h: ESF Rio Verde de Torres suspenso até 3 de janeiro e balanço de Natal da BR-101 Sul (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `{head[:12]}` antes de editar (noticias.json, Log Mestre, Log de Regras, fontes-links.json, home-audio.json, feed.xml, sitemaps e index.html idênticos aos remotos por hash de blob; catálogo 599, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta das 14:21 lida (itens 911–914) e candidatos conferidos na fonte primária; DMs dos dois Instagram do Portal sem mensagem nova de notícia e sem Reel novo da Mari Machado (última novidade: compartilhamento de receita às 14h57 na @portallivresom, sem fato jornalístico).
- Item 912 PUBLICADO (matéria do jornalista Maikon): noticias/torres-esf-rio-verde-suspenso-ate-3-janeiro-onde-buscar-atendimento.html — ESF Rio Verde com atendimentos suspensos até 03/01/2027 após o temporal de 24/12, manutenção em andamento, atendimento transferido ao ESF Alberto João Miguel (Rua Padre Réus, 1375, Vila São João), horários regulares seg/ter/qui 8h–12h e 13h–17h, qua 8h–12h e 15h–20h, sex 8h–16h, telefone (51) 3626-9150 ramais 445/446, gratuito pelo SUS, validade explícita e reabertura a confirmar. Fonte primária: Secretaria Municipal de Saúde de Torres (28/12 às 14h11) e página oficial de unidades da Prefeitura, crédito em texto sem link de saída no corpo, Fontes TORRES2026-07/08 no final. Cards premium de serviço, capa foto-realista inédita conferida visualmente (foto real do ESF não localizada/baixável nas fontes oficiais; legenda Imagem ilustrativa, WebP 1200×800 ≤120 KB + OG 1200×630), áudio sino 3s + narração 1.15x na voz de Saúde (avocado_v2:qvd_03311), 114,8s, player compacto via meta portal:audio exatamente 1.
- Item 913 PUBLICADO como atualização na MESMA URL (noticias/br-101-sul-2-2-milhoes-veiculos-natal-ano-novo-melhores-horarios.html, slug/data originais de 18/12 preservados): bloco "Atualização — 28/12/2026, às 15h00" com o balanço da Motiva Costeira conferido na página oficial da concessionária — Natal sem vítimas fatais no trecho Paulo Lopes–Passo de Torres, 887.076 passagens de 23 a 27/12, 348 atendimentos, domingo (27) 207.009, quarta (23) 201.535, sábado (26) 195.789; Ano Novo com mais de 1 milhão de veículos de 30/12 a 04/01, picos em 31/12, 01/01 e 03/01 (cerca de 221 mil só no dia 3), melhores horários antes das 7h ou após as 20h (dia 31 antes das 12h), tags/totens/cartões, auxílio 24h 0800 255 5550 e Movimento Afaste-se. Fonte BR1012026-04 no bloco final, cards premium atualizados, áudio novo -v2.mp3 só com o fato novo (sino 3s + 1.15x, voz Trânsito avocado_v2:melody, 112,9s), dateModified 15h00 e lastmod do sitemap atualizado.
- Itens segurados sem publicar: 911 (morte do cantor Vando Lipert, o Cowboy — só relato comunitário no Instagram; sem confirmação de PRF/família/veículo do Litoral Norte, e o acidente fatal do km 59 da BR-290 em Gravataí segue sem identidade divulgada pela PRF, sem ligar os fatos sem prova; retorno urgente assim que houver confirmação oficial) e 914 (casal com moto roubada em Criciúma — sem nota da PM/9º BPM localizada, horário/idades/encaminhamento a confirmar, presunção de inocência; retorno às 18h). Varredura complementar: Sombrio e Balneário Gaivota sem fato novo verificado além do já publicado hoje; sem balanço Celesc mais novo que 27/12 às 19h45 (Regional 179, Gaivota 1, Sombrio 40) e sem pronunciamento novo Giassi/CBMSC; tempo já atualizado às 14h com INMET amarelo de quarta (30).
- feed.xml regenerado (50, primeira entrada = matéria do ESF de Torres), sitemaps atualizados (news só últimas 48h, sem duplicata), lista municipal de Torres pelo gerador oficial, home-audio atualizado, catálogo 600 com Alpha fixada em 1º. Validações saída zero antes do push: portal_identity --check PASS (1.881 páginas), editorial_municipal PASS (600 registros, 0 regressões, após corrigir o lastmod da BR-101 no sitemap), verify_portal PASS, fonte_curta validar (468 links, 0 erros), auditoria-portal sem capa repetida (últimas 20: Sombrio+Gaivota 50%, Criciúma 0%, demais 50%); travas de player antigo e código cru zeradas nas 2 páginas. Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Conferência ao vivo, Instagram e IndexNow registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json",
          "sitemap.xml", "sitemap-news.xml", "cidades/torres.html",
          "edicao-15h-20261228.py",
          "noticias/torres-esf-rio-verde-suspenso-ate-3-janeiro-onde-buscar-atendimento.html",
          "noticias/br-101-sul-2-2-milhoes-veiculos-natal-ano-novo-melhores-horarios.html",
          "images/torres-esf-rio-verde-suspenso-ate-3-janeiro-onde-buscar-atendimento.webp",
          "images/torres-esf-rio-verde-suspenso-ate-3-janeiro-onde-buscar-atendimento-og.jpg",
          "audios/torres-esf-rio-verde-suspenso-ate-3-janeiro-onde-buscar-atendimento.mp3",
          "audios/br-101-sul-2-2-milhoes-veiculos-natal-ano-novo-melhores-horarios-v2.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-15h-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edição 15h 28/12/2026: ESF Rio Verde de Torres suspenso até 3 de janeiro e balanço de Natal da BR-101 Sul",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
