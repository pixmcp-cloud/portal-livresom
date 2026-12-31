import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "94e17a183d6782b374d957826bb7277d3840ac8f"
SLUG = "morro-grande-colisao-carro-caminhao-sc-447-motorista-gravemente-ferido"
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
assert novos == [] and alterados == [SLUG], (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 23:00 (Brasília) — Edição das 23h: transfusão de sangue no atendimento aeromédico de Morro Grande (coletor 1050) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor 22:21, sem revarrer (decisão do Maikon de 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemap.xml, sitemap-news.xml, home-audio, fontes-links e cidades/sombrio idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- Atualização mesma URL noticias/{SLUG}.html (item 1050): bloco datado hr23:00 — motorista gravemente ferido na colisão carro x caminhão de terça-feira (29), por volta das 16h30, no km 36,5 da SC-447, perto do acesso ao Morro Chato, recebeu transfusão de sangue no atendimento aeromédico antes de ser levado ao Hospital São José, em Criciúma, segundo o ND Mais; publicação do perfil do SAMU de Criciúma nesta quarta-feira (30) informa transfusão de sangue total ainda na cena, com apoio do SAER, estabilização e condução ao hospital de referência. Divergência nomeada: idade 81 anos (ND Mais e Revista Única) x 82 anos (Portal Engeplus), sem cravar; estado de saúde atualizado não divulgado até a noite de 30/12, retorno para boletim oficial. Cards premium separados, assinatura Por Maikon Cristian. Áudio novo só do fato novo -v2, sino 3s + narração 1.15x voz Trânsito Dynamic Sparkler avocado_v2:melody conferida no retorno do TTS, 49,5s, mean -22,5/max -2,3 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte MORRO2026-03 só no final.
- SEGURADOS apurar: 1046 (árvore SC-449 sem confirmação da Defesa Civil), 1048 (gustnado Torres sem confirmação meteorológica), 1042/1044 (filas/acidente Rodovia José Tiscoski sem confirmação primária), 1027/1031/1038/1039 seguem apurar; Garota Verão (1009) sem desfecho oficial divulgado até as 22:21.
- feed.xml regenerado (50, primeira entrada = matéria nova das 22h, cinema de Sombrio; atualização das 23h não é matéria nova), sitemap-news 48h com 49 entradas sem duplicadas/futuras, catálogo {len(staged)} com Alpha fixada em 1º e Morro Grande atualizado logo depois. Validações saída zero antes do push: portal_identity --check PASS (1.969 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (648 links, 0 erros), auditoria-portal últimas 20: Sombrio+Gaivota 20%, Criciúma 0%, demais 80%. Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, horóscopo já renovado hoje sem áudios, sem gastos. Instagram @portallivresom maior em fila 429 do dia — slug em fila sem regerar, menor só emergência (nenhuma). Conferência ao vivo registrada a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-2300-20261230.py", "cidades/morro-grande.html",
          f"noticias/{SLUG}.html", f"audios/{SLUG}-v2.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-2300-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "23h 30/12/2026: transfusao de sangue no atendimento aeromedico de Morro Grande (1050, mesma URL); demais itens segurados apurar",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
