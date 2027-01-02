#!/usr/bin/env python3
"""Edicao 11h 02/01/2027: itens 1138-1141 do coletor (sem revarrer)."""
import html as H, importlib.util, json, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w,h=im.size;lw=int(w*0.26);lh=int(logo.height*lw/logo.width)
    lg=logo.resize((lw,lh));pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150))
    d=ImageDraw.Draw(pill);d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150))
    im.paste(pill,(16,16),pill);im.paste(lg,(30,26),lg);return im
def inteiro_blur(src,W,Hh):
    esc=max(W/src.width,Hh/src.height)
    bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
    bg=bg.crop(((bg.width-W)//2,(bg.height-Hh)//2,(bg.width-W)//2+W,(bg.height-Hh)//2+Hh))
    fg=src.resize((W,int(W*src.height/src.width))) if src.width/src.height>=W/Hh else src.resize((int(Hh*src.width/src.height),Hh))
    bg.paste(fg,((W-fg.width)//2,(Hh-fg.height)//2));return bg
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#0a4d8c);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:300]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout,"voz divergente "+x.stdout[:300]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
def travas(pagina):
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
fl=json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8"))
def reg_fonte(slug_curto,titulo,url,materia):
    assert slug_curto not in fl["links"],slug_curto
    fl["links"][slug_curto]={"criado":"2027-01-02","materia":materia,"titulo":titulo,"url":url}

# ---------- 1138 tempo domingo (atualizacao mesma URL) ----------
slug_t="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
fonte_t="TEMPO2027-07"; titulo_fonte_t="INMET — aviso amarelo de tempestade (perigo potencial) para domingo, 03/01/2027, até as 23h59, incluindo Sombrio e Balneário Gaivota"
reg_fonte(fonte_t,titulo_fonte_t,"https://radaralerta.com.br/clima/aviso-tempestade-perigo-potencial-ba-df-go-ma-03-01-2027-56962/",slug_t)
audio(f"{slug_t}-v25.mp3",
 "Tempo em Sombrio e Balneário Gaivota: aviso amarelo de tempestade do Instituto Nacional de Meteorologia, o INMET, vale neste domingo, dia três, até as onze e cinquenta e nove da noite. "
 "O aviso, de perigo potencial, inclui Sombrio, Balneário Gaivota e os demais municípios da região na lista de Santa Catarina. "
 "A previsão é de chuva entre vinte e trinta milímetros por hora, ou até cinquenta milímetros no dia, ventos de quarenta a sessenta quilômetros por hora e possibilidade de granizo, com baixo risco de alagamentos e queda de galhos. "
 "Não se abrigue debaixo de árvores durante rajadas de vento e evite aparelhos eletrônicos ligados à tomada. Em emergência, ligue para a Defesa Civil pelo um nove nove, ou para o Corpo de Bombeiros pelo um nove três. "
 "Neste sábado, dia dois, o aviso amarelo segue valendo até as onze e cinquenta e nove da noite. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723")
p=BASE/"noticias"/f"{slug_t}.html";h=p.read_text(encoding="utf-8")
assert "02/01/2027 hr11:00" not in h and "TEMPO2027-07" not in h
h=h.replace(f"/audios/{slug_t}-v24.mp3",f"/audios/{slug_t}-v25.mp3")
bloco=cards("⛈️ Aviso amarelo do INMET neste domingo (3) — até as 23h59",[
 ("🟡 Perigo potencial",["Aviso amarelo de tempestade do INMET","Sombrio e Balneário Gaivota na lista"]),
 ("🌧️ Chuva e vento",["20 a 30 mm/h ou até 50 mm no dia","Ventos de 40 a 60 km/h e possível granizo"]),
 ("⏳ Validade",["Domingo, 03/01/2027, até as 23h59","Sábado (2) também segue com aviso até 23h59"]),
 ("📞 Emergência",["Defesa Civil: 199","Corpo de Bombeiros: 193"])])
texto=('<p>Atualização — 02/01/2027 hr11:00: o Instituto Nacional de Meteorologia (INMET) emitiu aviso amarelo de tempestade, de perigo potencial, válido para domingo (3) até as 23h59, incluindo Sombrio e Balneário Gaivota na lista de municípios de Santa Catarina. A previsão do aviso é de chuva entre 20 e 30 milímetros por hora, ou até 50 milímetros no dia, ventos de 40 a 60 quilômetros por hora e possibilidade de granizo, com baixo risco de corte de energia, queda de galhos de árvores e alagamentos.</p>'
'<p>Para este sábado (2), segue valendo o aviso amarelo já publicado nesta matéria, também até as 23h59. Não se abrigue debaixo de árvores durante rajadas de vento, não atravesse ruas ou pontes alagadas e evite aparelhos eletrônicos ligados à tomada durante a tempestade. Para receber alertas da Defesa Civil por SMS, envie o CEP para 40199. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193. ⏳ Validade deste aviso: domingo, 03/01/2027, até as 23h59 (INMET). Depois disso, considere encerrado e confira a atualização mais recente. O histórico desta matéria, com as previsões anteriores, segue abaixo.</p>\n        ')
anchor='<div class="artigo-corpo">';i=h.index(anchor)+len(anchor)
h=h[:i]+"\n        "+bloco+texto+h[i:]
li=(f'<li><span class="pl-fonte-titulo">{titulo_fonte_t}</span><br>'
f'<a href="https://fonte.livresom.com/{fonte_t}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_t}</a></li>')
assert "</ul></section>" in h
h=h.replace("</ul></section>",li+"</ul></section>",1)
travas(h);p.write_text(h,encoding="utf-8")
for x in dados:
    if x["slug"]==slug_t:
        x["label"]="Clima · Sombrio · 28/12, 12:00 · atualizado às 11:00 de 02/01"
        x["resumo"]="Tempo em Sombrio e Balneário Gaivota: aviso amarelo de tempestade do INMET vale neste sábado (2) e no domingo (3), até as 23h59, com chuva de até 50 mm no dia e ventos de 40 a 60 km/h — emergência: 199 e 193"
        x["audio"]=f"{slug_t}-v25.mp3"
        x.setdefault("fontes",[]).append({"titulo":titulo_fonte_t,"slug_curto":fonte_t})
print("tempo ok")

# ---------- 1139 Passo de Torres desfecho (atualizacao mesma URL) ----------
slug_p="passo-torres-reveillon-industria-nacional"
fonte_p="PASSO2027-01"; titulo_fonte_p="Prefeitura de Passo de Torres — Réveillon 2027 reúne cerca de 2.500 pessoas em Bellatorres, 02/01/2027"
reg_fonte(fonte_p,titulo_fonte_p,"https://www.instagram.com/p/DhsYFlhoAAg/",slug_p)
audio(f"{slug_p}-v2.mp3",
 "Passo de Torres: Réveillon em Bellatorres reuniu cerca de duas mil e quinhentas pessoas, informou a Prefeitura neste sábado, dia dois de janeiro. "
 "A festa da virada, na noite de trinta e um de dezembro, no campo à beira-mar de Bellatorres, teve show da Banda Indústria Nacional e a apresentação do vídeo institucional do Turismo do município, com atrações gratuitas para moradores e visitantes. "
 "O prefeito Valmir Augusto Rodrigues destacou a participação do público na celebração da chegada do novo ano. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
p=BASE/"noticias"/f"{slug_p}.html";h=p.read_text(encoding="utf-8")
assert "02/01/2027 hr11:00" not in h
h=h.replace(f"/audios/{slug_p}.mp3",f"/audios/{slug_p}-v2.mp3")
bloco=cards("🎆 Réveillon 2027 em Bellatorres — o desfecho",[
 ("👥 Cerca de 2.500 pessoas",["Moradores e visitantes","Segundo a Prefeitura de Passo de Torres"]),
 ("📍 Local",["Campo à beira-mar de Bellatorres","Passo de Torres"]),
 ("🎤 Atrações",["Banda Indústria Nacional","Vídeo institucional do Turismo"]),
 ("🎟️ Entrada",["Atrações gratuitas"])])
texto=('<p>Atualização — 02/01/2027 hr11:00: cerca de 2.500 pessoas participaram do Réveillon 2027 de Passo de Torres, na noite de 31 de dezembro, no campo à beira-mar de Bellatorres, informou a Prefeitura neste sábado (2). A programação contou com show da Banda Indústria Nacional e a apresentação do vídeo institucional do Turismo do município, com atrações gratuitas para moradores e visitantes.</p>'
'<p>O prefeito Valmir Augusto Rodrigues destacou a participação do público e a importância de receber moradores e turistas para celebrar a chegada do novo ano. O histórico do anúncio da festa segue abaixo.</p>\n        ')
anchor='<div class="artigo-corpo">';i=h.index(anchor)+len(anchor)
h=h[:i]+"\n        "+bloco+texto+h[i:]
fontes=(f'<section class="pl-fontes"><h2>Fontes</h2><ul><li><span class="pl-fonte-titulo">{titulo_fonte_p}</span><br>'
f'<a href="https://fonte.livresom.com/{fonte_p}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_p}</a></li></ul></section>\n    ')
# insere antes do fechamento do corpo (primeiro </div> apos o bloco inserido seguido de <p class="source)
m=re.search(r'\n    </div>\n    <p class="sour',h)
assert m
h=h[:m.start()]+"\n        "+fontes+h[m.start():]
travas(h);p.write_text(h,encoding="utf-8")
for x in dados:
    if x["slug"]==slug_p:
        x["label"]="Cidades · Passo de Torres · 10/12 · atualizado às 11:00 de 02/01"
        x["resumo"]="Réveillon 2027 de Passo de Torres reuniu cerca de 2.500 pessoas em Bellatorres, informou a Prefeitura: show da Banda Indústria Nacional, vídeo institucional do Turismo e atrações gratuitas na virada."
        x["audio"]=f"{slug_p}-v2.mp3"
        x.setdefault("fontes",[]).append({"titulo":titulo_fonte_p,"slug_curto":fonte_p})
print("passo ok")

# ---------- novas ----------
IG=BASE/"instagram/edicao-1100-20270102"
novas=[]
def nova(slug,src_img,capa,og,art,corpo,bloco_html,audio_texto,voz):
    assert slug not in {d["slug"] for d in dados}
    im=Image.open(src_img).convert("RGB");print(slug,"foto",im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=82)
    timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=86)
    print("capa bytes",(BASE/"images"/capa).stat().st_size)
    audio(art["audio"],audio_texto,voz)
    dados.insert(1,art)
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+corpo[0][:40]
    assert ancora in pagina,ancora
    pagina=pagina.replace(ancora,bloco_html+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
    pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
    travas(pagina)
    (BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
    novas.append(slug);print("pagina",slug,len(pagina))

ordem_max=max(d.get("ordem",0) for d in dados)
# 1140 Meleiro
slug_m="meleiro-coleta-lixo-janeiro-comeca-4h-manha"
fonte_m="MELEIRO2027-01"; titulo_fonte_m="Prefeitura de Meleiro — coleta de lixo com início às 4h da manhã durante janeiro, 02/01/2027"
reg_fonte(fonte_m,titulo_fonte_m,"https://www.instagram.com/p/Dhsa-06hgKF/",slug_m)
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
 "fontes":[{"titulo":titulo_fonte_m,"slug_curto":fonte_m}],"corpo":corpo_m}
nova(slug_m,IG/"media-generation-foto-jornal-stica-realista-hor-0-44c37af2-c93a-4796-b515-412785c475ca.webp",
 art_m["imagem"],"meleiro-coleta-lixo-janeiro-4h-20270102-og-limpo.jpg",art_m,corpo_m,
 cards("🚛 Coleta de lixo em Meleiro — serviço",[
  ("🕓 Início às 4h da manhã",["Durante o mês de janeiro","Horário alterado"]),
  ("📍 Onde",["Meleiro"]),
  ("♻️ Como se programar",["Coloque os resíduos com antecedência","Na noite anterior"])]),
 "Meleiro: coleta de lixo começa às quatro horas da manhã em janeiro. "
 "A Prefeitura avisou neste sábado, dia dois de janeiro, que durante o mês de janeiro a coleta terá horário alterado, com início às quatro da manhã. "
 "A orientação aos moradores é colocar os resíduos com antecedência, na noite anterior, para não perder a passagem do caminhão. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Meleiro. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")

# 1141 Arroio futebol de areia hoje
slug_a="balneario-arroio-silva-futebol-areia-taca-unesc-jogos-hoje-2-janeiro-15h-16h"
fonte_a="ARROIOVERAO2027-01"; titulo_fonte_a="Rádio Verdes Mares — Campeonato de Futebol de Areia Taça UNESC, jogos de sábado, 02/01/2027, na Arena Sobre as Ondas"
reg_fonte(fonte_a,titulo_fonte_a,"https://www.instagram.com/p/DhsdKiXPDKz/",slug_a)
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
 "fontes":[{"titulo":titulo_fonte_a,"slug_curto":fonte_a}],"corpo":corpo_a}
nova(slug_a,IG/"media-generation-foto-jornal-stica-realista-hor-0-9d2ddc1a-a38d-4b6e-a6a8-b799e1c8537d.webp",
 art_a["imagem"],"balneario-arroio-silva-futebol-areia-taca-unesc-20270102-og-limpo.jpg",art_a,corpo_a,
 cards("⚽ Futebol de areia hoje (2) — Arena Sobre as Ondas",[
  ("🕒 15h",["Braslowa x Marcelo Soluções/VM/UC","Categoria livre"]),
  ("🕓 16h",["Ermo x Amigos do Bereta","Categoria livre"]),
  ("📍 Local",["Arena Sobre as Ondas","Balneário Arroio do Silva"]),
  ("🎥 Transmissão",["AVM Live no YouTube e Instagram","Segundo a divulgação da rodada"])]),
 "Balneário Arroio do Silva: futebol de areia Taça UNESC tem jogos hoje, sábado, dia dois, na Arena Sobre as Ondas. "
 "Às três da tarde, Braslowa enfrenta Marcelo Soluções, V M, U C. Às quatro da tarde, Ermo encara Amigos do Bereta. Os dois confrontos são da categoria livre. "
 "Para quem não puder ir, a divulgação da rodada anuncia transmissão da A V M Live pelo YouTube e pelo Instagram. "
 "Redação do Portal LivreSom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_13210_pt_br")

assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and dados[0].get("fixado")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
(BASE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# home-audio
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for slug,nome in [(slug_t,f"{slug_t}-v25.mp3"),(slug_p,f"{slug_p}-v2.mp3"),(slug_m,slug_m+".mp3"),(slug_a,slug_a+".mp3")]:
    mp3=BASE/"audios"/nome
    dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True).stdout.strip())
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    print(nome,round(dur,1),[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    ha[slug]={"seconds":round(dur,3),"src":f"/audios/{nome}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# sitemaps
agora=datetime(2027,1,2,11,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art in (art_m,art_a):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-02</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2027-01-02T11:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    if u not in sn:
        idx=sn.find("  <url>");sn=sn[:idx]+entrada+sn[idx:]
limite=agora-timedelta(hours=48);blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S)
vistos,manter,removidos=set(),[],[]
for b in blocos:
    loc=re.search(r"<loc>([^<]+)</loc>",b).group(1)
    dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
    if loc in vistos or dt<limite or dt>agora+timedelta(minutes=10): removidos.append(loc);continue
    vistos.add(loc);manter.append(b)
cab=sn[:sn.find("  <url>")]
(BASE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap-news manter",len(manter),"removidos",len(removidos),"catalogo",len(dados))
# Instagram cards (2 novas + atualizacoes em texto na legenda)
def font(sz):
    for q in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if Path(q).exists(): return ImageFont.truetype(q,sz)
    return ImageFont.load_default()
def card_ig(nome,src,linhas,W=1080,Hh=1350,topo=1010):
    im2=inteiro_blur(Image.open(src).convert("RGB"),W,Hh);timbra(im2)
    d=ImageDraw.Draw(im2,"RGBA");d.rectangle([0,topo,W,Hh],fill=(0,0,0,180));d.rectangle([0,topo,W,topo+12],fill=(220,30,40,255))
    for i,linha in enumerate(linhas): d.text((48,topo+42+i*72),linha,font=font(54),fill=(255,255,255,255))
    im2.save(IG/nome,quality=90);print("ig",nome)
card_ig("card-01-arroio-limpo.jpg",IG/"media-generation-foto-jornal-stica-realista-hor-0-9d2ddc1a-a38d-4b6e-a6a8-b799e1c8537d.webp",
 ["FUTEBOL DE AREIA HOJE","ARENA SOBRE AS ONDAS","JOGOS ÀS 15H E 16H"])
card_ig("card-02-meleiro-limpo.jpg",IG/"media-generation-foto-jornal-stica-realista-hor-0-44c37af2-c93a-4796-b515-412785c475ca.webp",
 ["MELEIRO: COLETA DE LIXO","COMEÇA ÀS 4H DA MANHÃ","DURANTE JANEIRO"])
story=inteiro_blur(Image.open(IG/"media-generation-foto-jornal-stica-realista-hor-0-9d2ddc1a-a38d-4b6e-a6a8-b799e1c8537d.webp").convert("RGB"),1080,1920);timbra(story)
d=ImageDraw.Draw(story,"RGBA");d.rectangle([0,1450,1080,1920],fill=(0,0,0,180));d.rectangle([0,1450,1080,1462],fill=(220,30,40,255))
for i,linha in enumerate(["FUTEBOL DE AREIA HOJE","ARENA SOBRE AS ONDAS","JOGOS ÀS 15H E 16H"]):
    d.text((54,1500+i*92),linha,font=font(68),fill=(255,255,255,255))
story.save(IG/"story-limpo.jpg",quality=90)
legenda=("⚽ FUTEBOL DE AREIA HOJE NO ARROIO + 🚛 COLETA DE LIXO ÀS 4H EM MELEIRO\n\n"
"🏖️ Taça UNESC na Arena Sobre as Ondas, em Balneário Arroio do Silva, neste sábado (2):\n"
"🕒 15h — Braslowa x Marcelo Soluções/VM/UC\n"
"🕓 16h — Ermo x Amigos do Bereta\n\n"
"🚛 Em Meleiro, a coleta de lixo começa às 4h da manhã durante janeiro: coloque os resíduos com antecedência, na noite anterior.\n\n"
"⛈️ E atenção ao tempo: aviso amarelo de tempestade do INMET vale neste sábado (2) e no domingo (3) até as 23h59 em Sombrio, Balneário Gaivota e região.\n\n"
"📸 Imagens ilustrativas\n"
"✍️ Matérias da redação do Portal LivreSom\n"
f"Matéria completa 👇\nhttps://portal.livresom.com/noticias/{slug_a}.html\n"
f"https://portal.livresom.com/noticias/{slug_m}.html\n\n"
"@prefeituradoarroio @prefeiturameleiro\n\n"
"#BalnearioArroioDoSilva #FutebolDeAreia #Meleiro #PortalLivreSom #AMESC #SulSC\n")
(IG/"legenda.txt").write_text(legenda,encoding="utf-8")
print("OK edicao 1100 novas",novas)
