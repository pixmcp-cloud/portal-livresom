import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD="f863b27a597343f04927d20c1541223fab4cff3f"
SLUGS=["sao-joao-do-sul-br-101-filas-dois-sentidos-pedagio-sabado-2-janeiro",
       "criciuma-morre-beto-barata-ex-vice-prefeito-acic-79-anos"]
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
assert novos==SLUGS and alterados==[]
assert staged[0]==remote[0] and staged[0].get("fixado")
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2027-01-02 17:00 (Brasília) — Edição das 17h PUBLICADA (itens 1154/1155 do coletor; 1156 segue apurar) (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Edição horária executando o coletor das 16:21, sem revarrer (decisão 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, Log Mestre, fontes-links.json, index.html, LOG-REGRAS, sitemaps e home-audio com blob SHA idêntico ao remoto; catálogo 680 registros, Alpha fixada em 1º, sem restaurar local velho, sem force push). Item 1156 (Lucas Dalló/Câmara de Criciúma) segue "apurar": buscas só confirmam que ele assumirá a vaga de Miri Dagostim (posse no Funsab em 29/12), sem data/hora de posse confirmada na Câmara — nada publicado sobre a posse. Itens 1143, 1145 e 1148 idem, sem confirmação primária nova; nenhuma urgência 🔴 URGENTE nesta hora.
- 1154 PUBLICADO sao-joao-do-sul-br-101-filas-dois-sentidos-pedagio-sabado-2-janeiro (serviço de trânsito atribuído ao 2linhas.com, registro das 16h06 de sábado: filas nos dois sentidos perto da praça de pedágio de São João do Sul, sem acidente nem interdição relatados, sem inventar extensão de fila; caixa de validade da tarde de sábado; Operação Ano Novo da PRF até domingo 03/01 e orientação de horário da concessionária; cards premium separados; capa foto-realista inédita timbrada -limpo 119.826 bytes conferida visualmente + OG 1200x630, legenda Imagem ilustrativa; áudio sino 3s + narração 1.15x voz Dynamic Sparkler/Trânsito conferida no TTS, 52,1s mean -22,8/max -2,5 dB; fonte BR1012027-01 só no bloco final, sem link de saída no corpo; retorno domingo 03/01 na mesma URL com o fluxo de retorno).
- 1155 PUBLICADO criciuma-morre-beto-barata-ex-vice-prefeito-acic-79-anos (conferido no Portal Conexão Sul com Adelor Lessa/portal 4oito e em segunda fonte com nota da Acic e fala do presidente Franke Hobold: Carlos Alberto Barata, 79 anos, morreu na noite de sexta 01/01, ex-vice-prefeito eleito em 2000, ex-presidente da Acic no início dos anos 1990, Sinduscon Sul e Regional Sul da Fiesc, fundador/dirigente da BBS, restauração do Paço Municipal após o incêndio de 2016; despedida sábado 02/01 no Crematório Milenium a partir das 10h, cerimônia às 18h; sem afirmar causa da morte; cards premium separados; capa foto-realista inédita de luto timbrada -limpo 88.252 bytes conferida visualmente + OG 1200x630, legenda Imagem ilustrativa; áudio sino 3s + narração 1.15x voz Stalwart Gong conferida no TTS, 61,7s mean -22,1/max -2,5 dB; fonte CRICIUMA2027-01 só no bloco final, sem link de saída no corpo).
- Player compacto via meta portal:audio exatamente 1 nas duas páginas, travas player antigo e código cru zeradas. feed.xml regenerado com tools/gerar-feed.py --limite 50 (primeiras entradas: BR-101 São João do Sul e Beto Barata, ambas das 17h), sitemaps atualizados (sitemap-news 18 URLs só últimas 48h), home-audio e cidades/criciuma.html + cidades/sao-joao-do-sul.html pelo gerador oficial. Validações saída zero: portal_identity --check PASS (2.016 páginas), editorial_municipal PASS (0 regressões), verify_portal PASS (682/686), fonte_curta validar 736 links 0 erros, auditoria capas repetidas 0 e últimas 20 Sombrio+Gaivota 45% / Criciúma 5%. Sem mudança de identidade/layout/feed visual, nada na Telemensagem Alpha nem na conta menor, sem Reel nesta rotina horária, sem gastos.
- Publicação pela Contents API arquivo a arquivo (catálogo por último, Log no fim). Instagram: conta maior @portallivresom segue em limite diário 429 desde a rodada das 12h — sem gerar novo carrossel/story nesta hora (regra da fila 429); as duas matérias entram na fila quando liberar, conferindo duplicidade; menor só emergência (nenhuma). Conferência ao vivo/IndexNow registrados a seguir.
"""
merged_log=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml",
 "cidades/criciuma.html","cidades/sao-joao-do-sul.html","edicao-1700-20270102.py",
 "noticias/sao-joao-do-sul-br-101-filas-dois-sentidos-pedagio-sabado-2-janeiro.html",
 "audios/sao-joao-do-sul-br-101-filas-dois-sentidos-pedagio-sabado-2-janeiro.mp3",
 "images/sao-joao-do-sul-br101-filas-pedagio-20270102-limpo.webp",
 "images/sao-joao-do-sul-br101-filas-pedagio-20270102-og-limpo.jpg",
 "noticias/criciuma-morre-beto-barata-ex-vice-prefeito-acic-79-anos.html",
 "audios/criciuma-morre-beto-barata-ex-vice-prefeito-acic-79-anos.mp3",
 "images/criciuma-beto-barata-luto-flores-20270102-limpo.webp",
 "images/criciuma-beto-barata-luto-flores-20270102-og-limpo.jpg"]:
    files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-edicao-1700-20270102.py"]=Path(__file__).read_bytes()
def put_file(path,data):
    st,c=req("GET",f"{API}/contents/{path}?ref=main")
    payload={"message":f"Edição 17h 02/01/2027 (itens 1154/1155): {path}","content":base64.b64encode(data).decode(),"branch":"main"}
    if st==200 and c.get("sha"): payload["sha"]=c["sha"]
    st,r=req("PUT",f"{API}/contents/{path}",payload)
    assert st in (200,201),(path,st,r)
    print("put",path,len(data),r["commit"]["sha"][:12])
    return r["commit"]["sha"]
ordem=[f for f in files if f not in ("noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml","cidades/criciuma.html","cidades/sao-joao-do-sul.html","LOG-MESTRE-PORTAL.md")]
ordem+=["fontes-links.json","home-audio.json","cidades/criciuma.html","cidades/sao-joao-do-sul.html","sitemap.xml","sitemap-news.xml","feed.xml","noticias.json","LOG-MESTRE-PORTAL.md"]
last=None
for path in ordem:
    last=put_file(path,files[path])
print("ultimo commit",last)
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
