#!/usr/bin/env python3
"""28/12 20:16 Maikon: Arena Verão GWP Gaivota, autoria Jorge Pimentel, artes oficiais."""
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
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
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
slug="balneario-gaivota-arena-verao-gwp-aulas-gratuitas-surf-futevolei-volei-muay-thai-zumba"
capa="gaivota-arena-verao-gwp-praia-20261228-limpo.webp"
og="gaivota-arena-verao-gwp-praia-20261228-og-limpo.jpg"
artes=[
 ("1d/1d104aae203a216e687dac65e22d78eff5175fa5a4d875b6ebdc712c5d9bf0c9.jpg",capa,1200,675),
 ("a5/a5de2bd0e2d31a7bcaf0784e7e7398c72cb1c4048edc66af492322b4816a4cf2.jpg","gaivota-arena-verao-gwp-terceira-avenida-20261228-limpo.webp",1200,675),
 ("92/9208243b5ebfdb4b9fbdefa341de0d6004853c4c00aa238268d604cfc2595d40.jpg","gaivota-arena-verao-gwp-surf-20261228-limpo.webp",1000,1094),
 ("4a/4a505f655b45399c626b95368351b2a011a6b8cbeff5f5bf7ca5e5d28404ea48.jpg","gaivota-arena-verao-gwp-futevolei-20261228-limpo.webp",1000,1000),
 ("6f/6f33b9f298d1ee941c1ed8f0eca78cfbc26daddc4a6b26777b3e72eb2f7616a4.jpg","gaivota-arena-verao-gwp-volei-praia-20261228-limpo.webp",1000,1000),
]
for src,nome,W,Hh in artes:
    im=Image.open(ML/src).convert("RGB")
    timbra(inteiro_blur(im,W,Hh)).save(BASE/"images"/nome,quality=84);print(nome)
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "O verão em Balneário Gaivota tem esporte, diversão e qualidade de vida na Temporada 2027 com a Arena Verão GWP Empreendimentos. As arenas estão montadas em dois pontos estratégicos da cidade, com aulas gratuitas e atividades para todas as idades.",
 "Na Arena da Terceira Avenida, próxima à rótula da Terceira Avenida com a Jonatã Imóveis, as aulas gratuitas são às terças e quintas-feiras: ginástica para a terceira idade das 17h15 às 18h, muay thai das 18h às 19h e zumba também das 18h às 19h.",
 "Na Arena da Praia, na orla, ao final da Terceira Avenida, as atividades são à beira-mar: surf às terças e quintas, das 9h às 10h30; futevôlei às segundas e quartas, das 16h30 às 17h30; e vôlei de praia às segundas e quartas, das 17h30 às 18h30.",
 "Para as aulas de surf, as inscrições estão abertas pelo WhatsApp (48) 99695-9813, com vagas limitadas. A realização é da Secretaria Municipal de Esportes e da Prefeitura Municipal de Balneário Gaivota, com a Arena Verão GWP Empreendimentos.",
 "Jorge Pimentel, com informações da Secretaria Municipal de Esportes e da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-28","hora":"20:16",
 "imagem":capa,"img_w":1200,"img_h":675,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Esporte · Balneário Gaivota · 28/12, 20:16","data_cat":"","data_city":"",
 "autor":"Jorge Pimentel","autor_url":"/pimentel.html","autor_foto":"/jorge-pimentel-colunista-20261215-480.webp",
 "audio":slug+".mp3",
 "titulo":"Arena Verão GWP em Balneário Gaivota: aulas gratuitas de surf, futevôlei, vôlei, muay thai e zumba",
 "subtitulo":"Dois pontos na Terceira Avenida e na orla, com ginástica para a terceira idade; surf tem inscrições pelo WhatsApp (48) 99695-9813 e vagas limitadas",
 "resumo":"Arena Verão GWP Empreendimentos em Balneário Gaivota: aulas gratuitas na Terceira Avenida (ginástica 3ª idade, muay thai e zumba, terças e quintas) e na Arena da Praia (surf, futevôlei e vôlei de praia); inscrições do surf pelo (48) 99695-9813",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
 "categoria":"Esporte","categoria_key":"esporte",
 "imagem_credito":"Arte oficial da Arena Verão GWP Empreendimentos com surf, futevôlei e vôlei de praia. Divulgação",
 "img_alt":"Arte da Arena Verão GWP Empreendimentos com surf às terças e quintas das 9h às 10h30, futevôlei segundas e quartas das 16h30 às 17h30 e vôlei de praia das 17h30 às 18h30",
 "fonte_nome":"Secretaria Municipal de Esportes e Prefeitura de Balneário Gaivota, 28/12/2026",
 "fontes":[{"titulo":"Prefeitura de Balneário Gaivota — Arena Verão GWP Empreendimentos, Temporada 2027, 28/12/2026","slug_curto":"GAIVOTA2026-08"}],
 "corpo":corpo}
