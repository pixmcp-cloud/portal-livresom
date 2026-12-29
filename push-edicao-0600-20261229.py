import base64, json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path.home() / "workspace/portal-livresom"
API = "https://api.github.com/repos/pixmcp-cloud/portal-livresom"
B="bom-dia-amesc-2026-12-29"; T="torres-brigada-militar-apreende-29-milhoes-tirzepatida-posto-fiscal"
C="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
F="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"
V="ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil"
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
assert len(remote)==610 and len(local)==612 and novos==[B,T] and set(alterados)=={C,F,V},(novos,alterados)
assert local[0]==remote[0]
remote_log=fetch("LOG-MESTRE-PORTAL.md",head).decode("utf-8")
marker="## 2026-12-29 06:00 (Brasília) — Edição das 06h: Bom Dia AMESC, Torres apreensão de tirzepatida e atualizações de tempo, festa da Gaivota e vendaval de Araranguá (Muse)"
assert marker not in remote_log
entry=f"""{marker}
- Edição executa o coletor, sem revarrer (decisão do Maikon de 28/12): coleta das 05:21 de 29/12, itens 949–956. Base sincronizada com a main oficial antes de editar (3040065f5b8e; durante a edição a main avançou para ea48f5dc com o horóscopo das 06h sem áudios, reconciliado sem sobrescrever, sem restaurar local velho, sem force push; Log Mestre mesclado do remoto).
- Bom Dia AMESC de terça publicado logo depois da Alpha fixada: noticias/{B}.html — tempo Defesa Civil SC nº 363/2026 das 5h (instável, temporais de manhã e à tarde/noite, risco moderado a pontualmente alto, máxima ~30°C; quarta rajadas 50–70 km/h e máxima perto de 38°C no Litoral Sul; quinta frente fria cessando até metade da noite), agenda de hoje (Gaivota 31 anos 19h30 Terceira Avenida bolo 31m GDO & DJ Cardoso + feriado/SHE 8h–17h; Arroio do Silva 31 anos/Ira! e Santa Rosa prestação de contas 16h citados), manchetes da madrugada (Torres e Araranguá) e horóscopo Madame Astra. Capa premium de programa inédita com data 29/12/2026 grande e horário real 06:00 (WebP 119.932 bytes + OG 1200x630, conferida visualmente; primeira versão foi pulada pela trava de capa repetida do Instagram e refeita), cards premium separados, áudio sino 3s + narração 1.15x voz avocado_v2:vdc_5723_pt_br_2324b424 conferida no retorno do TTS (118,0s), Fontes TEMPO2026-38 e GAIVOTA2026-10 só no bloco final, sem link de saída no corpo.
- Item 952 PUBLICADO: matéria NOVA noticias/{T}.html — Brigada Militar apreendeu na manhã de domingo (27), no Posto Fiscal de Torres, cerca de 66 mil ampolas de tirzepatida e 550 canetas injetáveis de origem paraguaia sem autorização no Brasil, avaliadas em cerca de R$ 29 milhões, maior apreensão de tirzepatida do RS segundo a corporação; GAFF abordou caminhão, condutor de 43 anos preso, mais 20 scooters elétricas, móveis, celular e notebook, material à Polícia Federal, presunção de inocência. Fonte primária Brigada Militar conferida; sem foto oficial na página, capa foto-realista inédita conferida visualmente com legenda Imagem ilustrativa (WebP 111.138 bytes + OG), áudio sino + 1.15x (65,7s), Fonte TORRES2026-10 no bloco final.
- Item 949 ATUALIZADO na MESMA URL noticias/{C}.html: bloco datado 29/12 hr06:00 com a previsão nº 363/2026 (terça instável, temporais manhã e tarde/noite, risco moderado a pontualmente alto, máxima ~30°C; quarta ~38°C nomeado como atualização dos ~39°C anteriores; quinta frente fria), sem afirmar Sombrio/Gaivota nominalmente no laranja do INMET, áudio novo -v6 só do fato novo (66,8s, voz Clima), Fonte TEMPO2026-38 somada.
- Item 951 ATUALIZADO na MESMA URL noticias/{F}.html: é hoje, 19h30 na Terceira Avenida (divulgações anteriores diziam Beira-Mar e só GDO), bolo de 31 metros, GDO & DJ Cardoso, gratuito, risco de temporal à tarde/noite e retorno por volta das 18h, feriado/SHE 8h–17h, áudio novo -v3 (47,7s), Fonte GAIVOTA2026-10 somada.
- Item 953 ATUALIZADO na MESMA URL noticias/{V}.html: oito casas destelhadas (balanço inicial era seis), três árvores caídas, moradores até 40 horas sem luz, balanço estadual de 14 municípios, 6.096 habitações afetadas e 44 desalojados, áudio novo -v5 (56,8s), Fonte VENTO2026-22 somada.
- Horóscopo renovado para hoje 29/12/2026 e amanhã 30/12/2026 em texto/card, Madame Astra, SEM áudios/MP3/botão Ouvir novo (decisão do Maikon de 28/12), pela rotina paralela das 06h já publicada na main ea48f5dc — não regerado nesta edição.
- Segurados com retorno registrado no coletor: 950 Palio furtado na Januária (sem confirmação oficial e sem foto real inédita adequada, retorno 09h), 954 Gui Lobo/Ronald (sem anúncio oficial), 955 ônibus BR-101 (sem confirmação oficial de Bombeiros/PRF) e 956 Réveillon de Torres (horários a confirmar na Prefeitura).
- Pipeline: noticias.json 612 com Alpha fixada em 1º e Bom Dia logo depois, feed.xml regenerado (50, 1ª entrada = Bom Dia), sitemaps atualizados com prune de 48h (0 removidas), listas municipais e rodapé pelo finalizador oficial, home-audio atualizado, travas de player antigo e código cru zeradas nas cinco páginas, player compacto via meta portal:audio exatamente 1 em cada uma. Validações saída zero antes do push: portal_identity --check PASS (1.898 páginas), editorial_municipal PASS (612 registros, 0 regressões), verify_portal PASS, fonte_curta validar (506 links, 0 erros), auditoria-portal saída zero (capas repetidas 0; últimas 20: Sombrio+Gaivota 45%, Criciúma 5%, demais 50%). Sem mudança de layout/identidade/feed homologado, nada na Telemensagem Alpha, sem Reel nesta rotina, conta única @portallivresom (menor só emergência), sem gastos. Conferência ao vivo, IndexNow e Instagram registrados a seguir.
"""
merged_log=(remote_log.rstrip("\n")+"\n\n"+entry).encode("utf-8")
files={}
for f in ["noticias.json","feed.xml","home-audio.json","fontes-links.json","sitemap.xml","sitemap-news.xml",
 "index.html","cidades/gaivota.html","cidades/sombrio.html","cidades/torres.html","cidades/ararangua.html",
 "edicao-0600-20261229.py",
 f"noticias/{B}.html",f"noticias/{T}.html",f"noticias/{C}.html",f"noticias/{F}.html",f"noticias/{V}.html",
 "images/bom-dia-amesc-2026-12-29.webp","images/bom-dia-amesc-2026-12-29-og.jpg",
 "images/torres-apreensao-tirzepatida-posto-fiscal-20261229-limpo.webp",
 "images/torres-apreensao-tirzepatida-posto-fiscal-20261229-limpo-og-limpo.jpg",
 f"audios/{B}.mp3",f"audios/{T}.mp3",f"audios/{C}-v6.mp3",f"audios/{F}-v3.mp3",f"audios/{V}-v5.mp3",
 "instagram/log.json","instagram/fotos-usadas.json",
 "instagram/rodada-20261229-06h/legenda.txt",
 "instagram/rodada-20261229-06h/carrossel-20261229-0908-1-limpo.jpg",
 "instagram/rodada-20261229-06h/carrossel-20261229-0908-2-limpo.jpg",
 "instagram/rodada-20261229-06h/story-20261229-0908-limpo.jpg"]:
    files[f]=(BASE/f).read_bytes()
files["LOG-MESTRE-PORTAL.md"]=merged_log
files["push-edicao-0600-20261229.py"]=Path(__file__).read_bytes()
st,ci=req("GET",f"{API}/git/commits/{head}"); tree_sha=ci["tree"]["sha"]
tree=[]
for path,data in files.items():
    st,blob=req("POST",API+"/git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
    assert st in (200,201),(path,st)
    tree.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]}); print("blob",path,len(data))
st,nt=req("POST",API+"/git/trees",{"base_tree":tree_sha,"tree":tree}); assert st in (200,201),st
st,commit=req("POST",API+"/git/commits",{"message":"Edicao 06h 29/12/2026: Bom Dia AMESC, Torres tirzepatida e atualizacoes tempo/Gaivota/Ararangua (itens 949-953 do coletor)","tree":nt["sha"],"parents":[head]})
assert st in (200,201),st; print("commit",commit["sha"])
st,upd=req("PATCH",API+"/git/refs/heads/main",{"sha":commit["sha"],"force":False})
assert st==200,(st,upd); print("main atualizada",upd["object"]["sha"])
(BASE/"LOG-MESTRE-PORTAL.md").write_bytes(merged_log)
