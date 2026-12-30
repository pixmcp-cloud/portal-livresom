import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD = "96b090ecdbb3594e8d98336eef4cc6ce5fba2590"
NOVO = "celesc-sul-sc-vendavais-23-26-dezembro-15-mil-37-mil-unidades-sem-luz"
ALTERADOS = ["reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis",
             "maracaja-ponto-facultativo-24-31-dezembro-ambulancia-24h-pronto-atendimento"]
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
assert novos == [NOVO] and sorted(alterados) == sorted(ALTERADOS), (novos, alterados)
assert staged[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 18:00 (Brasília) — Edição das 18h: Celesc regional, vistoria do PPCI em Torres e lembrete de Maracajá (coletor 1035–1037) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 17:21 de 30/12. Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, index.html, LOG-MESTRE, LOG-REGRAS, sitemaps, home-audio e fontes-links idênticos aos remotos por hash de blob; {len(remote)} registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova.
- Item 1034 (CDL Araranguá) JÁ PUBLICADO às 17:44 com material do Maikon na mesma URL, com a lista completa dos 25 ganhadores — não duplicado nesta edição. Item 1036 (Maracajá ponto facultativo 31/12) já tinha matéria de 23/12 com os plantões (Decreto 204/2026): virou atualização de serviço na mesma URL, sem matéria nova duplicada.
- Matéria NOVA de Cidade noticias/{NOVO}.html (item 1035, Balneário Arroio do Silva/regional): gerente regional da Celesc, Marcelo de Vila Oliveira, detalhou em entrevista ao 2linhas.com que os vendavais de 23 e 26/12 deixaram cerca de 15 mil e 37 mil unidades sem luz e derrubaram 30 a 40 postes; Regional de Criciúma atende 23 municípios e cerca de 198 mil unidades; crédito em texto, sem copiar foto/vídeo. Cards premium separados. Capa foto-realista inédita timbrada logo Portal (-limpo, conferida visualmente, legenda Imagem ilustrativa, 101 KB) + OG 1200x630. Áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS, 53,2s, mean -21,3/max -2,5 dB, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas, Fonte CELESC2026-26 só no final.
- Atualização mesma URL reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis (item 1037): vistoria técnica Prefeitura + Corpo de Bombeiros nesta quarta (30) para aprovação do PPCI da Praia Grande, com Gabriel de Mello, Rubem Enedir Machado Silveira, Giane Farias, 1º Sargento Da Costa e Soldado Mayra; aprovação final ainda não anunciada, sem afirmar que já foi aprovado. Áudio novo só do fato novo -v7 (43,0s, mean -21,1/max -2,5 dB), Fonte REVEILLON2026-10 no bloco final.
- Atualização mesma URL maracaja-ponto-facultativo-24-31-dezembro-ambulancia-24h-pronto-atendimento (item 1036): lembrete de serviço — quinta (31) ponto facultativo, sexta (01/01) feriado nacional, retorno segunda (04/01), ambulância 24h e Pronto Atendimento Vila Beatriz 16h–22h. Áudio novo só do fato novo -v2 (34,0s, mean -20,8/max -1,8 dB), Fonte MARACAJAFIMDEANO2026-02 no bloco final.
- feed.xml regenerado (50, primeira entrada = matéria das 18h), sitemaps atualizados, home-audio e lista municipal de Balneário Arroio do Silva pelo gerador oficial, catálogo {len(staged)} com Alpha fixada em 1º, CDL e tempo Sombrio/Gaivota antes da nova. Validações saída zero antes do push: portal_identity --check PASS (1.961 páginas), editorial_municipal PASS ({len(staged)} registros, 0 regressões), verify_portal PASS, fonte_curta validar (629 links, 0 erros), auditoria-portal capas repetidas 0 (últimas 20: Sombrio+Gaivota 20%, Criciúma 0%, demais 80%). Sem mudança layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "edicao-1800-20261230.py", "cidades/arroio-do-silva.html", "cidades/torres.html", "cidades/maracaja.html",
          f"noticias/{NOVO}.html",
          "noticias/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis.html",
          "noticias/maracaja-ponto-facultativo-24-31-dezembro-ambulancia-24h-pronto-atendimento.html",
          "images/celesc-equipe-rede-sul-sc-20261230-limpo.webp",
          "images/celesc-equipe-rede-sul-sc-20261230-og-limpo.jpg",
          f"audios/{NOVO}.mp3",
          "audios/reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis-v7.mp3",
          "audios/maracaja-ponto-facultativo-24-31-dezembro-ambulancia-24h-pronto-atendimento-v2.mp3"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1800-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {
    "message": "18h 30/12/2026: Celesc regional, PPCI Torres e lembrete Maracaja (coletor 1035-1037)",
    "tree": nt["sha"], "parents": [head]}); assert st in (200, 201), st
print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
