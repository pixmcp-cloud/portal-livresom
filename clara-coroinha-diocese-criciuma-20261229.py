#!/usr/bin/env python3
"""29/12 17:15 Maikon: Turvo convenio entidades 2027."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/clara-staging"); STAGE.mkdir(exist_ok=True)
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
slug="forquilhinha-clara-5-anos-deficiencia-visual-coroinha-diocese-criciuma-campanha-fraternidade-2027"
capa="clara-coroinha-forquilhinha-20261229-limpo.webp"
og="clara-coroinha-forquilhinha-20261229-og-limpo.jpg"
foto=Image.open("/tmp/clara/foto.jpg").convert("RGB");print("foto",foto.size)
timbra(inteiro_blur(foto,1200,800)).save(BASE/"images"/capa,quality=88)
timbra(inteiro_blur(foto,1200,630)).save(BASE/"images"/og,quality=90)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("Clara Rodrigues Monsani" in json.dumps(d,ensure_ascii=False) for d in dados),"duplicidade"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "Clara Rodrigues Monsani, de cinco anos, participou da formação de coroinhas da Paróquia Nossa Senhora da Saúde, em Forquilhinha, e foi enviada para o serviço do altar no dia 27 de dezembro, junto de outras 25 crianças. Com deficiência visual, a menina viveu cada etapa da formação ao lado dos colegas, com as adaptações feitas pelas formadoras Eliane e Daiana.",
 "É a primeira criança com deficiência visual a fazer a formação para servir ao altar na Diocese de Criciúma. Um levantamento está sendo feito para confirmar se Clara também é a primeira em todo o Estado de Santa Catarina.",
 "O desejo de Clara de participar da vida da Igreja e servir a Deus foi acolhido pela comunidade. Com dedicação e autonomia, ela acompanhou a formação, demonstrando que as diferenças não devem ser motivo de exclusão, mas um convite à construção de ambientes mais acolhedores e acessíveis.",
 "Para a formadora Eliane, acompanhar Clara foi uma experiência de aprendizado e alegria. “Quando eu soube que a Clara estaria com a gente, foi um misto de medo, mas, ao mesmo tempo, de emoção e privilégio. Ela é muito dedicada e tem muita autonomia. No começo, fiquei com medo por não ter experiência para ensinar e de como faria, mas, ao longo da formação, vi que era só fazer as adaptações que ela foi pegando o jeito e foi bem tranquilo. Fico muito feliz em poder proporcionar essa formação para ela”, relata.",
 "O administrador paroquial, padre Rafael Chaves Lima, destaca a importância de incentivar a participação das crianças na vida da Igreja. Para ele, cada uma tem sua história, seus dons e sua maneira de contribuir com a comunidade, e a proximidade com Jesus e o compromisso de servir são valores cultivados desde cedo.",
 "A história de Clara expressa o chamado da Campanha da Fraternidade 2027, que terá como tema “Fraternidade e o Cuidado das Crianças” e como lema “Quem recebe uma criança em meu nome, a mim recebe” (Mt 18,5). A proposta convida a Igreja e toda a sociedade a reconhecerem a responsabilidade compartilhada na proteção, no acolhimento e na promoção da dignidade das crianças.",
 "Cuidar, nesse sentido, é também escutar, respeitar, valorizar e assegurar que nenhuma criança seja privada de oportunidades por suas particularidades. Ao lado dos outros novos coroinhas, Clara inicia uma nova etapa de sua caminhada na Igreja.",
 "Redação do Portal LivreSom, com informações da Diocese de Criciúma. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-29","hora":"21:55",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Comunidade · Forquilhinha · 29/12, 21:55","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Clara, de 5 anos e com deficiência visual, é enviada para servir ao altar em Forquilhinha",
 "subtitulo":"Primeira criança com deficiência visual na formação de coroinhas da Diocese de Criciúma, história de Clara expressa o chamado da Campanha da Fraternidade 2027; levantamento apura se é a primeira do Estado",
 "resumo":"Clara Rodrigues Monsani, 5 anos, com deficiência visual, fez formação de coroinhas em Forquilhinha e foi enviada ao serviço do altar em 27 de dezembro com outras 25 crianças",
 "cidade":"Forquilhinha","cidade_key":"criciuma","cidades_keys":["criciuma"],
 "categoria":"Comunidade","categoria_key":"comunidade",
 "imagem_credito":"Clara Rodrigues Monsani, de cinco anos, de túnica de coroinha. Foto: Diocese de Criciúma/divulgação",
 "img_alt":"Clara, menina de cinco anos com deficiência visual, sorrindo de túnica branca e vermelha de coroinha, com as mãos juntas",
 "fonte_nome":"Diocese de Criciúma, 29/12/2026",
 "fontes":[{"titulo":"Diocese de Criciúma — Acolher, incluir e cuidar: história de Clara expressa o chamado da Campanha da Fraternidade 2027, 29/12/2026","slug_curto":"DIOCESE2026-01"}],
 "corpo":corpo}
audio(art["audio"],
 "Clara, de cinco anos e com deficiência visual, é enviada para servir ao altar em Forquilhinha. "
 "Clara Rodrigues Monsani participou da formação de coroinhas da Paróquia Nossa Senhora da Saúde e foi enviada para o serviço do altar no dia vinte e sete de dezembro, junto de outras vinte e cinco crianças. "
 "É a primeira criança com deficiência visual a fazer a formação para servir ao altar na Diocese de Criciúma. Um levantamento está sendo feito para confirmar se ela também é a primeira em todo o Estado de Santa Catarina. "
 "As formadoras Eliane e Daiana fizeram as adaptações necessárias para Clara acompanhar a formação ao lado dos colegas, com dedicação e autonomia. "
 "A história expressa o chamado da Campanha da Fraternidade dois mil e vinte e sete, com o tema Fraternidade e o Cuidado das Crianças e o lema: Quem recebe uma criança em meu nome, a mim recebe. "
 "Redação do Portal LivreSom, com informações da Diocese de Criciúma. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🕊️ Clara no serviço do altar",[
 ("👧 Clara, 5 anos",["Deficiência visual","Formação de coroinhas","Paróquia Nossa Senhora da Saúde, Forquilhinha"]),
 ("⛪ 27 de dezembro",["Enviada ao serviço do altar","Junto de outras 25 crianças"]),
 ("⭐ Primeira na Diocese",["Primeira criança com deficiência visual na formação","Levantamento apura se é a primeira do Estado"]),
 ("❤️ Fraternidade 2027",["Tema: Fraternidade e o Cuidado das Crianças","Lema: “Quem recebe uma criança em meu nome, a mim recebe”"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>Clara Rodrigues Monsani"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "DIOCESE2026-01" in pagina and "Clara Rodrigues Monsani" in pagina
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
assert "DIOCESE2026-01" not in fl["links"]
fl["links"]["DIOCESE2026-01"]={"criado":"2026-12-29","materia":slug,
 "titulo":art["fontes"][0]["titulo"],"url":"https://www.diocesecriciuma.com.br/noticias/acolher-incluir-e-cuidar-historia-de-clara-expressa-o-chamado-da-campanha-da-fraternidade-2027-2026-12-29-10-17-36"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte DIOCESE2026-01",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,29,21,55,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-29T21:55:00-03:00</news:publication_date>\n"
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
