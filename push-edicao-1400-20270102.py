import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"
STAGE=Path("/tmp/stage1400")
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD="bb5e6bc8fd3303d1cc2c250f5e05604de1ea80b1"
SLUG_S="balneario-gaivota-shows-gratuitos-sabado-2-domingo-3-janeiro-vanera-vanerah-terceira-avenida"
SLUG_P="balneario-gaivota-cinco-perigos-praia-verao-como-se-proteger"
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
assert head==BASE_HEAD,f"main moveu {BASE_HEAD} -> {head}; reconciliar"
remote=json.loads(fetch("noticias.json",head));staged=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
rslugs={d["slug"]:d for d in remote}
novos=[d["slug"] for d in staged if d["slug"] not in rslugs]
alterados=[d["slug"] for d in staged if d["slug"] in rslugs and d!=rslugs[d["slug"]]]
print("remote",len(remote),"staged",len(staged),"novos",novos,"alterados",alterados)
assert novos==[SLUG_S,SLUG_P] and alterados==[]
assert staged[0]==remote[0] and staged[0].get("fixado")
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2027-01-02 14:00 (Brasília) — Edição das 14h PUBLICADA + material do Maikon (shows Gaivota), reconciliados (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Duas frentes simultâneas às 14h sobre a mesma main oficial {head[:12]} reconciliadas sem sobrescrever trabalho: (1) material enviado pelo Maikon às 14:00 (shows gratuitos em Balneário Gaivota sábado 02/01 Banda Vanera e DJ Carlos Becker e domingo 03/01 Grupo Vanerah e DJ Carlos Becker, às 21h na Terceira Avenida esquina Beira-Mar, entrada franca, segurança privada, gastronomia local, mesmo com chuva; ordem dele: espalha nas redes do Portal, nunca Alpha) e (2) edição horária das 14h executando o coletor (item 1144). Catálogo {len(remote)} -> {len(staged)}, Alpha fixada em 1º, sem restaurar local velho, sem force push. Coleta das 13:21: item 1148 (Guilherme Anselmo/Criciúma) segue "apurar" sem confirmação primária (família/Itamaraty), 1143 e 1145 idem; nenhuma urgência 🔴 URGENTE.
- PUBLICADO {SLUG_S} (cards premium separados por dia/local/estrutura; capa cartaz oficial inteiro com blur timbrada -limpo + OG 1200x630, galeria cartaz de domingo, crédito Prefeitura de Balneário Gaivota/divulgação; áudio sino 3s + narração 1.15x voz Stalwart Gong; fonte GAIVOTA2026-20 no bloco final).
- 1144 PUBLICADO {SLUG_P} (serviço: afogamentos, águas-vivas, temporais, crianças desaparecidas e insolação; orientações conferidas nas fontes primárias CBMSC Estação Verão 2026/2027 — banho em frente ao posto, app CBMSC Cidadão, pulseiras gratuitas, 193 — e Ministério da Saúde — insolação, 192; pauta Gaiva TV creditada em texto; cards premium separados por perigo + emergência; capa foto-realista inédita timbrada -limpo 107.904 bytes conferida visualmente + OG 1200x630, legenda Imagem ilustrativa; áudio sino 3s + narração 1.15x voz Stalwart Gong conferida no TTS, 66,2s mean -21,9/max -2,2 dB; fontes GAIVOTA2027-01/02/03 só no bloco final, sem link de saída no corpo).
- Player compacto via meta portal:audio exatamente 1 nas duas páginas, travas player antigo e código cru zeradas. feed.xml regenerado com tools/gerar-feed.py --limite 50 (primeiras entradas: shows Gaivota e cinco perigos, ambas das 14h), sitemaps atualizados (sitemap-news só últimas 48h), home-audio e cidades/gaivota.html pelo gerador oficial. Validações saída zero: portal_identity --check PASS (2.012 páginas), editorial_municipal PASS (0 regressões), verify_portal PASS (678/682), fonte_curta validar 732 links 0 erros, auditoria capas repetidas 0 e últimas 20 Sombrio+Gaivota 60% / Criciúma 0%. Sem mudança de identidade/layout/feed visual, nada na Telemensagem Alpha nem na conta menor, sem Reel nesta rotina horária, sem gastos.
- Publicação pela Contents API arquivo a arquivo (criação de blob segue 403 por e-mail não verificado; catálogo por último, Log no fim). Instagram: conta maior @portallivresom em limite diário 429 desde a rodada das 12h — carrossel/story dos shows prontos em instagram/gaivota-shows-fds-20270102/ e fila das 11h/12h sem regerar; matéria dos cinco perigos entra na fila quando liberar, conferindo duplicidade; menor só emergência (nenhuma). Conferência ao vivo/IndexNow registrados a seguir.
"""
merged_log=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files={}
for f in ["noticias.json","feed.xml","home-audio.json","sitemap-news.xml","cidades/gaivota.html",
 "gaivota-shows-fds-20270102.py","push-gaivota-shows-fds-20270102.py","edicao-1400-20270102.py",
 f"noticias/{SLUG_S}.html",f"audios/{SLUG_S}.mp3",
 "images/balneario-gaivota-verao-2-janeiro-banda-vanera-dj-carlos-becker-cartaz-20270102-limpo.webp",
 "images/balneario-gaivota-verao-3-janeiro-grupo-vanerah-dj-carlos-becker-cartaz-20270102-limpo.webp",
 "images/balneario-gaivota-verao-2-janeiro-banda-vanera-dj-carlos-becker-cartaz-20270102-og-limpo.jpg",
 "instagram/gaivota-shows-fds-20270102/legenda.txt",
 "instagram/gaivota-shows-fds-20270102/card-01-capa-limpo.jpg",
 "instagram/gaivota-shows-fds-20270102/card-02-limpo.jpg",
 "instagram/gaivota-shows-fds-20270102/story-limpo.jpg",
 f"noticias/{SLUG_P}.html",f"audios/{SLUG_P}.mp3",
 "images/balneario-gaivota-cinco-perigos-praia-verao-20270102-limpo.webp",
 "images/balneario-gaivota-cinco-perigos-praia-verao-20270102-og-limpo.jpg"]:
    files[f]=(BASE/f).read_bytes()
files["fontes-links.json"]=(STAGE/"fontes-links.json").read_bytes()
files["sitemap.xml"]=(STAGE/"sitemap.xml").read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-edicao-1400-20270102.py"]=Path(__file__).read_bytes()
def put_file(path,data):
    st,c=req("GET",f"{API}/contents/{path}?ref=main")
    payload={"message":f"Edição 14h 02/01/2027 (shows Gaivota + item 1144): {path}","content":base64.b64encode(data).decode(),"branch":"main"}
    if st==200 and c.get("sha"): payload["sha"]=c["sha"]
    st,r=req("PUT",f"{API}/contents/{path}",payload)
    assert st in (200,201),(path,st,r)
    print("put",path,len(data),r["commit"]["sha"][:12])
    return r["commit"]["sha"]
ordem=[f for f in files if f not in ("noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml","cidades/gaivota.html","LOG-MESTRE-PORTAL.md")]
ordem+=["fontes-links.json","home-audio.json","cidades/gaivota.html","sitemap.xml","sitemap-news.xml","feed.xml","noticias.json","LOG-MESTRE-PORTAL.md"]
last=None
for path in ordem:
    last=put_file(path,files[path])
print("ultimo commit",last)
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
