#!/usr/bin/env python3
"""Edição 17h 31/12/2026 — executa o coletor 16:21, sem revarrer.
1069 CDL Sombrio ganhadores: publicar (fonte primária @cdlsombrio conferida,
5 ganhadores, sem post novo depois das 16h14). 1072 Garota Verão: atualizar
mesma URL com a palavra da vencedora (Popularidade já estava na matéria das
09h37; fato novo é o pronunciamento dela e o depoimento da 2ª princesa).
1070 ACIBG/Celesc, 1071 incêndio Arroio, 1073/1074 Torres: apurar, sem fonte
primária nesta hora. Sem urgência AMESC."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista,cor="#046a38"):
    return CSS.replace("#046a38",cor)+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout, "voz divergente no retorno do TTS"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
def fonte(curta,titulo,url,slug):
    r=subprocess.run(["python3","tools/fonte_curta.py","registrar",curta,titulo,url,slug],
                     cwd=BASE,capture_output=True,text=True)
    print("fonte",curta,r.stdout.strip(),r.stderr.strip());assert r.returncode==0
def dur(mp3):
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],
                       capture_output=True,text=True)
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],
                       capture_output=True,text=True).stderr
    print(mp3.name,[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()),3)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados)==664,len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)
slug="sombrio-cdl-caminhao-de-premios-ganhadores-tv-60-polegadas-ar-condicionado"
assert slug not in {d["slug"] for d in dados}

orig=Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-c3294279-4c01-44dc-9026-326226eca9dd.webp"
im=Image.open(orig).convert("RGB").resize((1200,675))
capa=slug+"-20261231.webp"; og=slug+"-20261231-og.jpg"
im.save(BASE/"images"/capa,quality=42,method=6)
im.crop((0,22,1200,652)).save(BASE/"images"/og,quality=85)
print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)

corpo=[
 "A CDL de Sombrio divulgou nesta quinta-feira (31) os ganhadores da promoção Caminhão de Prêmios, a campanha de Natal do comércio local. Nos canais oficiais da entidade, cinco consumidores foram anunciados com os prêmios principais da promoção: televisão de 60 polegadas, ar-condicionado, patinete elétrico, panela elétrica de pressão e vale-compras de R$ 1.000,00.",
 "Rosimere de Lima levou a TV de 60 polegadas. Cristiane Machado ganhou o ar-condicionado de 12.000 BTUs. Rosane Cardoso ficou com o patinete elétrico. Edna Borges ganhou a panela elétrica de pressão. E Ingrid Antonio foi contemplada com o vale-compras de R$ 1.000,00 para gastar no comércio de Sombrio.",
 "O sorteio da campanha foi realizado na tarde de terça-feira (29), às 16h, na Rua Coberta, no Centro de Sombrio, com a presença do presidente da CDL, Marcos Cardoso, da vice-presidente Paloma Corvalan, de membros da diretoria, da prefeita Gislaine Cunha, de associados e de clientes, segundo a própria entidade. A CDL agradeceu aos patrocinadores Sicoob Credija, Cooperja e Sicredi, às empresas associadas e aos clientes que prestigiaram o comércio local durante a campanha.",
 "Serviço — onde: CDL de Sombrio. Quando: sorteio em 29/12/2026, às 16h, na Rua Coberta, com divulgação dos ganhadores nesta quinta-feira (31). Como o ganhador se informa sobre a retirada: a CDL não informou nos anúncios o prazo nem o local de entrega dos prêmios; o contato da entidade é o telefone (48) 3533-1000. O Portal LivreSom atualizará esta matéria se a CDL divulgar novos ganhadores ou as orientações de retirada.",
 "Por Maikon Cristian — Portal LivreSom, com informações da CDL de Sombrio. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"data":"2026-12-31","hora":"17:00","imagem":capa,"img_w":1200,"img_h":675,
 "imagem_tipo":"ilustrativa","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+2,
 "label":"Comércio · Sombrio · 31/12, 17:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug+".mp3",
 "titulo":"Sombrio: CDL divulga ganhadores do Caminhão de Prêmios; veja quem levou TV de 60 polegadas, ar-condicionado e vale-compras",
 "subtitulo":"Rosimere de Lima, Cristiane Machado, Rosane Cardoso, Edna Borges e Ingrid Antonio foram as contempladas anunciadas pela entidade nesta quinta-feira (31); sorteio foi na terça-feira (29), na Rua Coberta",
 "resumo":"A CDL de Sombrio divulgou nesta quinta-feira (31) cinco ganhadoras do Caminhão de Prêmios: TV de 60 polegadas para Rosimere de Lima, ar-condicionado para Cristiane Machado, patinete elétrico para Rosane Cardoso, panela elétrica para Edna Borges e vale-compras de R$ 1.000,00 para Ingrid Antonio",
 "cidade":"Sombrio","cidade_key":"sombrio","cidades_keys":[],"categoria":"Comércio","categoria_key":"comercio",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Mesa de entrega de prêmios de promoção de Natal com TV grande na caixa, ar-condicionado, patinete elétrico, panela elétrica de pressão e envelope de vale-compras com laços vermelhos, em rua comercial com luzes de Natal, em imagem ilustrativa",
 "fonte_nome":"CDL de Sombrio, 31/12/2026",
 "fontes":[{"titulo":"CDL de Sombrio — ganhadoras do Caminhão de Prêmios divulgadas em 31/12/2026","slug_curto":"CDLSOMBRIO2026-01"},
  {"titulo":"CDL de Sombrio — sorteio do Caminhão de Prêmios na Rua Coberta, 29/12/2026","slug_curto":"CDLSOMBRIO2026-02"}],
 "corpo":corpo}
audio(art["audio"],
 "Sombrio. A CDL divulgou nesta quinta-feira, trinta e um de dezembro, as ganhadoras do Caminhão de Prêmios, a campanha de Natal do comércio local. "
 "Rosimere de Lima levou a televisão de sessenta polegadas. Cristiane Machado ganhou o ar-condicionado de doze mil BTUs. Rosane Cardoso ficou com o patinete elétrico. "
 "Edna Borges ganhou a panela elétrica de pressão. E Ingrid Antonio foi contemplada com o vale-compras de mil reais. "
 "O sorteio foi na tarde de terça-feira, dia vinte e nove, na Rua Coberta, no Centro de Sombrio. "
 "A CDL não informou nos anúncios o prazo nem o local de entrega dos prêmios. O contato da entidade é o telefone quarenta e oito, três cinco três três, um zero zero zero. "
 "Por Máikon Cristian, Portal LivreSom, com informações da CDL de Sombrio. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
bloco=cards("🎁 Ganhadoras do Caminhão de Prêmios da CDL de Sombrio",[
 ("📺 Rosimere de Lima",["TV de 60 polegadas"]),
 ("❄️ Cristiane Machado",["Ar-condicionado de 12.000 BTUs"]),
 ("🛴 Rosane Cardoso",["Patinete elétrico"]),
 ("🍲 Edna Borges",["Panela elétrica de pressão"]),
 ("🛍️ Ingrid Antonio",["Vale-compras de R$ 1.000,00"]),
 ("☎️ CDL de Sombrio",["(48) 3533-1000","Retirada: prazo e local a confirmar"])],cor="#b91c1c")
dados.insert(1,art)
pagina=gp.render_artigo(art,dados)
ancora="<p>"+art["corpo"][0][:40];assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz Pimentel"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
fonte("CDLSOMBRIO2026-01","CDL de Sombrio — ganhadoras do Caminhão de Prêmios divulgadas em 31/12/2026",
 "https://www.instagram.com/p/Dhn8-_4SwuY/",slug)
fonte("CDLSOMBRIO2026-02","CDL de Sombrio — sorteio do Caminhão de Prêmios na Rua Coberta, 29/12/2026",
 "https://www.instagram.com/reel/DhmErhTg5IM/",slug)

# --- 1072: atualização mesma URL Garota Verão (edição no HTML existente) ---
gslug="balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv"
g=[d for d in dados if d["slug"]==gslug][0]
upd=("Atualização — 31/12/2026 hr17:00: Estefany da Silva Cozza Idalencio, de Passo de Torres, "
 "vencedora do Garota Verão 93 FM 2026, se pronunciou nesta quinta-feira (31) sobre os dois títulos "
 "conquistados na noite de quarta-feira (30) na Beira-Mar de Balneário Gaivota: o primeiro lugar, "
 "pela avaliação dos jurados, e o título de Popularidade, pelo voto do público. Natural de Passo de "
 "Torres, ela agradeceu o carinho recebido durante o concurso. Na mesma tarde, a Gaiva TV divulgou "
 "depoimento de Maria Vitória da Rosa Melo, segunda princesa e moradora de Balneário Gaivota, sobre "
 "o que significa representar a cidade no concurso.")
assert not any("hr17:00" in p for p in g["corpo"])
g["corpo"].insert(0,upd)
g["label"]="Verão · Balneário Gaivota · 22/12, 18:00 · atualizado às 17:00 de 31/12"
g["ordem"]=ordem_max+1
g["audio"]=gslug+"-v6.mp3"
g["fonte_nome"]="Rádio 93 FM, Gaiva TV e Estefany da Silva Cozza Idalencio"
for f in ({"titulo":"Estefany da Silva Cozza Idalencio — pronunciamento sobre os títulos de Garota Verão e Popularidade, 31/12/2026","slug_curto":"GAROTAVERAO2026-03"},
          {"titulo":"Gaiva TV — Maria Vitória, segunda princesa do Garota Verão 93 FM, 31/12/2026","slug_curto":"GAROTAVERAO2026-04"}):
    if f["slug_curto"] not in {x["slug_curto"] for x in g["fontes"]}: g["fontes"].append(f)
audio(g["audio"],
 "Atualização do Garota Verão noventa e três FM, em Balneário Gaivota. "
 "Estefany da Silva Cozza Idalencio, de Passo de Torres, vencedora do concurso, se pronunciou nesta quinta-feira, trinta e um de dezembro, sobre os dois títulos conquistados na noite de quarta-feira: o primeiro lugar, pela avaliação dos jurados, e o título de Popularidade, pelo voto do público. "
 "Na mesma tarde, a Gaiva TV divulgou depoimento de Maria Vitória da Rosa Melo, segunda princesa e moradora de Balneário Gaivota, sobre o que significa representar a cidade. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
gp_path=BASE/"noticias"/f"{gslug}.html"
h=gp_path.read_text(encoding="utf-8")
assert "hr17:00" not in h
h=h.replace("<p>Atualização — 31/12/2026 hr09:37:",f"<p>{H.escape(upd)}</p><p>Atualização — 31/12/2026 hr09:37:",1)
h=h.replace("atualizado às 09:37 de 31/12","atualizado às 17:00 de 31/12")
h=h.replace("2026-12-31T09:37:00-03:00","2026-12-31T17:00:00-03:00")
h=h.replace(f"/audios/{gslug}-v5.mp3",f"/audios/{gslug}-v6.mp3")
for cod,tit in (("GAROTAVERAO2026-03","Estefany da Silva Cozza Idalencio — pronunciamento sobre os títulos de Garota Verão e Popularidade, 31/12/2026"),
                ("GAROTAVERAO2026-04","Gaiva TV — Maria Vitória, segunda princesa do Garota Verão 93 FM, 31/12/2026")):
    li=(f'<li><span class="pl-fonte-titulo">{tit}</span><br>'
        f'<a href="https://fonte.livresom.com/{cod}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{cod}</a></li>')
    assert cod not in h
    h=h.replace("</ul></section>",li+"</ul></section>",1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz Pimentel"):
    assert marca not in h,marca
assert h.count('name="portal:audio"')==1
gp_path.write_text(h,encoding="utf-8")
print("pagina atualizada",gslug,len(h))
fonte("GAROTAVERAO2026-03","Estefany da Silva Cozza Idalencio — pronunciamento sobre os títulos de Garota Verão e Popularidade, 31/12/2026",
 "https://www.instagram.com/p/Dhn9OvZmEcz/",gslug)
fonte("GAROTAVERAO2026-04","Gaiva TV — Maria Vitória, segunda princesa do Garota Verão 93 FM, 31/12/2026",
 "https://www.instagram.com/reel/DhnxG-qHN5z/",gslug)

# ordem no catálogo: Alpha, CDL (Sombrio), Garota (Gaivota), resto
dados.remove(g); dados.insert(2,g)
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),[d["slug"] for d in dados[:4]])
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
ha[slug]={"seconds":dur(BASE/"audios"/art["audio"]),"src":f"/audios/{art['audio']}"}
ha[gslug]={"seconds":dur(BASE/"audios"/g["audio"]),"src":f"/audios/{g['audio']}"}
print("home-audio",slug,ha[slug],gslug,ha[gslug])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-31</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-31T17:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
agora=datetime(2026,12,31,17,0,tzinfo=timezone(timedelta(hours=-3)))
limite=agora-timedelta(hours=48)
blocos=re.findall(r"  <url>.*?</url>\n",sn,re.S)
vistos=set();manter=[];removidas=0
for b in blocos:
    loc=re.search(r"<loc>(.*?)</loc>",b).group(1)
    dtm=re.search(r"<news:publication_date>(.*?)</news:publication_date>",b)
    dt=datetime.fromisoformat(dtm.group(1)) if dtm else None
    if loc in vistos or (dt and (dt<=limite or dt>agora+timedelta(minutes=10))):
        removidas+=1;continue
    vistos.add(loc);manter.append(b)
cab=sn[:sn.find("  <url>")]
sn=cab+"".join(manter)+"</urlset>\n"
print("sitemap-news mantidas",len(manter),"removidas",removidas)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
