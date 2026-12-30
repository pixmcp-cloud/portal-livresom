import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
NOVOS=["bom-dia-amesc-2026-12-30","sombrio-pm-apreende-arma-calibre-22-sao-jose-envolvidos-delegacia",
"sombrio-pm-brigada-militar-recuperam-mercadorias-furtadas-quatro-suspeitos",
"morro-grande-colisao-carro-caminhao-sc-447-motorista-gravemente-ferido"]
ALT=["sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo",
"balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro",
"balneabilidade-ima-relatorio-4-gaivota-6-de-7-pontos-proprios-22-dezembro",
"santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro"]
def req(m,u,data=None):
    r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json"); r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,timeout=300) as x: return x.status,read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code,read_json_response(e)
        except Exception: return e.code,{}
def fetch(f,ref):
    st,c=req("GET",f"{API}/contents/{f}?ref={ref}"); assert st==200,(f,st)
    if c.get("content"): return base64.b64decode(c["content"])
    st,b=req("GET",f"{API}/git/blobs/{c['sha']}"); assert st==200,(f,st)
    return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main"); head=ref["object"]["sha"]; print("main",head)
remote=json.loads(fetch("noticias.json",head)); local=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
rslugs={d["slug"]:d for d in remote}
novos=[d["slug"] for d in local if d["slug"] not in rslugs]
alterados=[d["slug"] for d in local if d["slug"] in rslugs and d!=rslugs[d["slug"]]]
print("remote",len(remote),"local",len(local),"novos",novos,"alterados",alterados)
assert len(remote)==638 and len(local)==642 and novos==NOVOS and set(alterados)==set(ALT),(novos,alterados)
assert local[0]==remote[0]
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2026-12-30 06:00 (Brasília) — Edição das 06h: Bom Dia AMESC, Sombrio PM (arma e furto), Morro Grande SC-447 e atualizações tempo/Gaivota/balneabilidade/Santa Rosa (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 23:21 de 29/12 (itens 1000–1003) e rodada completa das 05:21 de 30/12 (itens 1004–1007). Base sincronizada com a main oficial 7b060ea27ca1 antes de editar (catálogo remoto = local, 638 registros, Alpha fixada primeiro; sem restaurar local velho, sem force push; Log Mestre mesclado do remoto).
- Bom Dia AMESC de quarta publicado logo depois da Alpha fixada: noticias/bom-dia-amesc-2026-12-30.html — tempo Defesa Civil SC nº 364/2026 das 5h conferido na fonte primária (vento norte rajadas 50–70 km/h, máxima perto de 38°C no Litoral Sul, temporais isolados a partir da tarde, frente fria à noite; quinta 31 chuva/temporais cessando até metade da noite, máximas até 30°C), balneabilidade IMA relatório nº 5 (Gaivota 6 de 7 próprios, Ponto 02 Rua Espírito Santo impróprio), agenda de hoje (Sombrio 73 anos; Garota Verão + Plano B na Gaivota sem cravar horário; CDL Araranguá sorteio 16h live), manchetes da noite (Sombrio PM arma/furto, desfecho 31 anos Gaivota/Arroio) e horóscopo Madame Astra. Capa premium de programa com data 30/12/2026 grande e horário real 06:00, cards premium separados, áudio sino 3s + narração 1.15x (113,5s, mean -22,0/max -2,5 dB), Fontes TEMPO2026-42 e BALNEABILIDADE2026-01 só no bloco final.
- Item 1000 PUBLICADO: noticias/sombrio-pm-apreende-arma-calibre-22-sao-jose-envolvidos-delegacia.html — PM apreendeu arma calibre .22 em rondas na São José na noite de 29/12 e conduziu envolvidos à Delegacia (fonte primária PM Sombrio; sem número de envolvidos divulgado, presunção de inocência). Capa foto-realista inédita conferida visualmente, legenda Imagem ilustrativa, áudio 38,9s, Fonte SOMBRIO2026-07.
- Item 1001 PUBLICADO: noticias/sombrio-pm-brigada-militar-recuperam-mercadorias-furtadas-quatro-suspeitos.html — ação integrada PM + Brigada Militar do RS recuperou mercadorias furtadas de comércio de Sombrio e conduziu quatro suspeitos na tarde de 29/12 (fonte primária PM Sombrio; comércio/valor não divulgados, presunção de inocência). Capa foto-realista inédita conferida, áudio 43,4s, Fonte SOMBRIO2026-08.
- Item 1007 PUBLICADO: noticias/morro-grande-colisao-carro-caminhao-sc-447-motorista-gravemente-ferido.html — colisão transversal Fiat Punto x caminhão no km 36,5 da SC-447, acesso ao Morro Chato, 29/12 ~16h30, chuva/pista molhada, motorista levado pelo SAER ao Hospital São José em Criciúma, bafômetro do caminhoneiro negativo (dados PMRv via Revista Única; idade omitida pela divergência 81 x 82 entre fontes). Capa foto-realista inédita conferida, áudio 50,6s, Fonte MORRO2026-01.
- Item 1004 ATUALIZADO na MESMA URL noticias/sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo.html: bloco datado 30/12 hr06:00 com a previsão nº 364/2026 (perto de 38°C hoje nomeado como atualização dos ~39°C anteriores; temporais à tarde, frente fria à noite e na quinta cessando até metade da noite), áudio novo -v10 só do fato novo (65,0s, voz Clima), Fonte TEMPO2026-42 somada. Números 252/288 do INMET não publicados sem confirmação no aviso oficial.
- Item 1002 ATUALIZADO na MESMA URL noticias/balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro.html: desfecho da festa na Terceira Avenida, bolo de 31 metros do SCFV (quase três dias, distribuído ao público), Kekinha desceu do trio, público mesmo com chuva, áudio novo -v8 (43,4s), Fonte GAIVOTA2026-14 somada.
- Item 1005 ATUALIZADO na MESMA URL noticias/balneabilidade-ima-relatorio-4-gaivota-6-de-7-pontos-proprios-22-dezembro.html: relatório nº 5 do IMA (29/12, coletas 28/12) — Gaivota 6 de 7 próprios, Ponto 02 Rua Espírito Santo impróprio; Araranguá Morro dos Conventos impróprio; Arroio Pontos 01/05 impróprios; Passo de Torres praia própria; recomendação 24–48h após chuva. Áudio novo -v2 (50,3s), Fonte BALNEABILIDADE2026-01 somada.
- Item 1006 ATUALIZADO na MESMA URL noticias/santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro.html: prestação de contas de 2026 na tarde de 29/12, números atribuídos ao prefeito em entrevista ao 2linhas.com (mais de R$ 40 milhões em 2026, R$ 130 milhões desde 2021, R$ 10 milhões em obras a partir de 05/01/2027), áudio novo -v2 (40,7s), Fonte SANTAROSA2026-03 somada. Item 1003 (Arroio 31 anos) já atualizado às 00:08 de hoje na mesma URL — não duplicado.
- Horóscopo renovado para hoje 30/12/2026 e amanhã 31/12/2026 em texto/card, Madame Astra, SEM áudios (decisão do Maikon de 28/12), pela rotina paralela das 06h — não regerado nesta edição.
- Pipeline: noticias.json 642 com Alpha fixada em 1º e Bom Dia logo depois, feed.xml regenerado (50 matérias), sitemaps atualizados, listas municipais/rodapé pelo finalizador oficial (derivados: index.html, cidades/gaivota, cidades/sombrio, cidades/morro-grande, sitemap-news), home-audio atualizado, travas de player antigo e código cru zeradas nas 8 páginas, player compacto via meta portal:audio exatamente 1 em cada uma. Validações saída zero antes do push: editorial_municipal PASS (642 registros), portal_identity --check PASS (1.941 páginas), verify_portal PASS, auditoria-portal (últimas 20: Sombrio+Gaivota 45%, Criciúma 0%, demais 55%). Sem mudança de layout/identidade/feed homologado, nada na Telemensagem Alpha, sem Reel nesta rotina, conta única @portallivresom (menor só emergência), sem gastos. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml",
 "index.html","cidades/gaivota.html","cidades/sombrio.html","cidades/morro-grande.html",
 "edicao-0600-20261230.py",
 "images/bom-dia-amesc-2026-12-30.webp","images/bom-dia-amesc-2026-12-30-og.jpg",
 "images/sombrio-pm-arma-calibre-22-sao-jose-20261230-limpo.webp",
 "images/sombrio-pm-arma-calibre-22-sao-jose-20261230-limpo-og-limpo.jpg",
 "images/sombrio-pm-mercadorias-furtadas-recuperadas-20261230-limpo.webp",
 "images/sombrio-pm-mercadorias-furtadas-recuperadas-20261230-limpo-og-limpo.jpg",
 "images/morro-grande-colisao-sc-447-20261230-limpo.webp",
 "images/morro-grande-colisao-sc-447-20261230-limpo-og-limpo.jpg"]:
    files[f]=(BASE/f).read_bytes()
