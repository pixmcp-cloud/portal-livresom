import base64, json, sys, urllib.request, urllib.error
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
        with urllib.request.build_opener().open(r, timeout=300) as x: return x.status, read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code, read_json_response(e)
        except Exception: return e.code, {}
def fetch(f, ref):
    st, c = req("GET", f"{API}/contents/{f}?ref={ref}"); assert st == 200, (f, st)
    if c.get("content"): return base64.b64decode(c["content"])
    st, b = req("GET", f"{API}/git/blobs/{c['sha']}"); assert st == 200
    return base64.b64decode(b["content"])
st, ref = req("GET", API + "/git/ref/heads/main"); head = ref["object"]["sha"]; print("main", head)
assert head.startswith("8f948ca113a6"), head
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-28 19:00 (Brasília) — Edição horária das 19h: sem fato novo publicável, itens do coletor em apuração (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Base sincronizada com a main oficial `8f948ca113a6` antes da edição (noticias.json, feed.xml, sitemap.xml, sitemap-news.xml, fontes-links.json, home-audio.json, Log Mestre, Log de Regras, index.html e AGENTS.md locais idênticos aos remotos por hash de blob; catálogo 604, Alpha fixada em 1º; sem restaurar local velho, sem force push). Coleta das 18:21 lida (itens 930–933), sem revarrer as 17 prefeituras/94 perfis (decisão de economia de 28/12: edição executa o coletor). Nenhuma urgência indispensável nova.
- Itens conferidos nas fontes e segurados para apuração, sem publicar sem confirmação: 930 (luto de Leonir Possamai Vefago — homenagem do 2Linhas é pista; busca web sem confirmação independente de cidade, idade, velório/sepultamento nem autorização da família para foto; retorno 21h), 931 (abertura da 57ª Operação Golfinho em Torres — página oficial da Prefeitura confirma a solenidade desta segunda (28) às 14h no Morro do Farol, com prefeito Delci Dimer e 42º BPM, mas sem efetivo, período nem distribuição por praias; sem matéria nova só da solenidade, atualizar a cobertura da Operação Verão quando houver serviço confirmado; retorno 21h), 932 (veículos guinchados na Avenida Itapeva, Torres — relato de perfil local, sem manifestação da Prefeitura/fiscalização nem da Brigada Militar sobre trecho, regra, quantidade, multas e retirada; retorno 21h) e 933 (incêndio em cozinha no bairro Renascer, Criciúma, fato de sábado 26 — sem confirmação no CBMSC e segurado pela meta 50/10/40; retorno 21h ou arquivar). Pendentes prioritários rechecados sem confirmação oficial nova: 915 (Lagoinha sem luz/água) e 925 (poste/fiação no Jardim Ultramar, Balneário Gaivota — busca sem confirmação de Celesc/Prefeitura/Bombeiros) e 929 (Lei Municipal nº 1.102/2021 de fogos com estampido na Gaivota — lei/multa/canal de denúncia não confirmados na Prefeitura/Câmara). Celesc sem balanço novo localizado — último de 27/12 às 19h45 (Regional Criciúma 179, Gaivota 1, Sombrio 40), sem regredir. Sem fato novo verificado, nenhuma matéria nova nem atualização de URL nesta hora — nada inventado para preencher a edição.
- Checagem editorial: sitemap-news.xml podado de 1 entrada vencida fora da janela de 48h (Içara, 26/12 às 18h45) pelo editorial_freshness --prune-news-sitemap, sem apagar matéria nem mudar data. Validações saída zero: portal_identity --check PASS (1.886 páginas), editorial_municipal PASS (604 registros, 0 regressões), verify_portal PASS (604 registros, 607 HTML), fonte_curta validar (488 links, 0 erros), auditoria-portal saída 0 (últimas 20: Sombrio+Gaivota 45%, Criciúma 5%, demais 50%; meta 50/10/40 é referência). Conferência ao vivo (cache furado, user-agent mobile): noticias.json idêntico ao local por MD5 (604 registros, Alpha fixada em 1º, matéria de Maracajá das 18h em seguida), primeira entrada do feed.xml segue a matéria de Maracajá das 18h, home HTTP 200. Instagram: sem matéria nova, sem carrossel/story nesta hora (fila das 18h segue guardada pelo 429 na @portallivresom, sem regerar; conta menor sem post); nada na Telemensagem Alpha, sem Reel nesta rotina. Sem texto de canal do WhatsApp (sem notícia nova) e sem IndexNow (sem URL nova/atualizada). Publicado só este registro e a poda do sitemap-news. Sem gastos.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {"LOG-MESTRE-PORTAL.md": merged_log,
         "sitemap-news.xml": (BASE / "sitemap-news.xml").read_bytes(),
         "sync-check-edicao-19h-20261228.py": (BASE / "sync-check-edicao-19h-20261228.py").read_bytes(),
         "push-log-edicao-19h-20261228.py": Path(__file__).read_bytes()}
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}); print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Log edição 19h 28/12/2026: sem fato novo publicável, itens 930-933 em apuração; poda sitemap-news 48h", "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False}); assert st == 200, (st, upd)
print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
