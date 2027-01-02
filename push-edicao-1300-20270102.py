import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"
STAGE=Path("/tmp/stage1300")
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD="03baaddb7c27b4c5224e9eb730821433c4832e6d"
def req(m,u,data=None):
    r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json");r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,timeout=300) as x: return x.status,read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code,read_json_response(e)
        except Exception: return e.code,{}
def fetch(f,ref):
    st,c=req("GET",f"{API}/contents/{f}?ref={ref}");assert st==200,(f,st)
    if c.get("content"): return base64.b64decode(c["content"])
    st,b=req("GET",f"{API}/git/blobs/{c['sha']}");assert st==200,(f,st)
    return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main");head=ref["object"]["sha"];print("main",head)
assert head in (BASE_HEAD,"a8c98738655469a1c57ccb82fd58381406f49e21"),f"main moveu {BASE_HEAD} -> {head}; reconciliar"
remote=json.loads(fetch("noticias.json",head));staged=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
rslugs={d["slug"]:d for d in remote}
novos=[d["slug"] for d in staged if d["slug"] not in rslugs]
alterados=[d["slug"] for d in staged if d["slug"] in rslugs and d!=rslugs[d["slug"]]]
print("remote",len(remote),"staged",len(staged),"novos",novos,"alterados",alterados)
assert novos==["balneario-arroio-silva-futebol-areia-taca-unesc-jogos-hoje-2-janeiro-15h-16h","meleiro-coleta-lixo-janeiro-comeca-4h-manha"]
assert set(alterados)=={"sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo","passo-torres-reveillon-industria-nacional"}
assert staged[0]==remote[0]
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2027-01-02 13:00 (Brasília) — Edição das 13h"
assert marker not in remote_log
entry=f"""{marker} PUBLICADA (executa o coletor, sem revarrer, Muse)
- Coleta das 12:21 sem fato novo (item 1147 só ignorados/já temos); edição das 13h publica a edição das 11h pronta e bloqueada desde as 11h (itens 1138–1141 da coleta das 10:21, conferidos na fonte primária às 11h), reconciliada sobre a main oficial {head[:12]} (catálogo {len(remote)} -> {len(staged)}, Alpha fixada em 1º, sem restaurar local velho, sem force push). Itens 1143 e 1145 seguem "apurar" sem confirmação primária; item 1144 (cinco perigos na praia da Gaivota, orientações CBMSC confirmadas) fica para a próxima edição, sem empilhar. Nenhuma urgência 🔴 URGENTE.
- 1138 ATUALIZADO na mesma URL sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo (bloco hr11:00, aviso amarelo INMET domingo 03/01 até 23h59 incluindo Sombrio e Balneário Gaivota, sábado também até 23h59, áudio v25 voz Clima, fonte TEMPO2027-07). 1139 ATUALIZADO na mesma URL passo-torres-reveillon-industria-nacional (desfecho: cerca de 2.500 pessoas em Bellatorres, Banda Indústria Nacional, vídeo institucional do Turismo, atrações gratuitas; áudio v2, fonte PASSO2027-01).
- 1140 PUBLICADO meleiro-coleta-lixo-janeiro-comeca-4h-manha (coleta começa às 4h da manhã durante janeiro, colocar resíduos com antecedência; dias/bairros não detalhados no aviso oficial, omitidos; fonte MELEIRO2027-01). 1141 PUBLICADO balneario-arroio-silva-futebol-areia-taca-unesc-jogos-hoje-2-janeiro-15h-16h (Taça UNESC hoje 15h Braslowa x Marcelo Soluções/VM/UC e 16h Ermo x Amigos do Bereta, Arena Sobre as Ondas, transmissão AVM Live anunciada; entrada não informada, omitida; fonte ARROIOVERAO2027-01). Capas foto-realistas inéditas timbradas (-limpo ≤120 KB) + OG 1200x630, legenda Imagem ilustrativa. Áudios sino 3s + narração 1.15x nas vozes das editorias, player compacto via meta portal:audio exatamente 1, travas player antigo e código cru zeradas nas 4 páginas, Fontes só no final sem link de saída no corpo, cards premium de serviço separados.
- feed.xml regenerado com tools/gerar-feed.py --limite 50 (primeira entrada = futebol de areia das 11h), sitemaps atualizados (sitemap-news só últimas 48h, gerador oficial), home-audio e listas municipais pelo gerador oficial (derivados: cidades/arroio-do-silva.html, cidades/meleiro.html, sitemap-news.xml). Validações saída zero: portal_identity --check PASS (2.013 páginas), editorial_municipal PASS (0 regressões), verify_portal PASS (676/680), auditoria capas repetidas 0 e últimas 20 Sombrio+Gaivota 60%. Sem mudança de identidade/layout/feed, nada na Telemensagem Alpha nem na conta menor, sem Reel nesta rotina, sem gastos. Instagram só @portallivresom maior: carrossel 2 cards + story prontos em instagram/edicao-1100-20270102/ marcando @prefeituradoarroio e @prefeiturameleiro; publicação pela Contents API arquivo a arquivo (criação de blob segue 403 por e-mail não verificado; catálogo por último, Log no fim); conferência ao vivo/IndexNow registrados a seguir.
"""
merged_log=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files={}
for f in ["noticias.json","feed.xml","home-audio.json","sitemap-news.xml",
 "edicao-1100-20270102.py","edicao-1300-20270102.py",
 "noticias/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo.html",
 "audios/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo-v25.mp3",
 "noticias/passo-torres-reveillon-industria-nacional.html",
 "audios/passo-torres-reveillon-industria-nacional-v2.mp3",
 "noticias/meleiro-coleta-lixo-janeiro-comeca-4h-manha.html",
 "audios/meleiro-coleta-lixo-janeiro-comeca-4h-manha.mp3",
 "images/meleiro-coleta-lixo-janeiro-4h-20270102-limpo.webp",
 "images/meleiro-coleta-lixo-janeiro-4h-20270102-og-limpo.jpg",
 "noticias/balneario-arroio-silva-futebol-areia-taca-unesc-jogos-hoje-2-janeiro-15h-16h.html",
 "audios/balneario-arroio-silva-futebol-areia-taca-unesc-jogos-hoje-2-janeiro-15h-16h.mp3",
 "images/balneario-arroio-silva-futebol-areia-taca-unesc-20270102-limpo.webp",
 "images/balneario-arroio-silva-futebol-areia-taca-unesc-20270102-og-limpo.jpg",
 "cidades/arroio-do-silva.html","cidades/meleiro.html",
 "instagram/edicao-1100-20270102/legenda.txt",
 "instagram/edicao-1100-20270102/card-01-arroio-limpo.jpg",
 "instagram/edicao-1100-20270102/card-02-meleiro-limpo.jpg",
 "instagram/edicao-1100-20270102/story-limpo.jpg"]:
    files[f]=(BASE/f).read_bytes()