for s in NOVOS+ALT:
    files[f"noticias/{s}.html"]=(BASE/f"noticias/{s}.html").read_bytes()
for a in ["bom-dia-amesc-2026-12-30.mp3",
"sombrio-pm-apreende-arma-calibre-22-sao-jose-envolvidos-delegacia.mp3",
"sombrio-pm-brigada-militar-recuperam-mercadorias-furtadas-quatro-suspeitos.mp3",
"morro-grande-colisao-carro-caminhao-sc-447-motorista-gravemente-ferido.mp3",
"sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo-v10.mp3",
"balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro-v8.mp3",
"balneabilidade-ima-relatorio-4-gaivota-6-de-7-pontos-proprios-22-dezembro-v2.mp3",
"santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro-v2.mp3"]:
    files[f"audios/{a}"]=(BASE/f"audios/{a}").read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-edicao-0600-20261230.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}"); tree_sha=ci["tree"]["sha"]
tree=[]
for path,data in files.items():
    st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert st in (200,201),(path,st)
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree}); assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"Edicao 06h 30/12/2026: Bom Dia AMESC, Sombrio PM arma/furto, Morro Grande SC-447 e atualizacoes tempo/Gaivota/balneabilidade/Santa Rosa (itens 1000-1007 do coletor)","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st; print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd); print("main atualizada",upd["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
