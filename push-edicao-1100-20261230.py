import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
TEMPO = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
MELEIRO = "meleiro-coleta-lixo-quinta-31-dezembro-horario-especial-10h"
TORRES = "torres-feira-artesanato-praca-getulio-vargas-30-dezembro-3-janeiro"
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
remote = json.loads(fetch("noticias.json", head)); local = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rslugs = {d["slug"]: d for d in remote}
novos = [d["slug"] for d in local if d["slug"] not in rslugs]
alterados = [d["slug"] for d in local if d["slug"] in rslugs and d != rslugs[d["slug"]]]
print("remote", len(remote), "local", len(local), "novos", novos, "alterados", alterados)
assert len(remote) == 643 and len(local) == 645 and sorted(novos) == sorted([MELEIRO, TORRES]) and alterados == [TEMPO], (novos, alterados)
assert local[0] == remote[0]
remote_log = fetch("LOG-MESTRE-PORTAL.md", head).decode("utf-8")
marker = "## 2026-12-30 11:00 (Brasília) — Edição das 11h: calor de até 40°C e temporais em Sombrio/Gaivota, coleta de lixo em Meleiro na quinta (31) e Feira de Artesanato de Torres (itens 1012, 1013 e 1014 do coletor) (Muse)"
assert marker not in remote_log
entry = f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 10:21 de 30/12, itens 1012 (Sombrio + Balneário Gaivota, PRIORIDADE, atualizar), 1013 (Meleiro, publicar) e 1014 (Torres, publicar); item 1015 (Criciúma/Vila Manaus) segue apurar, sem publicar, por falta de nota primária da PM e com adolescente envolvido. Base sincronizada com a main oficial d70144f869f1 antes de editar (catálogo, feed, home, Log Mestre, Log de Regras, sitemaps, home-audio, fontes-links e as páginas do tempo e do Réveillon de Torres idênticos aos remotos por hash de blob; 643 registros, Alpha fixada primeiro; sem restaurar local velho, sem force push). Sem urgência indispensável nova; segurados 983/986/987/992/997/1011 seguem sem confirmação nova, conforme o coletor. Horários dos shows do Réveillon de Torres conferidos na matéria: atrações constam, horários detalhados não — retorno mantido, sem atualizar sem fonte primária em texto nesta hora.
- Item 1012 ATUALIZADO na mesma URL noticias/{TEMPO}.html: Defesa Civil SC, avisos nº 232/2026 (calor) e nº 231/2026 (temporais) elaborados às 9h de hoje pelos meteorologistas Augusto Pereira e Jéssica Silva, conferidos nas páginas oficiais — máximas de 38°C a 40°C no Litoral Sul incluindo Sombrio e Balneário Gaivota (divergência nomeada: previsão nº 364/2026 das 5h falava máxima perto de 38°C), calor pontual de um dia, 5°C a 10°C acima da média, frente fria reduz na quinta (31); temporais da tarde de hoje ao início da madrugada de quinta, risco moderado/alto para destelhamentos, rede elétrica, galhos/árvores, alagamentos e enxurradas, raios, rajadas e granizo. Cards premium separados, áudio novo só do fato novo (sino 3s + narração 1.15x, voz Clima avocado_v2:vdc_5723 conferida no retorno do TTS, 74,8s, mean -22,2 dB/max -2,5 dB, arquivo -v11), player compacto via meta portal:audio exatamente 1, travas de player antigo e código cru zeradas, Fontes TEMPO2026-43 e TEMPO2026-44 só no bloco final.
- Item 1013 PUBLICADO em noticias/{MELEIRO}.html: Prefeitura de Meleiro informou nesta quarta (30) coleta de lixo normal na quinta-feira (31), véspera de Ano Novo, em horário especial a partir das 10h, com resíduos colocados com antecedência — conferido na publicação oficial @prefeiturameleiro. Cards premium de serviço, capa foto real inédita conferida visualmente (Emanoele Daiane/Prefeitura de Cuiabá, imagem ilustrativa, WebP 110 KB) + OG 1200×630, áudio sino 3s + 1.15x voz padrão conferida no TTS (41,0s, mean -21,2/max -1,9 dB), player compacto, travas zeradas, Fonte MELEIRO2026-03 só no final.
- Item 1014 PUBLICADO em noticias/{TORRES}.html: Feira de Artesanato de Torres de hoje (30) a domingo (3 de janeiro), das 17h às 23h, na Praça Getúlio Vargas, peças feitas à mão por artesãos locais, realização da Casa da Terra e do Artesanato com apoio da Secretaria de Trabalho, Indústria e Comércio, sem afirmar gratuidade (não informada) — conferido na publicação oficial @prefeituratorres. Cards premium separados, capa foto real inédita conferida visualmente (Prefeitura de Piracicaba/divulgação, imagem ilustrativa, WebP 99 KB) + OG 1200×630, áudio sino 3s + 1.15x voz padrão conferida no TTS (41,6s, mean -21,4/max -1,1 dB), player compacto, travas zeradas, Fonte FEIRATORRES2026-01 só no final.
- Pipeline: noticias.json 645 com Alpha fixada em 1º, feed.xml regenerado (50 matérias, primeira entrada = Feira de Torres), sitemaps e listas municipais de Meleiro/Torres pelo gerador oficial, home-audio atualizado. Validações saída zero antes do push: portal_identity --check PASS (1.947 páginas), editorial_municipal PASS (645 registros, 0 regressões), verify_portal PASS, fonte_curta validar (598 links, 0 erros), auditoria-portal capas repetidas 0 (últimas 20: Sombrio+Gaivota 35%, Criciúma 0%, demais 65%). Sem mudança de layout/identidade/feed, nada na Telemensagem Alpha, sem Reel nesta rotina, sem gastos. Instagram e conferência ao vivo registrados a seguir.
"""
merged_log = (remote_log.rstrip("\n") + "\n\n" + entry).encode("utf-8")
files = {}
for f in ["noticias.json", "feed.xml", "home-audio.json", "fontes-links.json", "sitemap.xml", "sitemap-news.xml",
          "cidades/meleiro.html", "cidades/torres.html", "edicao-1100-20261230.py", "sync-check-edicao-1100-20261230.py",
          f"noticias/{TEMPO}.html", f"audios/{TEMPO}-v11.mp3",
          f"noticias/{MELEIRO}.html", f"audios/{MELEIRO}.mp3",
          "images/meleiro-coleta-lixo-31-dezembro-20261230-limpo.webp",
          "images/meleiro-coleta-lixo-31-dezembro-20261230-limpo-og-limpo.jpg",
          f"noticias/{TORRES}.html", f"audios/{TORRES}.mp3",
          "images/torres-feira-artesanato-praca-getulio-vargas-20261230-limpo.webp",
          "images/torres-feira-artesanato-praca-getulio-vargas-20261230-limpo-og-limpo.jpg"]:
    files[f] = (BASE / f).read_bytes()
files["LOG-MESTRE-PORTAL.md"] = merged_log
files["push-edicao-1100-20261230.py"] = Path(__file__).read_bytes()
st, ci = req("GET", f"{API}/git/commits/{head}"); tree_sha = ci["tree"]["sha"]
tree = []
for path, data in files.items():
    st, blob = req("POST", API + "/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    assert st in (200, 201), (path, st)
    tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}); print("blob", path, len(data))
st, nt = req("POST", API + "/git/trees", {"base_tree": tree_sha, "tree": tree}); assert st in (200, 201), st
st, commit = req("POST", API + "/git/commits", {"message": "Edicao 11h 30/12/2026: calor de ate 40 graus e temporais em Sombrio/Gaivota, coleta de lixo em Meleiro na quinta (31) e Feira de Artesanato de Torres (itens 1012, 1013 e 1014 do coletor)", "tree": nt["sha"], "parents": [head]})
assert st in (200, 201), st; print("commit", commit["sha"])
st, upd = req("PATCH", API + "/git/refs/heads/main", {"sha": commit["sha"], "force": False})
assert st == 200, (st, upd); print("main atualizada", upd["object"]["sha"])
(BASE / "LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
