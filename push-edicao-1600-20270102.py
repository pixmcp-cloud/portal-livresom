import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE=Path.home()/"workspace/portal-livresom"
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
BASE_HEAD="9002273927e127210d6d93d392d6b1e30a9c0f63"
SLUGS=["torres-falta-luz-litoral-norte-15042-unidades-sabado-ceee-equatorial",
       "torres-banho-mar-assistido-tercas-janeiro-guaritas-praia-acessivel"]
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
marker="## 2027-01-02 16:00 (Brasília) — Edição das 16h PUBLICADA (itens 1151/1152 do coletor, Torres) (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Edição horária executando o coletor das 15:21, sem revarrer (decisão 28/12). Base sincronizada com a main oficial {head[:12]} antes de editar (noticias.json, feed.xml, Log Mestre, fontes-links.json e index.html com blob SHA idêntico ao remoto; catálogo 678 registros, Alpha fixada em 1º, sem restaurar local velho, sem force push). Itens 1143, 1145 e 1148 seguem "apurar" sem confirmação primária nova; nenhuma urgência 🔴 URGENTE nesta hora.
- 1151 PUBLICADO torres-banho-mar-assistido-tercas-janeiro-guaritas-praia-acessivel (serviço conferido na fonte primária Prefeitura de Torres: Programa Rede Praia Acessível 2027, banho assistido às terças de janeiro das 9h30 às 15h30 — 05/01 Guarita 04 Molhes, 12/01 Guarita 10 Praia da Cal, 19/01 Guarita 11 Parque da Guarita, 26/01 Guarita 17 Itapeva; público pessoas com deficiência, mobilidade reduzida, idosos e quem precisar de apoio; sem afirmar gratuidade nem inscrição, que a divulgação não cita; cards premium separados por data/local/público/como participar; capa foto-realista inédita timbrada -limpo 90.124 bytes conferida visualmente + OG 1200x630, legenda Imagem ilustrativa; áudio sino 3s + narração 1.15x voz Stalwart Gong conferida no TTS, 46,6s mean -21,6/max -2,5 dB; fonte TORRES2027-01 só no bloco final, sem link de saída no corpo; retorno 05/01 na mesma URL).
- 1152 PUBLICADO torres-falta-luz-litoral-norte-15042-unidades-sabado-ceee-equatorial (atribuído, sem número só de Torres: 15.042 unidades sem luz em 23 municípios do Litoral Norte pouco antes das 9h de sábado, levantamento Litoral na Rede via Folha do Litoral Norte, Torres entre as mais afetadas com Arroio do Sal, Caraá e Mostardas; CEEE Equatorial 43,5 mil clientes sem luz às 9h na sua área, pico de 485,5 mil na quarta às 19h50, 530 equipes, sem previsão precisa de normalização; balanço da manhã identificado como tal, sem apresentar como número das 16h; cards premium separados; capa foto-realista inédita timbrada -limpo conferida visualmente + OG 1200x630, legenda Imagem ilustrativa; áudio sino 3s + narração 1.15x voz Stalwart Gong conferida no TTS, 50,2s mean -21,6/max -2,5 dB; fonte TORRES2027-02 só no bloco final).
- Player compacto via meta portal:audio exatamente 1 nas duas páginas, travas player antigo e código cru zeradas. feed.xml regenerado com tools/gerar-feed.py --limite 50 (primeiras entradas: falta de luz e banho assistido, ambas das 16h), sitemaps atualizados (sitemap-news 16 URLs só últimas 48h, 1 vencida retirada), home-audio e cidades/torres.html pelo gerador oficial. Validações saída zero: portal_identity --check PASS (2.014 páginas), editorial_municipal PASS (0 regressões), verify_portal PASS (680/684), fonte_curta validar 734 links 0 erros, auditoria capas repetidas 0 e últimas 20 Sombrio+Gaivota 50% / Criciúma 0%. Sem mudança de identidade/layout/feed visual, nada na Telemensagem Alpha nem na conta menor, sem Reel nesta rotina horária, sem gastos.
- Publicação pela Contents API arquivo a arquivo (catálogo por último, Log no fim). Instagram: conta maior @portallivresom segue em limite diário 429 desde a rodada das 12h — sem gerar novo carrossel/story nesta hora (regra da fila 429); as duas matérias de Torres entram na fila quando liberar, conferindo duplicidade, com @prefeituratorres verificado na legenda do banho assistido; menor só emergência (nenhuma). Conferência ao vivo/IndexNow registrados a seguir.
"""
merged_log=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml","cidades/torres.html",
 "edicao-1600-20270102.py",
 "noticias/torres-banho-mar-assistido-tercas-janeiro-guaritas-praia-acessivel.html",
 "audios/torres-banho-mar-assistido-tercas-janeiro-guaritas-praia-acessivel.mp3",
 "images/torres-banho-assistido-praia-acessivel-20270102-limpo.webp",
 "images/torres-banho-assistido-praia-acessivel-20270102-og-limpo.jpg",
 "noticias/torres-falta-luz-litoral-norte-15042-unidades-sabado-ceee-equatorial.html",
 "audios/torres-falta-luz-litoral-norte-15042-unidades-sabado-ceee-equatorial.mp3",
 "images/torres-falta-luz-equipe-reparo-rede-20270102-limpo.webp",
 "images/torres-falta-luz-equipe-reparo-rede-20270102-og-limpo.jpg"]:
    files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-edicao-1600-20270102.py"]=Path(__file__).read_bytes()
def put_file(path,data):
    st,c=req("GET",f"{API}/contents/{path}?ref=main")
    payload={"message":f"Edição 16h 02/01/2027 (itens 1151/1152 Torres): {path}","content":base64.b64encode(data).decode(),"branch":"main"}
    if st==200 and c.get("sha"): payload["sha"]=c["sha"]
    st,r=req("PUT",f"{API}/contents/{path}",payload)
    assert st in (200,201),(path,st,r)
    print("put",path,len(data),r["commit"]["sha"][:12])
    return r["commit"]["sha"]
ordem=[f for f in files if f not in ("noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml","cidades/torres.html","LOG-MESTRE-PORTAL.md")]
ordem+=["fontes-links.json","home-audio.json","cidades/torres.html","sitemap.xml","sitemap-news.xml","feed.xml","noticias.json","LOG-MESTRE-PORTAL.md"]
last=None
for path in ordem:
    last=put_file(path,files[path])
print("ultimo commit",last)
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
print("local sincronizado")
