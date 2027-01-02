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
assert len(dados)==680 and dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and dados[0].get("fixado")
ordem_max=max(d.get("ordem",0) for d in dados)

ARTS=[
 dict(slug="sao-joao-do-sul-br-101-filas-dois-sentidos-pedagio-sabado-2-janeiro",
  img_src="instagram/edicao-1700-20270102/media-generation-foto-jornal-stica-realista-hor-0-79a0a0bb-8caa-4f90-94ec-acbb482b68e3.webp",
  imagem="sao-joao-do-sul-br101-filas-pedagio-20270102-limpo.webp",
  og="sao-joao-do-sul-br101-filas-pedagio-20270102-og-limpo.jpg",
  titulo="São João do Sul: BR-101 tem filas nos dois sentidos perto do pedágio neste sábado",
  subtitulo="Registro das 16h06 mostra trânsito intenso nos sentidos Norte e Sul; Operação Ano Novo da PRF segue até domingo (3)",
  resumo="Trânsito intenso na BR-101 em São João do Sul na tarde deste sábado (2), com filas nos dois sentidos perto da praça de pedágio, registro das 16h06. Sem acidente nem interdição relatados; Operação Ano Novo da PRF vai até domingo (3).",
  alt="Vista aérea de rodovia duplicada com filas de carros nos dois sentidos se aproximando de praça de pedágio, com morros verdes ao fundo",
  cidade="São João do Sul", cidade_key="sao-joao-do-sul", categoria="Trânsito", categoria_key="transito",
  label="Trânsito · São João do Sul · 02/01, 17:00", voz="avocado_v2:melody",
  fonte_nome="2linhas.com, 02/01/2027",
  fontes=[("BR1012027-01","2linhas.com — trânsito intenso e filas nos dois sentidos da BR-101 em São João do Sul, sábado 02/01/2027 às 16h06",
    "https://www.instagram.com/reel/DhtFbKKOH3A/")],
  corpo=[
   "Quem passa pela BR-101 em São João do Sul na tarde deste sábado (2) encontra trânsito intenso e filas nos dois sentidos, Norte e Sul, nas proximidades da praça de pedágio. O registro foi divulgado às 16h06 pelo 2linhas.com, com imagens aéreas da equipe no local mostrando a movimentação e a formação de filas nos dois lados da rodovia.",
   "⏳ Validade deste aviso: tarde de sábado, 02/01/2027, registro das 16h06 (2linhas.com). Depois disso, considere encerrado e confira a atualização mais recente.",
   "Não há relato de acidente nem de interdição no trecho: é o fluxo forte de feriado e temporada. A Operação Ano Novo da Polícia Rodoviária Federal (PRF) segue até domingo (3), dia de retorno intenso previsto nas rodovias federais. Para o trecho Sul da BR-101, a orientação da concessionária para o período é priorizar, quando possível, viagens antes das 7h ou depois das 20h.",
   "A recomendação para quem está na estrada é manter a calma, respeitar a sinalização, guardar distância do veículo da frente e evitar ultrapassagens arriscadas nas filas. Em emergência na rodovia federal, o telefone é 191. O Portal LivreSom atualizará esta matéria com a situação do fluxo no retorno de domingo (3).",
   "Redação do Portal LivreSom, com informações do 2linhas.com."],
  cards_titulo="🚗 BR-101 em São João do Sul — sábado (2), registro das 16h06",
  cards=[("📍 Onde",["BR-101, perto da praça de pedágio","São João do Sul"]),
         ("↔️ Dois sentidos",["Filas nos sentidos Norte e Sul","Trânsito intenso na tarde de sábado"]),
         ("✅ Sem interdição relatada",["Sem acidente relatado no trecho","Fluxo de feriado e temporada"]),
         ("🚔 Operação Ano Novo",["PRF até domingo (3)","Domingo é dia de retorno forte"]),
         ("🕖 Melhor horário",["Antes das 7h ou depois das 20h","Orientação da concessionária para o período"]),
         ("☎️ Emergência",["Rodovia federal: 191","Mantenha distância e respeite a sinalização"])],
  tts=("São João do Sul: B R cento e um tem filas nos dois sentidos perto do pedágio neste sábado. "
   "Quem passa pela rodovia na tarde deste sábado, dia dois, encontra trânsito intenso e filas nos sentidos Norte e Sul, nas proximidades da praça de pedágio de São João do Sul. O registro foi divulgado às quatro e seis da tarde pelo Dois Linhas ponto com, com imagens aéreas do local. "
   "Não há relato de acidente nem de interdição: é o fluxo forte de feriado e temporada. A Operação Ano Novo da Polícia Rodoviária Federal segue até domingo, dia três, dia de retorno intenso. "
   "A recomendação é manter a calma, respeitar a sinalização e guardar distância do veículo da frente. Em emergência na rodovia federal, o telefone é cento e noventa e um. "
   "Redação do Portal LivreSom. Narração: repórter do Portal LivreSom.")),
 dict(slug="criciuma-morre-beto-barata-ex-vice-prefeito-acic-79-anos",
  img_src="instagram/edicao-1700-20270102/media-generation-foto-jornal-stica-realista-hor-0-39fef7f0-5f20-4904-8cf7-009ffa77082c.webp",
  imagem="criciuma-beto-barata-luto-flores-20270102-limpo.webp",
  og="criciuma-beto-barata-luto-flores-20270102-og-limpo.jpg",
  titulo="Criciúma: morre Beto Barata, ex-vice-prefeito e ex-presidente da Acic, aos 79 anos",
  subtitulo="Engenheiro e empresário morreu na noite de sexta-feira (1º); despedida neste sábado (2) no Crematório Milenium, com cerimônia às 18h",
  resumo="Morreu aos 79 anos, na noite de sexta-feira (1º), o engenheiro e empresário Carlos Alberto Barata, o Beto Barata, ex-vice-prefeito de Criciúma e ex-presidente da Acic. Despedida neste sábado (2) no Crematório Milenium, cerimônia às 18h.",
  alt="Arranjo de flores brancas e lírios sobre mesa de madeira em salão de despedida, com vela acesa e cadeiras ao fundo",
  cidade="Criciúma", cidade_key="criciuma", categoria="Cidade", categoria_key="cidade",
  label="Cidade · Criciúma · 02/01, 17:00", voz="avocado_v2:vdc_5723_pt_br_2324b424",
  fonte_nome="Portal Conexão Sul, com Adelor Lessa/portal 4oito, e nota da Acic, 02/01/2027",
  fontes=[("CRICIUMA2027-01","Portal Conexão Sul, com informações de Adelor Lessa/portal 4oito — morre Beto Barata, ex-presidente da Acic e ex-vice-prefeito de Criciúma",
    "https://portalconexaosul.com.br/geral/morre-beto-barata-empresario-ex-presidente-da-acic-e-ex-vice-prefeito-de-criciuma/")],
  corpo=[
   "Criciúma se despede neste sábado (2) de um dos nomes mais conhecidos da sua vida empresarial e pública: morreu na noite de sexta-feira (1º), aos 79 anos, o engenheiro e empresário Carlos Alberto Barata, o Beto Barata, ex-presidente da Associação Empresarial de Criciúma (Acic) e ex-vice-prefeito do município. A despedida ocorre no salão de atos do Crematório Milenium, a partir das 10h, com cerimônia marcada para as 18h deste sábado.",
   "Fundador e dirigente da construtora BBS, considerada uma das primeiras grandes construtoras de Criciúma, Beto Barata também empreendeu em materiais de construção, fabricação de caminhões, concessionárias de veículos, calçados, consórcios e turismo. Na engenharia, participou de obras como o início das fundações da plataforma de pesca do Balneário Rincão e, em 2016, comandou a restauração do prédio da Prefeitura de Criciúma após o incêndio que atingiu o Paço Municipal.",
   "Nas entidades empresariais, presidiu a Acic no início da década de 1990, o Sindicato da Indústria da Construção Civil do Sul Catarinense (Sinduscon) e a Regional Sul da Federação das Indústrias de Santa Catarina (Fiesc). Na vida pública, foi eleito vice-prefeito de Criciúma em 2000 e também atuou como conselheiro do Criciúma Esporte Clube. Em nota, a Acic lamentou a perda e destacou a dedicação de Barata ao empresariado local, nas palavras do presidente Franke Hobold.",
   "Beto Barata deixa a esposa, Eliana Costa Barata, com quem celebrou bodas de ouro em 2022, três filhos e três netos. O Portal LivreSom se solidariza com a família, os amigos e a comunidade criciumense.",
   "Redação do Portal LivreSom, com informações do Portal Conexão Sul, do comunicador Adelor Lessa, do portal 4oito, e da Acic."],
  cards_titulo="🕊️ Beto Barata — despedida e trajetória",
  cards=[("🕊️ Despedida",["Sábado (2), a partir das 10h","Crematório Milenium, Criciúma — cerimônia às 18h"]),
         ("🏛️ Vida pública",["Vice-prefeito de Criciúma","Eleito em 2000"]),
         ("🤝 Entidades",["Presidente da Acic no início dos anos 1990","Também Sinduscon Sul e Regional Sul da Fiesc"]),
         ("🏗️ Engenharia",["Fundador e dirigente da construtora BBS","Restauração do Paço Municipal após o incêndio de 2016"]),
         ("👨‍👩‍👧 Família",["Esposa Eliana Costa Barata","Três filhos e três netos"])],
  tts=("Criciúma: morre Beto Barata, ex-vice-prefeito e ex-presidente da Acic, aos setenta e nove anos. "
   "Morreu na noite de sexta-feira, dia primeiro, o engenheiro e empresário Carlos Alberto Barata, conhecido como Beto Barata. A despedida é neste sábado, dia dois, no salão de atos do Crematório Milenium, a partir das dez da manhã, com cerimônia às seis da tarde. "
   "Fundador e dirigente da construtora B B S, Beto Barata presidiu a Associação Empresarial de Criciúma no início da década de mil novecentos e noventa, o Sinduscon Sul Catarinense e a Regional Sul da Fiesc. Na vida pública, foi eleito vice-prefeito de Criciúma em dois mil e atuou como conselheiro do Criciúma Esporte Clube. Em dois mil e dezesseis, comandou a restauração do prédio da Prefeitura após o incêndio no Paço Municipal. "
   "Ele deixa a esposa, Eliana Costa Barata, três filhos e três netos. O Portal LivreSom se solidariza com a família e com a comunidade criciumense. "
   "Redação do Portal LivreSom. Narração: repórter do Portal LivreSom.")),
]

