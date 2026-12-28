import base64, json, re, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG = "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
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
print("remoto", len(remote), "local", len(local))
assert len(remote) == len(local) == 605 and local[0] == remote[0]
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("novos", novos, "alterados", alterados)
assert novos == [] and alterados == [SLUG], (novos, alterados)
rf = json.loads(fetch("fontes-links.json", head))
lf = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
# estrutura pode ser dict de links; comparar chaves novas
def keys(o):
    if isinstance(o, dict):
        ks = set()
        for k, v in o.items():
            ks.add(k); ks |= {k + "/" + x for x in keys(v)} if isinstance(v, (dict, list)) else set()
        return ks
    return set()
print("fontes novas locais:", sorted(keys(lf) - keys(rf))[:10])
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 20:00 (Brasília) — Edição horária das 20h: bloqueios do Réveillon de Torres na mesma URL; Celesc das 19h42 já no ar (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 19:21, itens 934–938. Item 935 EXECUTADO: ATUALIZADA na mesma URL noticias/{SLUG}.html com bloco datado 28/12 hr20:00 e cards premium de serviço dos bloqueios do Réveillon de Torres — interdições das 2h de 31/12/2026 às 8h de 01/01/2027, circulação só de residentes, 8 cruzamentos de bloqueio (Beira-Mar com Firmino Torelli, Dom Pedro II, Aragão Bozano, Osvaldo Aranha, Leonardo Truda, Alexandrino de Alencar e General Firmino Paim; Almirante Barroso com Ernesto Alves) e 6 bloqueios de acesso (Desembargador Vieira Pires com Beira-Mar; Borges de Medeiros e XV de Novembro com José Antônio Picoral; Marechal Deodoro com XV de Novembro; XV de Novembro com Beira-Mar; Morro do Farol pela Alferes Ferreira Porto), com orientação de rotas alternativas. Fonte primária conferida ao vivo: nota oficial da Prefeitura de Torres de 28/12/2026, citada em texto no corpo e bloco Fontes no final com REVEILLON2026-05 somada à REVEILLON2026-04, sem link de saída no meio do texto. Áudio novo -v3.mp3 só com o fato novo (sino 3s + locução imediata a 1.15x, voz Trânsito avocado_v2:melody conferida no retorno do TTS, 81,9s), player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas no HTML atualizado, dateModified/lastmod da atualização em 28/12.
- Matéria nova da edição (trabalho simultâneo preservado e conferido): Celesc das 19h42, noticias/balneario-gaivota-sombrio-celesc-139-58-unidades-sem-energia-segunda-28-dezembro.html (Gaivota 139 na Praia Jardim Ultramar, Sombrio 58 na Vila Boa Esperança, Regional Criciúma 1.777, Araranguá 1.446), publicada na main e conferida ao vivo nesta edição (página, capa, MP3 e feed.xml com ela na 1ª entrada, Alpha fixada em 1º no catálogo de 605).
- Itens segurados sem inventar: 934 Turvo convênio R$ 1.510.214,10 a sete entidades (apurar rateio/vigência, retorno 21h), 936 Araranguá furto de fiação no Mato Alto (apurar PM/Celesc, retorno 21h), 937 TR4 sem cidade (apurar, retorno 21h), 938 Criciúma CNPJ técnico (segurar pela meta 50/10/40). Coleta das 18:21 (930–933) segue em apuração, retorno 21h. Sem urgência indispensável nova.
- Base sincronizada com a main oficial antes de publicar (sem restaurar local velho, sem force push, sem sobrescrever Celesc/Brasil e Mundo simultâneos; Log Mestre e sitemap mesclados a partir do remoto). feed.xml regenerado (50, 1ª entrada = Celesc), editorial_freshness prune aplicado, listas municipais pelo finalizador oficial. Validações saída zero: portal_identity --check PASS (1.891 páginas), editorial_municipal PASS (605 registros, 0 regressões), verify_portal PASS, fonte_curta validar (496 links, 0 erros), auditoria-portal saída zero (últimas 20: Sombrio+Gaivota 45%, Criciúma 5%, demais 50%). Sem mudança de layout/identidade/feed homologado, nada na Telemensagem Alpha, sem Reel nesta rotina, conta única @portallivresom (menor só emergência), sem gastos. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
# sitemap: remoto + só lastmod de Torres (não sobrescrever Brasil e Mundo)
sm = fetch("sitemap.xml", head).decode("utf-8")
sm2 = re.sub(r'(reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis\.html</loc>\s*<lastmod>)[^<]*(</lastmod>)',
             r'\g<1>2026-12-28\g<2>', sm)
print("sitemap mudou:", sm2 != sm)
files = {}
for f in ["noticias.json", "feed.xml", "fontes-links.json", "sitemap-news.xml",
          "cidades/torres.html", "torres-bloqueios-2000-20261228.py",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v3.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["sitemap.xml"] = sm2.encode("utf-8")
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-torres-bloqueios-2000-20261228.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "Edicao 20h 28/12/2026: bloqueios do Reveillon de Torres atualizados na mesma URL (item 935 do coletor)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
