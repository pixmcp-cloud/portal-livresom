#!/usr/bin/env python3
"""29/12 09:23 Maikon: Verao em Timbe do Sul, turismo natureza."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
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
'.pl-servico-card{background:linear-gradient(145deg,#065f46,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(6,95,70,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{margin:18px 0}.pl-galeria img{width:100%;border-radius:16px}.pl-galeria figcaption{font-size:.9rem;opacity:.8;margin-top:6px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def galeria(img,alt,leg):
    return f'<figure class="pl-galeria"><img src="/images/{img}" alt="{alt}" loading="lazy"><figcaption>{leg}</figcaption></figure>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
slug="timbe-do-sul-verao-natureza-cachoeiras-canions-turismo-ferias"
capa="timbe-do-sul-verao-cachoeira-turismo-20261229-limpo.webp"
og="timbe-do-sul-verao-cachoeira-turismo-20261229-og-limpo.jpg"
FOTOS=[
 ("cd/cd9341c156e7b32b36dbff37043cf6908a62beb2bdf81eac02f8f3562eef1423.jpg","timbe-do-sul-verao-cachoeira-turismo-20261229-limpo.webp","Cachoeira de águas cristalinas entre rochas e mata em Timbé do Sul","Cachoeira em Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação"),
 ("47/4797cb4ada331f8c80a63ff44d8fc6028271337b8b5d1e4776d61ec3bd8df641.jpg","timbe-do-sul-verao-poco-cristalino-20261229-limpo.webp","Poço de águas cristalinas esverdeadas entre pedras e mata em Timbé do Sul","Poço de águas cristalinas em Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação"),
 ("ef/ef3c63dc27919909fb1aae2fae434af75af98225f87f82fc030eb8e4635983ed.jpg","timbe-do-sul-verao-voo-aventura-20261229-limpo.webp","Voo de aventura sobre as montanhas e o vale verde de Timbé do Sul","Voo de aventura sobre Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação"),
 ("c3/c39750f48a89a1e1df4eca7092e0263eb70b29fbb4e635bc1134632b047c313d.jpg","timbe-do-sul-verao-paleotoca-20261229-limpo.webp","Interior de paleotoca iluminada em Timbé do Sul, com visitante observando as marcas nas paredes","Paleotoca em Timbé do Sul, registro da pré-história. Foto: Prefeitura de Timbé do Sul/divulgação"),
 ("a0/a01660c3ebbc249f8950c6709a6d37e797975a6d4f65b9a291b2ff9de80e68d5.jpg","timbe-do-sul-verao-canion-trilha-20261229-limpo.webp","Trilheira com mochila diante dos paredões de cânion em Timbé do Sul","Trilha com vista para os cânions de Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação"),
 ("8a/8af8718ae997538b8ad69b77d4963301cc2b280304350c8f7da29f431d3a6206.jpg","timbe-do-sul-verao-camping-noite-20261229-limpo.webp","Barraca de camping iluminada sob céu estrelado nas montanhas de Timbé do Sul","Camping sob as estrelas em Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação"),
 ("3e/3ee5fd5fe47c6d7a0c2426ea0cb10100e5dedfb570badbeec08f7a1f6c9b9029.jpg","timbe-do-sul-verao-rio-verde-20261229-limpo.webp","Rio de águas verdes entre pedras e mata fechada em Timbé do Sul","Rio de águas cristalinas em Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação"),
 ("bc/bca62087dacfd90f9186194b83c4eb97a14c3f1ab26953bfe13bb00f144f0f21.jpg","timbe-do-sul-verao-mirante-bike-20261229-limpo.webp","Ciclistas em mirante com vista para o vale e as montanhas de Timbé do Sul","Mirante nas montanhas de Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação"),
]
for src,nome,alt,leg in FOTOS:
    im=Image.open(ML/src).convert("RGB")
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=84);print(nome)
im=Image.open(ML/FOTOS[0][0]).convert("RGB")
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88);print(og)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert any("sombrio-73" in d["slug"] for d in dados), "aguardar Sombrio"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "Entre montanhas, águas cristalinas e paisagens encantadoras, Timbé do Sul é o destino ideal para quem busca descanso, aventura e conexão com a natureza nestas férias. Que tal trocar a correria do dia a dia pelo som das cachoeiras, pelo ar puro das montanhas e por um mergulho em águas cristalinas? O município está de portas abertas para receber turistas que desejam aproveitar o verão de uma maneira especial.",
 "Com uma natureza privilegiada, Timbé do Sul reúne atrativos para diferentes estilos de visitantes. Entre os destinos estão o Balneário Poço do Caixão, a Cascata do Padre, o Poço do Violão, a Cachoeira da Cortina, o Cânion Rio Fortuna e diversas corredeiras que encantam pela beleza natural.",
 "Para quem gosta de explorar novos caminhos, as trilhas do Cânion Rio Fortuna e do Portal do Palmiro proporcionam experiências que unem aventura, contemplação e conhecimento, com destaque também para as paleotocas, que guardam importantes registros da pré-história.",
 "Se a ideia é viver novas emoções, o município também oferece opções como voos de asa-delta, passeios de balão, rapel, escalada, trekking e banhos de cachoeira. Timbé do Sul conta com condutores capacitados para acompanhar os visitantes, sendo indispensável a contratação desses profissionais em determinadas atividades.",
 "A rede de hospedagem também está crescendo, oferecendo cabanas, pousadas, hostel e áreas de camping, com opções para famílias, casais, grupos de amigos e aventureiros. Este ano, a BR-285, a Serra da Rocinha, teve a pavimentação asfáltica concluída, sendo aberta para passagem e turismo.",
 "Para planejar a visita, conhecer os atrativos, consultar hospedagens e encontrar condutores, acesse o Portal do Turismo, turismo.timbedosul.sc.gov.br, acompanhe o Instagram @euamotimbe ou entre em contato com a Secretaria Municipal de Turismo, Esporte e Cultura pelo telefone (48) 99180-1605.",
 "Neste verão, permita-se descobrir novos caminhos, respirar novos ares e criar boas memórias. Venha para Timbé do Sul, a cidade das montanhas e das águas cristalinas. Seu próximo destino está aqui!",
 "Redação do Portal LivreSom, com informações da Assessoria de Comunicação da Prefeitura Municipal de Timbé do Sul. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-29","hora":"09:23",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Turismo · Timbé do Sul · 29/12, 09:23","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Verão em Timbé do Sul: cachoeiras, cânions e paleotocas convidam a viver a natureza nas férias",
 "subtitulo":"Balneário Poço do Caixão, Cascata do Padre, Poço do Violão, Cachoeira da Cortina e Cânion Rio Fortuna entre os atrativos; BR-285 pavimentada e Secretaria de Turismo no (48) 99180-1605",
 "resumo":"Timbé do Sul no verão: Poço do Caixão, Cascata do Padre, Poço do Violão, Cachoeira da Cortina, Cânion Rio Fortuna, trilhas, paleotocas, asa-delta, balão e rapel, com hospedagem crescente e a BR-285 pavimentada",
 "cidade":"Timbé do Sul","cidade_key":"timbe-do-sul","cidades_keys":["timbe-do-sul"],
 "categoria":"Turismo","categoria_key":"turismo",
 "imagem_credito":"Cachoeira de águas cristalinas em Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação",
 "img_alt":FOTOS[0][2],
 "fonte_nome":"Assessoria de Comunicação da Prefeitura de Timbé do Sul, 29/12/2026",
 "fontes":[{"titulo":"Prefeitura de Timbé do Sul — Verão em Timbé do Sul é convite para viver a natureza e colecionar experiências: atrativos, trilhas, aventura, hospedagem, BR-285 pavimentada e contatos do turismo","slug_curto":"TIMBE2026-02"}],
 "corpo":corpo}
audio(art["audio"],
 "Verão em Timbé do Sul: cachoeiras, cânions e paleotocas convidam a viver a natureza nas férias. "
 "Entre montanhas, águas cristalinas e paisagens encantadoras, o município recebe turistas que buscam descanso, aventura e conexão com a natureza. "
 "Entre os atrativos estão o Balneário Poço do Caixão, a Cascata do Padre, o Poço do Violão, a Cachoeira da Cortina, o Cânion Rio Fortuna e diversas corredeiras. "
 "As trilhas do Cânion Rio Fortuna e do Portal do Palmiro unem aventura, contemplação e conhecimento, com destaque para as paleotocas, registros da pré-história. "
 "Também há voos de asa-delta, passeios de balão, rapel, escalada, trekking e banhos de cachoeira, com condutores capacitados, indispensáveis em determinadas atividades. "
 "A hospedagem cresce com cabanas, pousadas, hostel e áreas de camping, e a BR duzentos e oitenta e cinco, a Serra da Rocinha, teve a pavimentação asfáltica concluída. "
 "Para planejar a visita, acesse turismo ponto timbedosul ponto sc ponto gov ponto br, acompanhe o Instagram arroba euamotimbe ou ligue para a Secretaria de Turismo no quarenta e oito, nove nove um oito zero, um seis zero cinco. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Timbé do Sul. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🌿 Timbé do Sul — águas cristalinas",[
 ("💧 Poço do Caixão",["Balneário Poço do Caixão","Mergulho em águas cristalinas"]),
 ("🌊 Cascatas e poços",["Cascata do Padre","Poço do Violão","Cachoeira da Cortina","Corredeiras"]),
 ("🏞️ Cânion Rio Fortuna",["Trilhas de aventura e contemplação","Portal do Palmiro","Paleotocas da pré-história"]),
])+cards("🧗 Aventura e hospedagem",[
 ("🪂 Emoções",["Asa-delta e passeios de balão","Rapel, escalada e trekking","Banhos de cachoeira","Condutores capacitados — indispensáveis em algumas atividades"]),
 ("🏕️ Onde ficar",["Cabanas e pousadas","Hostel e áreas de camping","Para famílias, casais e aventureiros"]),
 ("🛣️ Como chegar",["BR-285 · Serra da Rocinha","Pavimentação asfáltica concluída","Aberta para passagem e turismo"]),
])+cards("📞 Planeje sua visita",[
 ("🌐 Portal do Turismo",["turismo.timbedosul.sc.gov.br","Atrativos, hospedagens e condutores"]),
 ("📸 Instagram",["@euamotimbe"]),
 ("☎️ Secretaria de Turismo",["Turismo, Esporte e Cultura","(48) 99180-1605"]),
])
gal="".join(galeria(nome,alt,leg) for src,nome,alt,leg in FOTOS[1:])
pagina=gp.render_artigo(art,dados)
ancora="<p>Entre montanhas"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
ancora2="<p>Redação do Portal LivreSom, com informações da Assessoria"
assert ancora2 in pagina
pagina=pagina.replace(ancora2,gal+ancora2,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "TIMBE2026-02" in pagina and "99180-1605" in pagina and "euamotimbe" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
r=subprocess.run(["python3","tools/fonte_curta.py","registrar","TIMBE2026-02",
 "Prefeitura de Timbé do Sul — Verão em Timbé do Sul é convite para viver a natureza e colecionar experiências: atrativos, trilhas, aventura, hospedagem, BR-285 pavimentada e contatos do turismo",
 "https://turismo.timbedosul.sc.gov.br",slug],cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout,r.stderr);assert r.returncode==0
agora=datetime(2026,12,29,9,23,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-29T09:23:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
limite=agora-timedelta(hours=48)
blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S)
vistos,manter,removidos=set(),[],[]
for b in blocos:
    loc=re.search(r"<loc>([^<]+)</loc>",b).group(1)
    dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
    if loc in vistos or dt<limite or dt>agora+timedelta(minutes=10):
        removidos.append(loc);continue
    vistos.add(loc);manter.append(b)
cab=sn[:sn.find("  <url>")]
(BASE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap-news manter",len(manter),"removidos",len(removidos))
