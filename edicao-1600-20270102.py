#!/usr/bin/env python3
"""Edicao 16h 02/01/2027: itens 1151/1152 do coletor (Torres), sem revarrer."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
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
assert len(dados)==678 and dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and dados[0].get("fixado")
ordem_max=max(d.get("ordem",0) for d in dados)

ARTS=[
 dict(slug="torres-banho-mar-assistido-tercas-janeiro-guaritas-praia-acessivel",
  img_src="instagram/edicao-1600-20270102/media-generation-foto-jornal-stica-realista-hor-0-6c7d7a15-00d7-4c48-a06f-7ad8925cafaf.webp",
  imagem="torres-banho-assistido-praia-acessivel-20270102-limpo.webp",
  og="torres-banho-assistido-praia-acessivel-20270102-og-limpo.jpg",
  titulo="Torres: banho de mar assistido às terças de janeiro; veja datas e guaritas",
  subtitulo="Programa Rede Praia Acessível 2027 atende das 9h30 às 15h30 nos Molhes, Praia da Cal, Parque da Guarita e Itapeva",
  resumo="Banho de mar assistido em Torres às terças de janeiro, das 9h30 às 15h30: dia 5 nos Molhes, dia 12 na Praia da Cal, dia 19 no Parque da Guarita e dia 26 em Itapeva, pelo Programa Rede Praia Acessível 2027.",
  alt="Idosa sorrindo em cadeira anfíbia azul entrando no mar raso acompanhada por guarda-vidas e profissional de apoio, com guarita ao fundo",
  fonte_nome="Prefeitura de Torres, 02/01/2027",
  fontes=[("TORRES2027-01","Prefeitura de Torres — Programa Rede Praia Acessível 2027 garante banho assistido em Torres, cronograma de janeiro",
    "https://torres.rs.gov.br/2026/01/02/verao-para-todos-programa-rede-praia-acessivel-2027-garante-banho-assistido-em-torres/")],
  corpo=[
   "Quem precisa de apoio para entrar no mar em Torres tem atendimento marcado em janeiro: o Programa Rede Praia Acessível 2027 oferece banho assistido todas as terças-feiras, das 9h30 às 15h30, em quatro pontos da orla, informou a Prefeitura neste sábado (2). O atendimento é voltado a pessoas com deficiência, pessoas com mobilidade reduzida, idosos e a quem necessitar de apoio para aproveitar a praia com segurança.",
   "O cronograma de janeiro é o seguinte: na terça-feira, dia 5, o atendimento é na Guarita 04, nos Molhes; no dia 12, na Guarita 10, na Praia da Cal; no dia 19, na Guarita 11, no Parque da Guarita; e no dia 26, na Guarita 17, em Itapeva. Em todos os dias, o horário é o mesmo, das 9h30 às 15h30.",
   "Para participar, basta comparecer à guarita do dia dentro do horário de atendimento. A Prefeitura apresenta o programa como uma ação de inclusão para que ninguém fique apenas olhando o mar de longe, com lazer e qualidade de vida à beira-mar durante a temporada.",
   "O Portal LivreSom atualizará esta matéria com o primeiro dia de atendimento, na terça-feira (5), nos Molhes.",
   "Redação do Portal LivreSom, com informações da Prefeitura de Torres."],
  cards_titulo="🏖️ Banho assistido em Torres — terças de janeiro, 9h30 às 15h30",
  cards=[("📅 5 de janeiro",["Guarita 04 — Molhes","Das 9h30 às 15h30"]),
         ("📅 12 de janeiro",["Guarita 10 — Praia da Cal","Das 9h30 às 15h30"]),
         ("📅 19 de janeiro",["Guarita 11 — Parque da Guarita","Das 9h30 às 15h30"]),
         ("📅 26 de janeiro",["Guarita 17 — Itapeva","Das 9h30 às 15h30"]),
         ("♿ Quem pode participar",["Pessoas com deficiência ou mobilidade reduzida","Idosos e quem precisar de apoio para entrar no mar"]),
         ("📍 Como participar",["Compareça à guarita do dia","Dentro do horário de atendimento"])],
  tts=("Torres: banho de mar assistido às terças de janeiro. "
   "O Programa Rede Praia Acessível dois mil e vinte e sete oferece banho assistido todas as terças-feiras de janeiro, das nove e meia da manhã às três e meia da tarde, informou a Prefeitura de Torres. "
   "O atendimento é para pessoas com deficiência, mobilidade reduzida, idosos e quem precisar de apoio para entrar no mar com segurança. "
   "No dia cinco, o atendimento é na Guarita zero quatro, nos Molhes. No dia doze, na Guarita dez, na Praia da Cal. No dia dezenove, na Guarita onze, no Parque da Guarita. E no dia vinte e seis, na Guarita dezessete, em Itapeva. "
   "Para participar, basta comparecer à guarita do dia dentro do horário. "
   "Redação do Portal LivreSom. Narração: repórter do Portal LivreSom.")),
 dict(slug="torres-falta-luz-litoral-norte-15042-unidades-sabado-ceee-equatorial",
  img_src="instagram/edicao-1600-20270102/media-generation-foto-jornal-stica-realista-hor-0-2631ebbf-9fb5-453b-85a1-982b7e8a7c47.webp",
  imagem="torres-falta-luz-equipe-reparo-rede-20270102-limpo.webp",
  og="torres-falta-luz-equipe-reparo-rede-20270102-og-limpo.jpg",
  titulo="Torres entre as mais afetadas pela falta de luz no Litoral Norte neste sábado",
  subtitulo="Pouco antes das 9h, 15.042 unidades estavam sem energia em 23 municípios; CEEE Equatorial segue com 530 equipes e sem previsão precisa de normalização",
  resumo="Falta de luz em Torres e no Litoral Norte gaúcho neste sábado (2): 15.042 unidades sem energia em 23 municípios pouco antes das 9h, com Torres entre as mais afetadas. CEEE Equatorial mantém 530 equipes e ainda não tem previsão precisa de normalização completa.",
  alt="Equipe de concessionária em caminhão cesto reparando poste e fios em rua com galhos caídos após temporal",
  fonte_nome="Folha do Litoral Norte, com Litoral na Rede, e CEEE Equatorial, 02/01/2027",
  fontes=[("TORRES2027-02","Folha do Litoral Norte, com informações de Litoral na Rede — primeiro sábado de 2027 começa sem luz para mais de 15 mil consumidores no Litoral Norte",
    "https://www.folhadolitoralnorte.com.br/noticia/bca06441-2504-45a6-8c3c-79165955b9bb")],
  corpo=[
   "Torres está entre os municípios mais afetados pela falta de luz no Litoral Norte gaúcho neste sábado (2), quarto dia após o temporal de quarta-feira (30). Pouco antes das 9h, 15.042 unidades consumidoras estavam sem energia elétrica em 23 municípios da região, segundo levantamento do Litoral na Rede reproduzido pela Folha do Litoral Norte. Arroio do Sal, Caraá, Torres e Mostardas concentram o maior número de unidades interrompidas.",
   "Em toda a sua área de concessão no estado, a CEEE Equatorial informou que às 9h deste sábado ainda havia 43,5 mil clientes sem energia. No pico da ocorrência, registrado às 19h50 de quarta-feira (30), eram 485,5 mil consumidores afetados. A distribuidora mantém 530 equipes mobilizadas, com reforço de profissionais de outras distribuidoras do grupo, e informou que ainda não há previsão precisa para a normalização completa do fornecimento.",
   "A orientação para quem está sem luz em Torres é registrar a falta pelos canais oficiais da CEEE Equatorial e manter distância de fios rompidos, postes danificados e árvores sobre a fiação. O Portal LivreSom atualizará esta matéria assim que a concessionária divulgar um novo balanço com a situação do município.",
   "Redação do Portal LivreSom, com informações da Folha do Litoral Norte, do Litoral na Rede e da CEEE Equatorial."],
  cards_titulo="💡 Falta de luz no Litoral Norte — balanço de sábado (2)",
  cards=[("🔌 15.042 unidades",["Sem energia em 23 municípios","Pouco antes das 9h de sábado (Litoral na Rede)"]),
         ("📍 Torres entre as mais afetadas",["Com Arroio do Sal, Caraá e Mostardas","Maior número de unidades interrompidas"]),
         ("🛠️ 530 equipes",["CEEE Equatorial mobilizada no estado","43,5 mil clientes sem luz às 9h na área da concessionária"]),
         ("⏳ Sem previsão precisa",["Normalização completa ainda sem horário","Pico foi de 485,5 mil afetados na quarta, às 19h50"]),
         ("⚠️ Segurança",["Distância de fios rompidos e postes danificados","Registre a falta nos canais oficiais da CEEE Equatorial"])],
  tts=("Torres entre as mais afetadas pela falta de luz no Litoral Norte neste sábado. "
   "Pouco antes das nove da manhã, quinze mil e quarenta e duas unidades consumidoras estavam sem energia elétrica em vinte e três municípios da região, segundo levantamento do Litoral na Rede. Arroio do Sal, Caraá, Torres e Mostardas concentram o maior número de unidades interrompidas. "
   "A CEEE Equatorial informou que às nove da manhã ainda havia quarenta e três mil e quinhentos clientes sem energia em toda a sua área no estado, com quinhentas e trinta equipes mobilizadas e sem previsão precisa de normalização completa. "
   "Quem está sem luz deve registrar a falta pelos canais oficiais da concessionária e manter distância de fios rompidos. "
   "Redação do Portal LivreSom. Narração: repórter do Portal LivreSom.")),
]

novos=[]
for i,a in enumerate(ARTS):
    slug=a["slug"]; assert slug not in {d["slug"] for d in dados}
    art={"slug":slug,"data":"2027-01-02","hora":"16:00",
     "imagem":a["imagem"],"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
     "destaque":False,"secao":"grid","ordem":ordem_max+1+i,
     "label":f"Serviço · Torres/RS · 02/01, 16:00","data_cat":"","data_city":"",
     "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug+".mp3",
     "titulo":a["titulo"],"subtitulo":a["subtitulo"],"resumo":a["resumo"],
     "cidade":"Torres/RS","cidade_key":"torres","cidades_keys":["torres"],
     "categoria":"Serviço","categoria_key":"servico","imagem_credito":"Imagem ilustrativa",
     "img_alt":a["alt"],"fonte_nome":a["fonte_nome"],
     "fontes":[{"titulo":t,"slug_curto":c} for c,t,u in a["fontes"]],"corpo":a["corpo"]}
    im=Image.open(BASE/a["img_src"]).convert("RGB");print(slug,"foto",im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/a["imagem"],quality=76)
    timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/a["og"],quality=86)
    print("capa bytes",(BASE/"images"/a["imagem"]).stat().st_size,"og",(BASE/"images"/a["og"]).stat().st_size)
    audio(art["audio"],a["tts"],"avocado_v2:vdc_5723_pt_br_2324b424")
    novos.append((a,art))

for a,art in novos: dados.insert(1,art)  # segunda entra primeiro? corrigido abaixo
# ordem no feed: banho assistido (servico) antes da falta de luz? falta de luz e mais urgente do dia -> primeiro apos Alpha
# dados[1]=falta de luz, dados[2]=banho (insert sequencial) — manter assim
for a,art in novos:
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+a["corpo"][0][:40];assert ancora in pagina,art["slug"]
    pagina=pagina.replace(ancora,cards(a["cards_titulo"],a["cards"])+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{a['imagem']}",f"https://portal.livresom.com/images/{a['og']}")
    pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
    travas(pagina)
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
fl=json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8"))
for a,art in novos:
    for c,t,u in a["fontes"]:
        assert c not in fl["links"],c
        fl["links"][c]={"criado":"2027-01-02","materia":art["slug"],"titulo":t,"url":u}
(BASE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for a,art in novos:
    mp3=BASE/"audios"/art["audio"]
    dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True).stdout.strip())
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    print(art["audio"],round(dur,1),[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    ha[art["slug"]]={"seconds":round(dur,3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
for a,art in novos:
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-02</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
agora=datetime(2027,1,2,16,0,tzinfo=timezone(timedelta(hours=-3)))
sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for a,art in reversed(novos):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u in sn: continue
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2027-01-02T16:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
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
print("sitemap-news manter",len(manter),"removidos",removidos,"catalogo",len(dados))
print("OK edicao 1600",[art["slug"] for a,art in novos])
