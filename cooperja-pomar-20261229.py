#!/usr/bin/env python3
"""29/12 08:31 Maikon: Pomar Cooperja produtores maracuja e pitaia, Jacinto Machado."""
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
'.pl-servico-card{background:linear-gradient(145deg,#14532d,#b8860b);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(20,83,45,.25)}'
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
slug="jacinto-machado-pomar-cooperja-produtores-maracuja-pitaia-balanco-safra-2026"
capa="jacinto-machado-pomar-cooperja-encontro-produtores-20261229-limpo.webp"
og="jacinto-machado-pomar-cooperja-encontro-produtores-20261229-og-limpo.jpg"
src="f9/f977cf6f59d890ee3010f02d0fda76f472098ae472eb353ad4daddd79a59dfcc.jpg"
im=Image.open(ML/src).convert("RGB")
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=84);print(capa)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88);print(og)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "O Pomar Cooperja promoveu, recentemente, dois encontros especiais de final de ano com os produtores de maracujá e de pitaia, em Jacinto Machado. As reuniões apresentaram os balanços das safras das frutas em 2026, avaliaram os resultados alcançados, compartilharam experiências e alinharam estratégias para o próximo ciclo produtivo, em 2027.",
 "O primeiro encontro aconteceu no dia 9 de dezembro, no auditório da Sede Administrativa da Cooperja, reunindo os produtores de maracujá. Na ocasião, foram abordados os principais resultados da safra, os desafios enfrentados ao longo deste ano e como se planejar para o próximo, com uma organização voltada para maiores produtividades no campo.",
 "Já no dia 17 de dezembro, foi a vez dos produtores de pitaia, no mesmo local e com a mesma proposta de avaliação das atividades da última safra, em um alinhamento direto entre produtores e cooperativa em busca de maiores resultados.",
 "As reuniões também proporcionaram momentos de troca de conhecimentos e orientações técnicas voltadas ao manejo das culturas, às boas práticas de produção e ao aprimoramento das atividades no campo.",
 "Segundo a Cooperja, a iniciativa reforça a importância do diálogo e da cooperação entre a cooperativa e seus produtores rurais, contribuindo para o desenvolvimento das atividades em fruticultura na região.",
 "Redação do Portal LivreSom, com informações da Cooperja. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-29","hora":"08:31",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Economia · Jacinto Machado · 29/12, 08:31","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Pomar Cooperja reúne produtores de maracujá e pitaia em Jacinto Machado para balanço da safra 2026",
 "subtitulo":"Encontros de final de ano nos dias 9 e 17 de dezembro, no auditório da Sede Administrativa da Cooperja, alinharam estratégias para o ciclo produtivo de 2027",
 "resumo":"Jacinto Machado: Pomar Cooperja reuniu produtores de maracujá (9/12) e de pitaia (17/12) para o balanço das safras de 2026 e o planejamento de 2027, com orientações de manejo e boas práticas",
 "cidade":"Jacinto Machado","cidade_key":"jacinto-machado","cidades_keys":["jacinto-machado"],
 "categoria":"Economia","categoria_key":"economia",
 "imagem_credito":"Encontro de produtores do Pomar Cooperja no auditório da Sede Administrativa da Cooperja, em Jacinto Machado. Foto: Cooperja/divulgação",
 "img_alt":"Produtores rurais reunidos no auditório da Sede Administrativa da Cooperja, em Jacinto Machado, durante encontro do Pomar Cooperja com apresentação sobre produção de mudas e genética",
 "fonte_nome":"Cooperja, 29/12/2026",
 "fontes":[{"titulo":"Cooperja — Pomar Cooperja reúne produtores de maracujá e pitaia: balanços das safras de 2026 e estratégias para 2027, encontros de 9 e 17 de dezembro em Jacinto Machado","slug_curto":"COOPERJA2026-02"}],
 "corpo":corpo}
audio(art["audio"],
 "Pomar Cooperja reúne produtores de maracujá e pitaia em Jacinto Machado para o balanço da safra de dois mil e vinte e seis. "
 "Os dois encontros especiais de final de ano aconteceram no auditório da Sede Administrativa da Cooperja: no dia nove de dezembro, com os produtores de maracujá, e no dia dezessete de dezembro, com os produtores de pitaia. "
 "As reuniões apresentaram os balanços das safras, avaliaram os resultados e os desafios do ano, compartilharam experiências e alinharam estratégias para o próximo ciclo produtivo, em dois mil e vinte e sete, com organização voltada para maiores produtividades no campo. "
 "Também houve troca de conhecimentos e orientações técnicas sobre o manejo das culturas, as boas práticas de produção e o aprimoramento das atividades no campo. "
 "Redação do Portal LivreSom, com informações da Cooperja. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🍈 Pomar Cooperja — encontros de final de ano",[
 ("🟡 Maracujá",["9 de dezembro","Auditório da Sede Administrativa da Cooperja","Jacinto Machado/SC"]),
 ("🌵 Pitaia",["17 de dezembro","Auditório da Sede Administrativa da Cooperja","Jacinto Machado/SC"]),
])+cards("🌱 Balanço e planejamento",[
 ("📊 Safra 2026",["Balanços das safras de maracujá e pitaia","Resultados e desafios do ano avaliados"]),
 ("🎯 Ciclo 2027",["Estratégias alinhadas entre produtores e cooperativa","Organização para maiores produtividades no campo"]),
 ("🧑‍🌾 Orientações técnicas",["Manejo das culturas","Boas práticas de produção","Aprimoramento das atividades no campo"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>O Pomar Cooperja promoveu"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:width" content="1200">','<meta property="og:image:width" content="1200">')
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "COOPERJA2026-02" in pagina and "maracujá" in pagina and "pitaia" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
r=subprocess.run(["python3","tools/fonte_curta.py","registrar","COOPERJA2026-02",
 "Cooperja — Pomar Cooperja reúne produtores de maracujá e pitaia: balanços das safras de 2026 e estratégias para 2027, encontros de 9 e 17 de dezembro em Jacinto Machado",
 "https://www.cooperja.com.br",slug],cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout,r.stderr);assert r.returncode==0
agora=datetime(2026,12,29,8,31,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-29T08:31:00-03:00</news:publication_date>\n"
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
