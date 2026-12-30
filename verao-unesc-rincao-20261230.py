#!/usr/bin/env python3
"""30/12 11:22 Maikon: Verao Unesc 2027 Balneario Rincao (Agecom)."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/verao-unesc-rincao-staging"); STAGE.mkdir(exist_ok=True)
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
for f in ["noticias.json","fontes-links.json","home-audio.json","sitemap.xml","sitemap-news.xml"]:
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
'.pl-servico-card{background:linear-gradient(145deg,#14532d,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(20,83,45,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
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
    print("tts",nome,x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
slug="balneario-rincao-verao-unesc-2027-esporte-lazer-2-31-janeiro"
capa="balneario-rincao-verao-unesc-aula-ritmos-20261230-limpo.webp"
og="balneario-rincao-verao-unesc-aula-ritmos-20261230-og-limpo.jpg"
im=Image.open(ML/"63/63844d79235df93cf0349b62effb3b648a216c8c4ddf9f72838a0b95fe67dc74.jpg").convert("RGB")
print("capa src",im.size)
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=86)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("Verão Unesc 2027" in json.dumps(d,ensure_ascii=False) for d in dados),"duplicidade"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "Mais uma vez, o verão em Balneário Rincão terá programação especial com a presença da Unesc. De 2 a 31 de janeiro, sempre aos sábados e domingos, o Verão Unesc 2027 oferecerá atividades esportivas, recreativas e de promoção da saúde, com opções para crianças, jovens, adultos e terceira idade.",
 "A iniciativa, que integra o projeto de Extensão da Universidade, busca aproximar a Unesc da comunidade e dos veranistas durante a temporada, com espaços destinados à prática de exercícios, diversão e convivência. A programação inclui aulas de ritmos, treinamento funcional, quadras de vôlei de areia, beach tennis e futebol de areia, além de desafios esportivos, brincadeiras e atividades para o público infantil.",
 "“O Verão Unesc representa a presença da Universidade junto à comunidade, em um ambiente de convivência, alegria e cuidado com as pessoas. Queremos proporcionar experiências que incentivem o movimento, a saúde e o bem-estar, com atividades acessíveis a diferentes faixas etárias. A Instituição também cumpre o papel de estar presente nos espaços de lazer e contribuir para que o verão seja uma oportunidade de integração e qualidade de vida”, ressalta a reitora em exercício da Unesc, Gisele Silveira Coelho Lopes.",
 "Entre as atrações permanentes estão aulas de ritmos, das 10h às 11h, treinamento funcional, brinquedos infláveis, camas elásticas, oficinas de confecção de brinquedos, Área Kids e espaços de brincadeiras. As quadras esportivas também estarão disponíveis para a prática de vôlei de areia, beach tennis e futebol de areia.",
 "“Promover atividades esportivas e recreativas também significa investir em educação, saúde e cidadania. O Verão Unesc oferece oportunidades de aprendizado, convivência e desenvolvimento por meio do esporte e da brincadeira. É uma ação que aproxima a Universidade das famílias, valoriza os espaços públicos e reforça o compromisso institucional com o desenvolvimento humano e regional”, afirma a secretária de Estado da Educação e reitora licenciada da Unesc, Luciane Bisognin Ceretta.",
 "Além das ações na orla, a Universidade leva o Container Verão Unesc para Balneário Rincão, com atividades como a Biblioteca de Verão, jogos de tabuleiro e auriculoterapia, entre outras. A estrutura estará aberta das 16h às 22h, no Container Food Park, no Centro do município. As informações e a programação completa estão disponíveis no site da Unesc, no endereço unesc.net/verao-unesc. A programação completa está nos cards abaixo.",
 "Redação do Portal LivreSom, com informações da Agência de Comunicação da Unesc (Agecom). Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-30","hora":"11:22",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Turismo · Balneário Rincão · 30/12, 11:22","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Verão Unesc 2027 leva esporte, lazer e diversão ao Balneário Rincão",
 "subtitulo":"De 2 a 31 de janeiro, aos sábados e domingos: aulas de ritmos das 10h às 11h, quadras de areia, Área Kids e Container Verão Unesc das 16h às 22h no Centro",
 "resumo":"Verão Unesc 2027 no Balneário Rincão, de 2 a 31 de janeiro aos sábados e domingos: ritmos 10h–11h, funcional, vôlei de areia, beach tennis, futebol de areia, Área Kids e container 16h–22h",
 "cidade":"Balneário Rincão","cidade_key":"criciuma","cidades_keys":["criciuma"],
 "categoria":"Turismo","categoria_key":"turismo",
 "imagem_credito":"Aula de ritmos do Verão Unesc na orla de Balneário Rincão. Foto: Unesc/Agecom/divulgação",
 "img_alt":"Participantes acompanham aula de ritmos em tenda do Verão Unesc na areia de Balneário Rincão, com painel verde da Unesc e da Prefeitura ao fundo",
 "fonte_nome":"Agência de Comunicação da Unesc (Agecom), 30/12/2026",
 "fontes":[{"titulo":"Unesc/Agecom — Verão Unesc 2027 leva esporte, lazer e diversão ao Balneário Rincão, de 2 a 31 de janeiro aos sábados e domingos","slug_curto":"UNESC2026-01"}],
 "corpo":corpo}
audio(art["audio"],
 "Verão Unesc dois mil e vinte e sete leva esporte, lazer e diversão ao Balneário Rincão. "
 "De dois a trinta e um de janeiro, sempre aos sábados e domingos, a programação oferece atividades esportivas, recreativas e de promoção da saúde para crianças, jovens, adultos e terceira idade. "
 "Na orla, tem aulas de ritmos das dez às onze da manhã, treinamento funcional, brinquedos infláveis, camas elásticas, oficinas de confecção de brinquedos, Área Kids e quadras de vôlei de areia, beach tennis e futebol de areia. "
 "A reitora em exercício da Unesc, Gisele Silveira Coelho Lopes, ressalta que o Verão Unesc representa a presença da Universidade junto à comunidade, com convivência, alegria e cuidado com as pessoas. "
 "Além da orla, o Container Verão Unesc funciona das dezesseis às vinte e duas horas, no Container Food Park, no Centro, com Biblioteca de Verão, jogos de tabuleiro e auriculoterapia. "
 "A programação completa está no site da Unesc. "
 "Redação do Portal LivreSom, com informações da Agência de Comunicação da Unesc, a Agecom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🏖️ Verão Unesc 2027 — Balneário Rincão",[
 ("📅 2 a 31 de janeiro",["Sempre aos sábados e domingos","Crianças, jovens, adultos e terceira idade"]),
 ("💃 Ritmos 10h–11h",["Aulas de ritmos na orla","Treinamento funcional"]),
 ("🏐 Quadras de areia",["Vôlei de areia","Beach tennis","Futebol de areia"]),
 ("🧒 Área Kids",["Brinquedos infláveis e camas elásticas","Oficinas de confecção de brinquedos","Espaços de brincadeiras"]),
 ("📦 Container 16h–22h",["Container Food Park, no Centro","Biblioteca de Verão · jogos de tabuleiro","Auriculoterapia"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>Mais uma vez, o verão em Balneário Rincão"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "UNESC2026-01" in pagina and "Gisele Silveira Coelho Lopes" in pagina and "Luciane Bisognin Ceretta" in pagina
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
assert "UNESC2026-01" not in fl["links"], list(fl["links"])[-5:]
fl["links"]["UNESC2026-01"]={"criado":"2026-12-30","materia":slug,
 "titulo":art["fontes"][0]["titulo"],
 "url":"https://www.unesc.net/noticias/categoria/geral/verao-unesc-2027-leva-esporte-lazer-e-diversao-ao-balneario-rincao"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte UNESC2026-01 registrada",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,30,11,22,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T11:22:00-03:00</news:publication_date>\n"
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