audio(art["audio"],
 "Arena Verão G W P em Balneário Gaivota: aulas gratuitas de surf, futevôlei, vôlei de praia, muay thai e zumba. "
 "As arenas estão montadas em dois pontos da cidade, com atividades para todas as idades. "
 "Na Arena da Terceira Avenida, próxima à rótula com a Jonatã Imóveis, às terças e quintas: ginástica para a terceira idade das dezessete e quinze às dezoito horas, muay thai das dezoito às dezenove e zumba das dezoito às dezenove. "
 "Na Arena da Praia, na orla, ao final da Terceira Avenida: surf às terças e quintas, das nove às dez e meia; futevôlei às segundas e quartas, das dezesseis e meia às dezessete e meia; e vôlei de praia às segundas e quartas, das dezessete e meia às dezoito e meia. "
 "Inscrições do surf pelo WhatsApp: quarenta e oito, nove nove seis nove cinco, nove oito um três. Vagas limitadas. "
 "Realização da Secretaria Municipal de Esportes e da Prefeitura de Balneário Gaivota. "
 "Jorge Pimentel. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_13210_pt_br")
dados.insert(1,art)
bloco=cards("🏖️ Arena da Praia — orla, ao final da Terceira Avenida",[
 ("🏄 Surf",["Terças e quintas","9h às 10h30","Inscrições WhatsApp (48) 99695-9813 · vagas limitadas"]),
 ("⚽ Futevôlei",["Segundas e quartas","16h30 às 17h30"]),
 ("🏐 Vôlei de praia",["Segundas e quartas","17h30 às 18h30"]),
])+cards("🌴 Arena da Terceira Avenida — perto da rótula / Jonatã Imóveis",[
 ("🧘 Ginástica 3ª idade",["Terças e quintas","17h15 às 18h"]),
 ("🥊 Muay thai",["Terças e quintas","18h às 19h"]),
 ("💃 Zumba",["Terças e quintas","18h às 19h"]),
 ("🎟️ Gratuito",["Aulas gratuitas para todas as idades","Secretaria Municipal de Esportes e Prefeitura"]),
])+galeria(artes[1][1],"Arte oficial da Arena Verão GWP com muay thai, ginástica terceira idade e zumba às terças e quintas",
 "Arena da Terceira Avenida: muay thai, ginástica para a terceira idade e zumba. Arte oficial/divulgação")\
 +galeria(artes[2][1],"Arte oficial das aulas de surf da Arena Verão GWP, terças e quintas das 9h às 10h30, inscrições pelo WhatsApp",
 "Aulas de surf gratuitas, vagas limitadas: inscrições pelo WhatsApp (48) 99695-9813. Arte oficial/divulgação")\
 +galeria(artes[3][1],"Arte oficial do futevôlei da Arena Verão GWP","Futevôlei na Arena da Praia. Arte oficial/divulgação")\
 +galeria(artes[4][1],"Arte oficial do vôlei de praia da Arena Verão GWP","Vôlei de praia na Arena da Praia. Arte oficial/divulgação")
pagina=gp.render_artigo(art,dados)
ancora="<p>O verão em Balneário Gaivota"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "GAIVOTA2026-08" in pagina and "(48) 99695-9813" in pagina and "17h15" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
r=subprocess.run(["python3","tools/fonte_curta.py","registrar","GAIVOTA2026-08",
 "Prefeitura de Balneário Gaivota — Arena Verão GWP Empreendimentos, Temporada 2027, 28/12/2026",
 "https://balneariogaivota.sc.gov.br",slug],cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout,r.stderr);assert r.returncode==0
agora=datetime(2026,12,28,20,16,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T20:16:00-03:00</news:publication_date>\n"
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
