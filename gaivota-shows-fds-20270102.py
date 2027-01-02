#!/usr/bin/env python3
"""02/01/2027 14:00 Maikon: shows gratuitos Gaivota fim de semana."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE=Path(__file__).resolve().parent
STAGE=Path("/tmp/gaivota-shows-fds-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="balneario-gaivota-shows-gratuitos-sabado-2-domingo-3-janeiro-vanera-vanerah-terceira-avenida"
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
for f in ["noticias.json","fontes-links.json","home-audio.json","sitemap.xml","sitemap-news.xml","feed.xml","LOG-MESTRE-PORTAL.md","LOG-REGRAS-PORTAL.md"]:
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
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:16px 0}'
'.pl-galeria figure{margin:0}.pl-galeria img{width:100%;height:auto;border-radius:14px;display:block}'
'.pl-galeria figcaption{font-size:.85rem;margin-top:6px}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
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
    assert voz in x.stdout,"voz divergente"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
ML=BASE.parent/"user/media_library/image"
fotos=[("c3/c3d7babe4e6e57f911647a6ab10c14ec72f041d9f02c17f4f083ee997731c277.jpg",
        "balneario-gaivota-verao-2-janeiro-banda-vanera-dj-carlos-becker-cartaz-20270102-limpo.webp",
        "Cartaz do Verão Balneário Gaivota anuncia Banda Vanera e DJ Carlos Becker neste sábado, 2 de janeiro, às 21h"),
       ("ac/ac7630a15327c1826ec5fcc3e82988d9823df8700fdb52e18bf19dfddfa39266.jpg",
        "balneario-gaivota-verao-3-janeiro-grupo-vanerah-dj-carlos-becker-cartaz-20270102-limpo.webp",
        "Cartaz do Verão Balneário Gaivota anuncia Grupo Vanerah e DJ Carlos Becker neste domingo, 3 de janeiro, às 21h")]
for src,nome,alt in fotos:
    im=Image.open(ML/src).convert("RGB");print("foto",src,im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=86)
capa=fotos[0][1]; og="balneario-gaivota-verao-2-janeiro-banda-vanera-dj-carlos-becker-cartaz-20270102-og-limpo.jpg"
timbra(inteiro_blur(Image.open(ML/fotos[0][0]).convert("RGB"),1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert SLUG not in {d["slug"] for d in dados}
ordem_max=max(d.get("ordem",0) for d in dados)
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
nums=[int(k.rsplit("-",1)[1]) for k in fl["links"] if k.startswith("GAIVOTA2026-")]
fonte=f"GAIVOTA2026-{(max(nums)+1 if nums else 1):02d}"
corpo=[
 "A festa não para em Balneário Gaivota. Depois da virada para 2027, o palco da Terceira Avenida, esquina com a Avenida Beira-Mar, segue com shows gratuitos neste fim de semana, com música, gastronomia local e segurança privada, informou a Prefeitura.",
 "Neste sábado, 2 de janeiro, a programação começa às 21h com a Banda Vanera e o DJ Carlos Becker, conforme o cartaz oficial do Verão Balneário Gaivota. No domingo, 3 de janeiro, também às 21h, sobem ao palco o Grupo Vanerah e o DJ Carlos Becker.",
 "A Secretaria de Turismo preparou a programação para estender o clima de festa durante todo o primeiro fim de semana do ano. Mesmo se chover, a orientação da Prefeitura é aproveitar a noite de verão na Terceira Avenida.",
 "Os shows têm entrada franca. A orientação é chamar a família e os amigos e se programar para curtir a noite na Terceira Avenida, esquina com a Avenida Beira-Mar, em Balneário Gaivota.",
 "Redação do Portal LivreSom, com informações e cartazes da Prefeitura de Balneário Gaivota."]
art={
 "slug":SLUG,"data":"2027-01-02","hora":"14:00",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Eventos · Balneário Gaivota · 02/01, 14:00","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":SLUG+".mp3",
 "titulo":"Shows gratuitos em Balneário Gaivota neste sábado (2) e domingo (3) na Terceira Avenida às 21h",
 "subtitulo":"Banda Vanera e DJ Carlos Becker no sábado; Grupo Vanerah e DJ Carlos Becker no domingo, com entrada franca e segurança privada",
 "resumo":"Balneário Gaivota segue com shows gratuitos na Terceira Avenida neste fim de semana: sábado, 2 de janeiro, Banda Vanera e DJ Carlos Becker; domingo, 3 de janeiro, Grupo Vanerah e DJ Carlos Becker, sempre às 21h",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
 "categoria":"Eventos","categoria_key":"eventos",
 "imagem_credito":"Cartaz do Verão Balneário Gaivota com Banda Vanera e DJ Carlos Becker. Imagem: Prefeitura de Balneário Gaivota/divulgação",
 "img_alt":fotos[0][2],
 "fonte_nome":"Prefeitura de Balneário Gaivota, Secretaria de Turismo, 02/01/2027",
 "fontes":[{"titulo":"Prefeitura de Balneário Gaivota — shows gratuitos sábado, 2 de janeiro, e domingo, 3 de janeiro, às 21h na Terceira Avenida","slug_curto":fonte}],
 "corpo":corpo}
audio(art["audio"],
 "Shows gratuitos em Balneário Gaivota neste sábado, dois de janeiro, e domingo, três de janeiro, na Terceira Avenida, às vinte e uma horas. "
 "Depois da virada para dois mil e vinte e sete, o palco da Terceira Avenida, esquina com a Avenida Beira-Mar, segue com música, gastronomia local e segurança privada, informou a Prefeitura. "
 "No sábado, Banda Vanera e DJ Carlos Becker. No domingo, Grupo Vanerah e DJ Carlos Becker. Os shows têm entrada franca e começam sempre às vinte e uma horas. "
 "Mesmo se chover, a orientação é aproveitar a noite de verão com a família e os amigos. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
bloco=cards("🎆 Shows gratuitos na Gaivota — serviço",[
 ("📅 Sábado, 2 de janeiro",["21h — Banda Vanera","DJ Carlos Becker","Entrada franca"]),
 ("📅 Domingo, 3 de janeiro",["21h — Grupo Vanerah","DJ Carlos Becker","Entrada franca"]),
 ("📍 Local",["Terceira Avenida","Esquina com a Avenida Beira-Mar","Balneário Gaivota"]),
 ("🛡️ Estrutura",["Segurança privada","Gastronomia local","Mesmo com chuva, a festa segue"]),
 ("🏖️ Realização",["Secretaria de Turismo","Verão Balneário Gaivota"]),
])
galeria='<div class="pl-galeria">'+''.join(
 f'<figure><img src="../images/{nome}" alt="{H.escape(alt)}" loading="lazy">'
 f'<figcaption>{H.escape(alt)}. Imagem: Prefeitura de Balneário Gaivota/divulgação</figcaption></figure>'
 for _,nome,alt in fotos[1:])+'</div>'
pagina=gp.render_artigo(art,dados)
ancora="<p>A festa não para"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
marcador="cartazes da Prefeitura de Balneário Gaivota.</p>"
assert marcador in pagina
pagina=pagina.replace(marcador,marcador+galeria,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1 and fonte in pagina and capa in pagina
(BASE/"noticias"/f"{SLUG}.html").write_text(pagina,encoding="utf-8")
print("pagina",SLUG,len(pagina),"fonte",fonte)
(STAGE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((STAGE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
print("audio dur",out.stdout.strip(),[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
ha[SLUG]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(STAGE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[SLUG],"catalogo",len(dados))
assert fonte not in fl["links"]
fl["links"][fonte]={"criado":"2027-01-02","materia":SLUG,"titulo":art["fontes"][0]["titulo"],
 "url":"https://www.instagram.com/prefeiturabalneariogaivota/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte registrada",fonte,len(fl["links"]))
agora=datetime(2027,1,2,14,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-02</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2027-01-02T14:00:00-03:00</news:publication_date>\n"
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
# Instagram carrossel + story
igdir=BASE/"instagram/gaivota-shows-fds-20270102";igdir.mkdir(parents=True,exist_ok=True)
def font(sz):
    for q in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if Path(q).exists(): return ImageFont.truetype(q,sz)
    return ImageFont.load_default()
def card_ig(src,nome,linhas):
    im=inteiro_blur(Image.open(ML/src).convert("RGB"),1080,1350);timbra(im)
    d=ImageDraw.Draw(im,"RGBA");d.rectangle([0,1010,1080,1350],fill=(0,0,0,180));d.rectangle([0,1010,1080,1022],fill=(220,30,40,255))
    for i,linha in enumerate(linhas): d.text((48,1052+i*72),linha,font=font(54),fill=(255,255,255,255))
    im.save(igdir/nome,quality=90);print("ig",nome)
card_ig(fotos[0][0],"card-01-capa-limpo.jpg",["SHOWS GRATUITOS","NA GAIVOTA SÁBADO","E DOMINGO ÀS 21H"])
card_ig(fotos[1][0],"card-02-limpo.jpg",["VANERA SÁBADO E","VANERAH DOMINGO","NA TERCEIRA AVENIDA"])
story=inteiro_blur(Image.open(ML/fotos[1][0]).convert("RGB"),1080,1920);timbra(story)
d=ImageDraw.Draw(story,"RGBA");d.rectangle([0,1450,1080,1920],fill=(0,0,0,180));d.rectangle([0,1450,1080,1462],fill=(220,30,40,255))
for i,linha in enumerate(["SHOWS GRATUITOS","NA GAIVOTA SÁBADO","E DOMINGO ÀS 21H"]):
    d.text((54,1500+i*92),linha,font=font(68),fill=(255,255,255,255))
story.save(igdir/"story-limpo.jpg",quality=90)
legenda = "\n".join([
"🎆 SHOWS GRATUITOS EM BALNEÁRIO GAIVOTA NESTE FIM DE SEMANA 🎶","",
"A festa não para! Depois da virada, o palco da Terceira Avenida segue agitado com entrada franca, gastronomia local e segurança privada. 🌊✨","",
"📅 Sábado (02/01), 21h — Banda Vanera e DJ Carlos Becker",
"📅 Domingo (03/01), 21h — Grupo Vanerah e DJ Carlos Becker",
"📍 Terceira Avenida, esquina com a Avenida Beira-Mar — Balneário Gaivota","",
"Mesmo se chover, vem curtir a noite de verão com a família e os amigos! 🙌","",
"📸 Prefeitura de Balneário Gaivota/divulgação",
"✍️ Matéria da redação do Portal LivreSom",
"Matéria completa 👇", f"https://portal.livresom.com/noticias/{SLUG}.html", "",
"@prefeiturabalneariogaivota", "",
"#BalnearioGaivota #VeraoBalnearioGaivota #ShowsGratuitos #PortalLivreSom #AMESC #SulSC",
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)",
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom", ""])
(igdir/"legenda.txt").write_text(legenda,encoding="utf-8")
print("OK gaivota shows fds")