files["fontes-links.json"]=(STAGE/"fontes-links.json").read_bytes()
files["sitemap.xml"]=(STAGE/"sitemap.xml").read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-edicao-1300-20270102.py"]=Path(__file__).read_bytes()
def put_file(path,data):
    st,c=req("GET",f"{API}/contents/{path}?ref=main")
    payload={"message":f"Edição 13h 02/01/2027 (itens 1138-1141): {path}","content":base64.b64encode(data).decode(),"branch":"main"}
    if st==200 and c.get("sha"): payload["sha"]=c["sha"]
    st,r=req("PUT",f"{API}/contents/{path}",payload)
    assert st in (200,201),(path,st,r)
    print("put",path,len(data),r["commit"]["sha"][:12])
    return r["commit"]["sha"]
ordem=[f for f in files if f not in ("noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml","cidades/arroio-do-silva.html","cidades/meleiro.html","LOG-MESTRE-PORTAL.md","instagram/edicao-1100-20270102/legenda.txt")]
ordem+=["fontes-links.json","home-audio.json","cidades/arroio-do-silva.html","cidades/meleiro.html","sitemap.xml","sitemap-news.xml","feed.xml","noticias.json","LOG-MESTRE-PORTAL.md"]
last=None
for path in ordem:
    last=put_file(path,files[path])
print("ultimo commit",last)
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
