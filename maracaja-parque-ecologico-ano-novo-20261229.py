#!/usr/bin/env python3
"""29/12 17:15 Maikon: Parque Ecologico de Maracaja Ano-Novo."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/maracaja-parque-staging"); STAGE.mkdir(exist_ok=True)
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
'.pl-servico-card{background:linear-gradient(145deg,#065f46,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(6,95,70,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{margin:18px 0}.pl-galeria img{width:100%;border-radius:16px}.pl-galeria figcaption{font-size:.9rem;opacity:.8;margin-top:6px}'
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
slug="maracaja-parque-ecologico-fecha-ano-novo-reabre-sabado-2-janeiro"
capa="maracaja-parque-ecologico-aerea-20261229-limpo.webp"
og="maracaja-parque-ecologico-aerea-20261229-og-limpo.jpg"
fotos={
 "tucano":("c3/c33d2f9c04d93d12ba1adf229c6644aca324cebb644006fa5776f1bf3d8131d3.jpg","Tucano no Parque Ecológico de Maracajá"),
 "torre":("df/dff8d0536e29ecf2fdcdde2dd0a3a5ac864e5ec180f27ce7db7aaa5010a06e04.jpg","Torre de observação do Parque Ecológico de Maracajá"),
 "macacos":("8a/8add9d4d411d2367f3b6dbc49ab59d47bd15e6f073738dcc6e6fb922229f9271.jpg","Macacos no Parque Ecológico de Maracajá"),
 "arara":("ac/ac681dcdbebe4ac4fb1a55a71c01a8f73f5d3edec92b08316be06b45c4f03de9.jpg","Araras no Parque Ecológico de Maracajá"),
 "ponte":("91/91020a18c2ca66df9577b7e152c441a351fe899437cb84300fabf5ce5be787b1.jpg","Ponte sobre o lago do Parque Ecológico de Maracajá"),
 "filhote":("94/94abfa06f85001f1c0fd7f87d6e6fc8dca6f2f4728821472fe91ce7a4fc78bc5.jpg","Filhote de macaco no Parque Ecológico de Maracajá"),
}
aerea=Image.open(ML/"7f/7f26cf48f352d6d73b71df314b6413ed2a1bf3ff73da404e9b5293abb04edcc6.jpg").convert("RGB")
print("aerea",aerea.size)
timbra(inteiro_blur(aerea,1200,800)).save(BASE/"images"/capa,quality=86)
timbra(inteiro_blur(aerea,1200,630)).save(BASE/"images"/og,quality=88)
gal=[]
for nome,(rel,alt) in fotos.items():
    im=Image.open(ML/rel).convert("RGB")
    if nome=="ponte":  # remove marca Ativar Windows canto inferior direito
        im=im.crop((0,0,im.width,int(im.height*0.88)))
    arq=f"maracaja-parque-ecologico-{nome}-20261229-limpo.webp"
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/arq,quality=86)
    gal.append((arq,alt));print("galeria",arq,im.size)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("Parque Ecológico de Maracajá estará fechado" in json.dumps(d,ensure_ascii=False) for d in dados),"duplicidade"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "O Parque Ecológico de Maracajá estará fechado ao público nos dias 31 de dezembro e 1º de janeiro, em razão das celebrações de Ano-Novo. O atendimento será retomado normalmente no sábado, 2 de janeiro, com funcionamento também no domingo, 3 de janeiro, das 9h às 17h.",
 "Localizado em uma ampla área verde, o Parque Ecológico é uma das opções de lazer e turismo do Extremo Sul catarinense, oferecendo aos moradores e visitantes a oportunidade de desfrutar de momentos de descanso, diversão e contato com a natureza.",
 "Entre os atrativos estão as trilhas ecológicas, que permitem observar a fauna e a flora local, incluindo a presença de macacos. O espaço também conta com quiosques, mesas e churrasqueiras, além de parque infantil equipado com balanços, cama elástica, gangorra e escorregadores, oferecendo opções de entretenimento para diferentes idades.",
 "Para o secretário de Meio Ambiente e Turismo de Maracajá, Edinei Pedro Rocha, o parque também tem um papel importante na aproximação das pessoas com o meio ambiente e na divulgação dos atrativos naturais da região. “Além de ser um espaço de lazer, o parque permite que as pessoas tenham contato direto com a natureza e conheçam um pouco mais da fauna e da flora da nossa região. Queremos que esse ambiente continue sendo valorizado e visitado tanto pela população local quanto por turistas de outras cidades”, destaca.",
 "O prefeito Aníbal Brambila ressalta a importância do espaço para o desenvolvimento do município e para a atração de visitantes. “Investir na valorização dos nossos espaços naturais também é uma forma de incentivar o turismo e movimentar a economia do município. O Parque Ecológico é um patrimônio de Maracajá e queremos que cada vez mais pessoas conheçam esse espaço e aproveitem tudo o que ele oferece”, afirma.",
 "Com opções que incluem caminhadas, piqueniques e atividades ao ar livre, o Parque Ecológico integra as alternativas de lazer e turismo de Maracajá, incentivando a valorização do patrimônio natural do município.",
 "Após o feriado, o Parque Ecológico mantém seu horário habitual de funcionamento, de terça-feira a domingo, das 9h às 17h. O ingresso custa R$ 25 por pessoa. Moradores de Maracajá pagam R$ 12, mediante apresentação de comprovante de residência ou título de eleitor. Crianças de até 5 anos têm entrada gratuita.",
 "Para maior comodidade dos visitantes, são aceitos pagamentos em dinheiro, Pix e cartões de débito e crédito. As transações realizadas com cartões estão sujeitas a acréscimos.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Maracajá. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-29","hora":"17:15",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Turismo · Maracajá · 29/12, 17:15","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Parque Ecológico de Maracajá fecha no Ano-Novo e reabre no sábado, 2 de janeiro",
 "subtitulo":"Fechado em 31 de dezembro e 1º de janeiro, parque volta a funcionar sábado e domingo, das 9h às 17h, com trilhas, macacos, quiosques e parque infantil",
 "resumo":"Parque Ecológico de Maracajá fecha em 31 de dezembro e 1º de janeiro pelo Ano-Novo e reabre sábado, 2 de janeiro, e domingo, 3, das 9h às 17h. Ingresso R$ 25, moradores R$ 12, até 5 anos grátis",
 "cidade":"Maracajá","cidade_key":"maracaja","cidades_keys":["maracaja"],
 "categoria":"Turismo","categoria_key":"turismo",
 "imagem_credito":"Vista aérea do Parque Ecológico de Maracajá. Foto: Prefeitura de Maracajá/divulgação",
 "img_alt":"Vista aérea do Parque Ecológico de Maracajá, com mata, gramados, quiosques e torre de observação",
 "fonte_nome":"Prefeitura de Maracajá, 29/12/2026",
 "fontes":[{"titulo":"Prefeitura de Maracajá — Parque Ecológico fecha em 31 de dezembro e 1º de janeiro pelo Ano-Novo e reabre sábado, 2 de janeiro, das 9h às 17h","slug_curto":"MARACAJA2026-03"}],
 "corpo":corpo}
audio(art["audio"],
 "Parque Ecológico de Maracajá fecha no Ano-Novo e reabre no sábado, dois de janeiro. "
 "O parque estará fechado ao público nos dias trinta e um de dezembro e primeiro de janeiro, pelas celebrações de Ano-Novo. "
 "O atendimento volta no sábado, dois de janeiro, e também no domingo, três de janeiro, das nove da manhã às cinco da tarde. "
 "Entre os atrativos estão trilhas ecológicas com observação da fauna e da flora, incluindo macacos, além de quiosques, mesas, churrasqueiras e parque infantil. "
 "O secretário de Meio Ambiente e Turismo, Edinei Pedro Rocha, destaca o contato direto com a natureza. "
 "O prefeito Aníbal Brambila afirma que valorizar os espaços naturais incentiva o turismo e movimenta a economia do município. "
 "O horário habitual é de terça a domingo, das nove às dezessete horas. "
 "O ingresso custa vinte e cinco reais por pessoa. Moradores de Maracajá pagam doze reais, com comprovante de residência ou título de eleitor. Crianças de até cinco anos entram de graça. "
 "São aceitos dinheiro, Pix e cartões de débito e crédito, com acréscimo nas transações com cartão. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Maracajá. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🌳 Parque Ecológico de Maracajá — Ano-Novo",[
 ("🚫 Fechado",["31 de dezembro","1º de janeiro"]),
 ("✅ Reabre",["Sábado, 2 de janeiro","Domingo, 3 de janeiro","Das 9h às 17h"]),
 ("🎟️ Ingressos",["R$ 25 por pessoa","Moradores: R$ 12 (comprovante ou título)","Até 5 anos: grátis"]),
 ("💳 Pagamento",["Dinheiro e Pix","Cartões de débito e crédito","(acréscimo no cartão)"]),
])
galeria="".join(f'<figure class="pl-galeria"><img src="/images/{a}" alt="{alt}" loading="lazy">'
 f'<figcaption>{alt}. Foto: Prefeitura de Maracajá/divulgação</figcaption></figure>' for a,alt in gal)
pagina=gp.render_artigo(art,dados)
ancora="<p>O Parque Ecológico de Maracajá estará fechado"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
fecho="<p>Redação do Portal LivreSom"
assert fecho in pagina
pagina=pagina.replace(fecho,galeria+fecho,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz","Ativar o Windows"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "MARACAJA2026-03" in pagina and "Aníbal Brambila" in pagina and "Edinei Pedro Rocha" in pagina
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
assert "MARACAJA2026-03" not in fl["links"], list(fl["links"])[-5:]
fl["links"]["MARACAJA2026-03"]={"criado":"2026-12-29","materia":slug,
 "titulo":art["fontes"][0]["titulo"],"url":"https://www.instagram.com/prefeiturademaracaja/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte MARACAJA2026-03 registrada",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,29,17,15,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-29T17:15:00-03:00</news:publication_date>\n"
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
