#!/usr/bin/env python3
"""30/12 13:47 Maikon: espumantes Goethe reformulado sem jaba."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/espumantes-goethe-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m,u,data=None):
    r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json");r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,timeout=300) as x: return x.status,read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code,read_json_response(e)
        except Exception: return e.code,{}
def fetch(f,ref):
    st,c=req("GET",f"{API}/contents/{f}?ref={ref}");assert st==200,(f,st)
    if c.get("content"): return base64.b64decode(c["content"])
    st,b=req("GET",f"{API}/git/blobs/{c['sha']}");assert st==200,(f,st)
    return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main");HEAD=ref["object"]["sha"];print("main base",HEAD)
(STAGE/"HEAD.txt").write_text(HEAD)
for f in ["noticias.json","fontes-links.json","home-audio.json","sitemap.xml","sitemap-news.xml","feed.xml"]:
    (STAGE/f).write_bytes(fetch(f,HEAD));print("remoto",f)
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
'.pl-servico-card{background:linear-gradient(145deg,#3b2f13,#14532d);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(59,47,19,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-galeria figure{margin:0}.pl-galeria img{width:100%;height:auto;border-radius:14px;display:block}'
'.pl-galeria figcaption{font-size:.85rem;opacity:.8;margin-top:6px}'
'@media(max-width:640px){.pl-servico-cards,.pl-galeria{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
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
slug="sul-sc-espumantes-goethe-denominacao-origem-vindima-janeiro"
fotos=[
 ("8c/8cacc9c2128a9642b4cd208fd1f7e789bbf39242c9f5ce59624b98dee00c73de.jpg","espumantes-goethe-taca-borbulhas-20261230-limpo.webp","Taça de espumante Goethe em detalhe, com borbulhas"),
 ("18/18b1adc71c4d321a3a54eeb28d5cb04fee9c3b32e06c104476866a9dc3273dbb.jpg","espumantes-goethe-taca-garrafa-20261230-limpo.webp","Taça de espumante Goethe com garrafa ao fundo"),
 ("09/09fb92e9f4459551f59eab66763f491dd4f50919f4b9a5bc5ce6927ce7a3448f.jpg","espumantes-goethe-selo-do-20261230-limpo.webp","Garrafas com selo de Denominação de Origem dos Vales da Uva Goethe"),
 ("ba/baf8d5c3d73be43edca9898680c4c359a91986a5a141a851e67cbb2a99490f32.jpg","espumantes-goethe-uva-parreira-20261230-limpo.webp","Cacho de uva Goethe ainda na parreira"),
]
for rel,nome,alt in fotos:
    im=Image.open(ML/rel).convert("RGB");print(nome,im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=86)
capa=fotos[0][1]; og="espumantes-goethe-taca-borbulhas-20261230-og-limpo.jpg"
im=Image.open(ML/fotos[0][0]).convert("RGB")
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("espumantes Goethe" in json.dumps(d,ensure_ascii=False) for d in dados),"duplicidade"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "Os espumantes elaborados com a uva Goethe, no Sul de Santa Catarina, chegam ao fim de ano com um reconhecimento recente: em 2025, os Vales da Uva Goethe conquistaram a primeira Denominação de Origem (DO) de vinhos do Estado. A região já havia sido reconhecida, em 2012, como a primeira Indicação Geográfica catarinense.",
 "A Goethe é uma variedade branca cultivada há mais de um século no território e conhecida pelo perfil aromático, com notas frutadas e florais. Na mais recente banca de análise sensorial, realizada em dezembro, os 15 rótulos avaliados foram aprovados para receber o selo da Denominação de Origem — e os espumantes representaram a maioria das amostras, segundo a ProGoethe.",
 "Para quem vai escolher uma garrafa para a virada do ano ou para acompanhar uma refeição de verão, o rótulo traz a classificação pelo teor de açúcar. A sommelière Luiza Mazon explica que essa classificação não define, por si só, a qualidade nem o método de elaboração. O Nature é o estilo mais seco, com até 3 gramas de açúcar por litro; o Extra Brut tem mais de 3 até 8 gramas; e o Brut, mais de 8 até 15 gramas por litro. A escala segue com o Sec (mais de 15 até 20 gramas), o Demi-sec (mais de 20 até 60) e o Doce (acima de 60 gramas por litro).",
 "A percepção de doçura, porém, não depende só do número no rótulo. “O açúcar se equilibra com a acidez. Quando percebemos um espumante mais doce do que outro, não necessariamente ele tem mais açúcar. Pode ser que tenha menos acidez. É uma combinação de fatores que influencia essa percepção”, afirma Luiza. Temperatura de serviço e gás carbônico também entram nessa conta.",
 "Na mesa, o enólogo Matheus Damian, da Vinícola Damian, responsável pela elaboração do primeiro espumante de uva Goethe, cita harmonizações possíveis para a acidez característica da bebida: queijos gordurosos e de massa mole, como brie e camembert, fondue de queijo, frutos do mar como ostras, vieiras e lagostas, e preparações delicadas de carne suína acompanhadas de frutas. Para servir, a referência indicada é entre 6 °C e 8 °C.",
 "Quem quiser conhecer a produção de perto terá oportunidade em janeiro, época da colheita nos parreirais da região. De 8 a 31 de janeiro, a XIX Vindima Goethe reúne oito vinícolas em programação de enoturismo, degustações, gastronomia, música e atividades culturais. A programação completa está nos cards abaixo.",
 "Redação do Portal LivreSom, com informações de Janine Limas, da Assessoria de Comunicação da ProGoethe. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-30","hora":"13:47",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Economia · Sul de Santa Catarina · 30/12, 13:47","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Espumantes Goethe: o que o rótulo diz — e o que ele não diz — na hora de brindar",
 "subtitulo":"Primeira Denominação de Origem de vinhos de SC teve 15 rótulos aprovados em dezembro, maioria de espumantes; sommelière explica a escala de açúcar e enólogo indica harmonizações e temperatura de serviço",
 "resumo":"Espumantes Goethe e a primeira DO de vinhos de SC: 15 rótulos aprovados em dezembro, escala Nature a Doce explicada pela sommelière Luiza Mazon, harmonizações de Matheus Damian e XIX Vindima de 8 a 31 de janeiro",
 "cidade":"Sul de Santa Catarina","cidade_key":"regiao","cidades_keys":[],
 "categoria":"Economia","categoria_key":"economia",
 "imagem_credito":"Taça de espumante Goethe. Foto: ProGoethe/divulgação",
 "img_alt":"Taça de espumante Goethe em detalhe, com borbulhas subindo na bebida clara",
 "fonte_nome":"ProGoethe, Assessoria de Comunicação (Janine Limas), 30/12/2026",
 "fontes":[{"titulo":"ProGoethe — Espumantes Goethe, Denominação de Origem dos Vales da Uva Goethe e XIX Vindima de 8 a 31 de janeiro","slug_curto":"GOETHE2026-01"}],
 "corpo":corpo}
audio(art["audio"],
 "Espumantes Goethe: o que o rótulo diz, e o que ele não diz, na hora de brindar. "
 "Os Vales da Uva Goethe, no Sul de Santa Catarina, conquistaram em dois mil e vinte e cinco a primeira Denominação de Origem de vinhos do Estado. A região já era, desde dois mil e doze, a primeira Indicação Geográfica catarinense. "
 "Na banca de análise sensorial de dezembro, os quinze rótulos avaliados foram aprovados para o selo da Denominação de Origem, com os espumantes como maioria das amostras. "
 "A sommelière Luiza Mazon explica a escala de açúcar do rótulo: Nature, até três gramas por litro; Extra Brut, de três a oito; Brut, de oito a quinze; Sec, de quinze a vinte; Demi-sec, de vinte a sessenta; e Doce, acima de sessenta. Mas a percepção de doçura depende também da acidez, da temperatura e do gás carbônico. "
 "O enólogo Matheus Damian indica harmonizações com queijos de massa mole, frutos do mar e carne suína delicada, servindo entre seis e oito graus. "
 "E de oito a trinta e um de janeiro, a décima nona Vindima Goethe reúne oito vinícolas na época da colheita. "
 "Redação do Portal LivreSom, com informações da ProGoethe. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🍾 Espumantes Goethe — os números",[
 ("🏅 Denominação de Origem",["Primeira DO de vinhos de SC (2025)","Indicação Geográfica desde 2012"]),
 ("✅ Banca de dezembro",["15 rótulos aprovados para o selo","Espumantes foram a maioria"]),
 ("🌡️ Temperatura de serviço",["Entre 6 °C e 8 °C"]),
 ("🍇 XIX Vindima Goethe",["8 a 31 de janeiro","Oito vinícolas participantes"]),
])
bloco+=cards("🏷️ A escala de açúcar no rótulo (g/litro)",[
 ("Nature",["Até 3 g/l — o mais seco"]),
 ("Extra Brut",["Mais de 3 até 8 g/l"]),
 ("Brut",["Mais de 8 até 15 g/l"]),
 ("Sec · Demi-sec · Doce",["Sec: 15–20 g/l","Demi-sec: 20–60 g/l","Doce: acima de 60 g/l"]),
])
galeria='<h2 class="pl-servico-titulo">📸 Galeria</h2><div class="pl-galeria">'+''.join(
 f'<figure><img src="/images/{nome}" alt="{alt}" loading="lazy"><figcaption>{alt}. Foto: ProGoethe/divulgação</figcaption></figure>'
 for _,nome,alt in fotos[1:])+'</div>'
pagina=gp.render_artigo(art,dados)
ancora="<p>Os espumantes elaborados com a uva Goethe"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
# galeria antes do bloco Fontes / fim do corpo
if "Fontes" in pagina:
    idx=pagina.rfind("Fontes")
    # inserir antes do elemento que contem Fontes: volta ate o <h2 ou <div anterior
    ini=max(pagina.rfind("<h2",0,idx),pagina.rfind("<div",0,idx))
    pagina=pagina[:ini]+galeria+pagina[ini:]
else:
    pagina=pagina.replace("</article>",galeria+"</article>",1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "GOETHE2026-01" in pagina and "Luiza Mazon" in pagina and "Matheus Damian" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(STAGE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((STAGE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(STAGE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
assert "GOETHE2026-01" not in fl["links"], list(fl["links"])[-5:]
fl["links"]["GOETHE2026-01"]={"criado":"2026-12-30","materia":slug,
 "titulo":art["fontes"][0]["titulo"],
 "url":"https://www.vindimagoethe.com.br"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte GOETHE2026-01 registrada",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,30,13,47,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T13:47:00-03:00</news:publication_date>\n"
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
(STAGE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(STAGE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap-news manter",len(manter),"removidos",len(removidos))
