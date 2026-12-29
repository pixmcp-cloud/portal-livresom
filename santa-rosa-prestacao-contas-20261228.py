#!/usr/bin/env python3
"""28/12 21:29 Maikon: Santa Rosa do Sul prestacao de contas 2026 + ordens R$10 mi, artes oficiais."""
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
'.pl-servico-card{background:linear-gradient(145deg,#7a0d12,#b8860b);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(122,13,18,.25)}'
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
slug="santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro"
capa="santa-rosa-do-sul-prestacao-contas-2026-convite-20261228-limpo.webp"
og="santa-rosa-do-sul-prestacao-contas-2026-convite-20261228-og-limpo.jpg"
artes=[
 ("56/56e36828016d32ecda1376fcd88dc0f5c181d9a578b1e1686c2d2119961f6dcb.jpg",capa,1000,1500),
 ("9f/9f505ff4794d195a601afdcfafb41f972b232f996ab82303ff9c9894b8f15578.jpg","santa-rosa-do-sul-ordens-servico-10-milhoes-20261228-limpo.webp",900,1600),
]
for src,nome,W,Hh in artes:
    im=Image.open(ML/src).convert("RGB")
    timbra(inteiro_blur(im,W,Hh)).save(BASE/"images"/nome,quality=84);print(nome)
convite=Image.open(ML/artes[0][0]).convert("RGB")
timbra(inteiro_blur(convite,1200,630)).save(BASE/"images"/og,quality=88);print(og)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "A Administração Municipal de Santa Rosa do Sul apresenta nesta terça-feira (29), às 16h, no auditório da Prefeitura, a prestação de contas do exercício de 2026 e entrega ordens de serviço que somam R$ 10 milhões em investimentos.",
 "No encontro, aberto aos profissionais e veículos de imprensa da região e à comunidade, serão apresentados os principais investimentos, obras e ações desenvolvidas pela Administração Municipal ao longo do ano.",
 "As ordens de serviço contemplam o Programa Estrada Boa Rural, na Etapa 1, no trecho das comunidades de Vila Bitencourt, Lageado e Peroba, e o Parque Industrial, com obras de pavimentação e a construção de cinco pavilhões.",
 "Segundo a Assessoria de Comunicação da Prefeitura de Santa Rosa do Sul, o encontro é uma oportunidade para conhecer os resultados do trabalho desenvolvido em 2026 e os novos investimentos voltados à infraestrutura e ao desenvolvimento econômico do município.",
 "Redação do Portal LivreSom, com informações da Assessoria de Comunicação da Prefeitura de Santa Rosa do Sul. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-28","hora":"21:29",
 "imagem":capa,"img_w":1000,"img_h":1500,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Cidade · Santa Rosa do Sul · 28/12, 21:29","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Santa Rosa do Sul apresenta prestação de contas de 2026 e entrega R$ 10 milhões em ordens de serviço nesta terça (29)",
 "subtitulo":"Encontro às 16h no auditório da Prefeitura, com Estrada Boa Rural Etapa 1 (Vila Bitencourt, Lageado e Peroba) e Parque Industrial com pavimentação e cinco pavilhões",
 "resumo":"Santa Rosa do Sul: prestação de contas de 2026 nesta terça (29), às 16h, no auditório da Prefeitura, com entrega de R$ 10 milhões em ordens de serviço — Estrada Boa Rural Etapa 1 e Parque Industrial",
 "cidade":"Santa Rosa do Sul","cidade_key":"santa-rosa-do-sul","cidades_keys":["santa-rosa-do-sul"],
 "categoria":"Cidade","categoria_key":"cidade",
 "imagem_credito":"Arte oficial do convite da Prefeitura de Santa Rosa do Sul para a prestação de contas de 2026. Divulgação",
 "img_alt":"Convite oficial da prestação de contas 2026 da Administração Municipal de Santa Rosa do Sul, terça-feira 29 de dezembro, às 16h, no auditório da Prefeitura",
 "fonte_nome":"Assessoria de Comunicação da Prefeitura de Santa Rosa do Sul, 28/12/2026",
 "fontes":[{"titulo":"Prefeitura de Santa Rosa do Sul — convite à imprensa: prestação de contas de 2026 e entrega de R$ 10 milhões em ordens de serviço, 28/12/2026","slug_curto":"SANTAROSA2026-01"}],
 "corpo":corpo}
audio(art["audio"],
 "Santa Rosa do Sul apresenta a prestação de contas de dois mil e vinte e seis e entrega dez milhões de reais em ordens de serviço nesta terça-feira, dia vinte e nove, às dezesseis horas, no auditório da Prefeitura. "
 "No encontro serão apresentados os principais investimentos, obras e ações da Administração Municipal ao longo do ano. "
 "As ordens de serviço contemplam o Programa Estrada Boa Rural, Etapa um, no trecho das comunidades de Vila Bitencourt, Lageado e Peroba, e o Parque Industrial, com pavimentação e a construção de cinco pavilhões. "
 "O convite é da Assessoria de Comunicação da Prefeitura de Santa Rosa do Sul, para a imprensa da região e a comunidade. "
 "Redação do Portal LivreSom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("📋 Prestação de contas 2026 — Santa Rosa do Sul",[
 ("🗓️ Quando",["Terça-feira, 29 de dezembro","Às 16h"]),
 ("📍 Onde",["Auditório da Prefeitura","Santa Rosa do Sul/SC"]),
 ("💰 R$ 10 milhões",["Ordens de serviço entregues no encontro"]),
])+cards("🛣️ Obras contempladas",[
 ("🚜 Estrada Boa Rural — Etapa 1",["Trecho: Vila Bitencourt, Lageado e Peroba"]),
 ("🏭 Parque Industrial",["Pavimentação","Construção de cinco pavilhões"]),
 ("🎤 Convite",["Imprensa da região e comunidade","Assessoria de Comunicação da Prefeitura"]),
])+galeria(artes[1][1],"Arte oficial da entrega das ordens de serviço de R$ 10 milhões em Santa Rosa do Sul, Estrada Boa Rural Etapa 1 e Parque Industrial, 29 de dezembro às 16h",
 "Entrega das ordens de serviço: Estrada Boa Rural Etapa 1 e Parque Industrial. Arte oficial/divulgação")
pagina=gp.render_artigo(art,dados)
ancora="<p>A Administração Municipal de Santa Rosa do Sul"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:width" content="1000">','<meta property="og:image:width" content="1200">')
pagina=pagina.replace('<meta property="og:image:height" content="1500">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "SANTAROSA2026-01" in pagina and "R$ 10 milhões" in pagina and "Vila Bitencourt" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
r=subprocess.run(["python3","tools/fonte_curta.py","registrar","SANTAROSA2026-01",
 "Prefeitura de Santa Rosa do Sul — convite à imprensa: prestação de contas de 2026 e entrega de R$ 10 milhões em ordens de serviço, 28/12/2026",
 "https://www.santarosadosul.atende.net",slug],cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout,r.stderr);assert r.returncode==0
agora=datetime(2026,12,28,21,29,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T21:29:00-03:00</news:publication_date>\n"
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
