#!/usr/bin/env python3
"""Edicao 13h 02/01/2027: publica a edicao das 11h bloqueada (itens 1138-1141)
reconciliada sobre a main 03baaddb7c27. Paginas/audios/capas ja montados as 11h;
aqui so catalogo + derivados, a partir das copias remotas em /tmp/remote1300
(fontes/sitemap sem os itens de Brasil e Mundo ainda nao publicados)."""
import html as H, json, re
from datetime import datetime, timedelta, timezone
from pathlib import Path
BASE=Path(__file__).resolve().parent
REM=Path("/tmp/remote1300"); STAGE=Path("/tmp/stage1300"); STAGE.mkdir(exist_ok=True)

dados=json.loads((REM/"noticias.json").read_text(encoding="utf-8"))
assert len(dados)==674 and dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
slug_t="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
slug_p="passo-torres-reveillon-industria-nacional"
titulo_fonte_t="INMET — aviso amarelo de tempestade (perigo potencial) para domingo, 03/01/2027, até as 23h59, incluindo Sombrio e Balneário Gaivota"
titulo_fonte_p="Prefeitura de Passo de Torres — Réveillon 2027 reúne cerca de 2.500 pessoas em Bellatorres, 02/01/2027"
for x in dados:
    if x["slug"]==slug_t:
        x["label"]="Clima · Sombrio · 28/12, 12:00 · atualizado às 11:00 de 02/01"
        x["resumo"]="Tempo em Sombrio e Balneário Gaivota: aviso amarelo de tempestade do INMET vale neste sábado (2) e no domingo (3), até as 23h59, com chuva de até 50 mm no dia e ventos de 40 a 60 km/h — emergência: 199 e 193"
        x["audio"]=f"{slug_t}-v25.mp3"
        if "TEMPO2027-07" not in {f["slug_curto"] for f in x.get("fontes",[])}:
            x.setdefault("fontes",[]).append({"titulo":titulo_fonte_t,"slug_curto":"TEMPO2027-07"})
    if x["slug"]==slug_p:
        x["label"]="Cidades · Passo de Torres · 23/12 · atualizado às 11:00 de 02/01"
        x["resumo"]="Réveillon 2027 de Passo de Torres reuniu cerca de 2.500 pessoas em Bellatorres, informou a Prefeitura: show da Banda Indústria Nacional, vídeo institucional do Turismo e atrações gratuitas na virada."
        x["audio"]=f"{slug_p}-v2.mp3"
        if "PASSO2027-01" not in {f["slug_curto"] for f in x.get("fontes",[])}:
            x.setdefault("fontes",[]).append({"titulo":titulo_fonte_p,"slug_curto":"PASSO2027-01"})

ordem_max=max(d.get("ordem",0) for d in dados)
slug_m="meleiro-coleta-lixo-janeiro-comeca-4h-manha"
titulo_fonte_m="Prefeitura de Meleiro — coleta de lixo com início às 4h da manhã durante janeiro, 02/01/2027"
corpo_m=[
 "A coleta de lixo em Meleiro começa às 4h da manhã durante o mês de janeiro, avisou a Prefeitura neste sábado (2). A orientação aos moradores é colocar os resíduos com antecedência, na noite anterior, para não perder a passagem do caminhão.",
 "O aviso vale para o mês de janeiro. Quem costumava colocar o lixo pela manhã precisa se programar: com o início da coleta às 4h, o resíduo colocado depois desse horário pode ficar para a próxima passagem.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Meleiro."]
art_m={"slug":slug_m,"data":"2027-01-02","hora":"11:00",
 "imagem":"meleiro-coleta-lixo-janeiro-4h-20270102-limpo.webp","img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Serviço · Meleiro · 02/01, 11:00","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug_m+".mp3",
 "titulo":"Meleiro: coleta de lixo começa às 4h da manhã em janeiro; veja como se programar",
 "subtitulo":"Prefeitura orienta colocar os resíduos com antecedência, na noite anterior, durante todo o mês",
 "resumo":"Coleta de lixo em Meleiro começa às 4h da manhã durante janeiro, avisou a Prefeitura neste sábado (2). Moradores devem colocar os resíduos com antecedência, na noite anterior.",
 "cidade":"Meleiro","cidade_key":"meleiro","cidades_keys":["meleiro"],
 "categoria":"Serviço","categoria_key":"servico","imagem_credito":"Imagem ilustrativa",
 "img_alt":"Caminhão de coleta de lixo trabalhando de madrugada em rua residencial, com coletor colocando sacos na caçamba",
 "fonte_nome":"Prefeitura de Meleiro, 02/01/2027",
 "fontes":[{"titulo":titulo_fonte_m,"slug_curto":"MELEIRO2027-01"}],"corpo":corpo_m}