novos=[]
for i,a in enumerate(ARTS):
    slug=a["slug"]; assert slug not in {d["slug"] for d in dados}
    art={"slug":slug,"data":"2027-01-02","hora":"17:00",
     "imagem":a["imagem"],"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
     "destaque":False,"secao":"grid","ordem":ordem_max+1+i,
     "label":a["label"],"data_cat":"","data_city":"",
     "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug+".mp3",
     "titulo":a["titulo"],"subtitulo":a["subtitulo"],"resumo":a["resumo"],
     "cidade":a["cidade"],"cidade_key":a["cidade_key"],"cidades_keys":[a["cidade_key"]],
     "categoria":a["categoria"],"categoria_key":a["categoria_key"],"imagem_credito":"Imagem ilustrativa",
     "img_alt":a["alt"],"fonte_nome":a["fonte_nome"],
     "fontes":[{"titulo":t,"slug_curto":c} for c,t,u in a["fontes"]],"corpo":a["corpo"]}
    im=Image.open(BASE/a["img_src"]).convert("RGB");print(slug,"foto",im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/a["imagem"],quality=76)
    timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/a["og"],quality=86)
    print("capa bytes",(BASE/"images"/a["imagem"]).stat().st_size,"og",(BASE/"images"/a["og"]).stat().st_size)
    audio(art["audio"],a["tts"],a["voz"])
    novos.append((a,art))

for a,art in reversed(novos): dados.insert(1,art)  # transito primeiro apos a Alpha  # segunda entra primeiro? corrigido abaixo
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
agora=datetime(2027,1,2,17,0,tzinfo=timezone(timedelta(hours=-3)))
sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for a,art in reversed(novos):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u in sn: continue
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2027-01-02T17:00:00-03:00</news:publication_date>\n"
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
print("OK edicao 1700",[art["slug"] for a,art in novos])