slug_a="balneario-arroio-silva-futebol-areia-taca-unesc-jogos-hoje-2-janeiro-15h-16h"
titulo_fonte_a="Rádio Verdes Mares — Campeonato de Futebol de Areia Taça UNESC, jogos de sábado, 02/01/2027, na Arena Sobre as Ondas"
corpo_a=[
 "O Campeonato de Futebol de Areia – Taça UNESC, categoria livre, tem dois jogos neste sábado (2) na Arena Sobre as Ondas, em Balneário Arroio do Silva. Às 15h, Braslowa enfrenta Marcelo Soluções/VM/UC; às 16h, Ermo encara Amigos do Bereta.",
 "Os confrontos abrem a programação esportiva do primeiro sábado de 2027 na arena da orla. Para quem não puder ir, a divulgação da rodada anuncia transmissão da AVM Live pelo YouTube e pelo Instagram.",
 "Redação do Portal LivreSom, com informações da divulgação da rodada."]
art_a={"slug":slug_a,"data":"2027-01-02","hora":"11:00",
 "imagem":"balneario-arroio-silva-futebol-areia-taca-unesc-20270102-limpo.webp","img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+2,
 "label":"Esporte · Balneário Arroio do Silva · 02/01, 11:00","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug_a+".mp3",
 "titulo":"Balneário Arroio do Silva: futebol de areia Taça UNESC tem jogos hoje (2) às 15h e 16h na Arena Sobre as Ondas",
 "subtitulo":"Categoria livre: Braslowa x Marcelo Soluções/VM/UC às 15h e Ermo x Amigos do Bereta às 16h, com transmissão anunciada da AVM Live",
 "resumo":"Futebol de areia Taça UNESC hoje (2) na Arena Sobre as Ondas, em Balneário Arroio do Silva: Braslowa x Marcelo Soluções/VM/UC às 15h e Ermo x Amigos do Bereta às 16h, categoria livre.",
 "cidade":"Balneário Arroio do Silva","cidade_key":"arroio-do-silva","cidades_keys":["arroio-do-silva"],
 "categoria":"Esporte","categoria_key":"esporte","imagem_credito":"Imagem ilustrativa",
 "img_alt":"Jogadores disputando bola em partida de futebol de areia em arena de praia, com torcida e mar ao fundo",
 "fonte_nome":"Divulgação da rodada do Campeonato de Futebol de Areia – Taça UNESC, 02/01/2027",
 "fontes":[{"titulo":titulo_fonte_a,"slug_curto":"ARROIOVERAO2027-01"}],"corpo":corpo_a}
assert slug_m not in {d["slug"] for d in dados} and slug_a not in {d["slug"] for d in dados}
dados.insert(1,art_m); dados.insert(1,art_a)
assert dados[0].get("fixado") and len(dados)==676
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# fontes-links para push: remoto + 4 registros da edicao (local mantem tambem Brasil e Mundo)
fl=json.loads((REM/"fontes-links.json").read_text(encoding="utf-8"))
for curto,titulo,url,materia in [
 ("TEMPO2027-07",titulo_fonte_t,"https://radaralerta.com.br/clima/aviso-tempestade-perigo-potencial-ba-df-go-ma-03-01-2027-56962/",slug_t),
 ("PASSO2027-01",titulo_fonte_p,"https://www.instagram.com/p/DhsYFlhoAAg/",slug_p),
 ("MELEIRO2027-01",titulo_fonte_m,"https://www.instagram.com/p/Dhsa-06hgKF/",slug_m),
 ("ARROIOVERAO2027-01",titulo_fonte_a,"https://www.instagram.com/p/DhsdKiXPDKz/",slug_a)]:
    assert curto not in fl["links"],curto
    fl["links"][curto]={"criado":"2027-01-02","materia":materia,"titulo":titulo,"url":url}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# sitemap para push: remoto + 2 URLs novas
sm=(REM/"sitemap.xml").read_text(encoding="utf-8")
for art in (art_m,art_a):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    assert u not in sm
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-02</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
(STAGE/"sitemap.xml").write_text(sm,encoding="utf-8")

# sitemap-news: remoto + 2 entradas (11:00), poda 48h a partir das 13h
agora=datetime(2027,1,2,13,0,tzinfo=timezone(timedelta(hours=-3)))
sn=(REM/"sitemap-news.xml").read_text(encoding="utf-8")
for art in (art_a,art_m):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2027-01-02T11:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    assert u not in sn
    idx=sn.find("  <url>"); sn=sn[:idx]+entrada+sn[idx:]
limite=agora-timedelta(hours=48); blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S)
vistos,manter,removidos=set(),[],[]
for b in blocos:
    loc=re.search(r"<loc>([^<]+)</loc>",b).group(1)
    dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
    if loc in vistos or dt<limite or dt>agora+timedelta(minutes=10): removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab=sn[:sn.find("  <url>")]
(STAGE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
print("catalogo",len(dados),"sitemap-news manter",len(manter),"removidos",len(removidos))
print("ordem topo",[d["slug"] for d in dados[:4]])
