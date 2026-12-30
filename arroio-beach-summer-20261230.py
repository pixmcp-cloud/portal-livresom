#!/usr/bin/env python3
"""30/12 15:10 Maikon: 8o Beach Summer Arroio do Silva."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/beach-summer-staging"); STAGE.mkdir(exist_ok=True)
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
'.pl-servico-card{background:linear-gradient(145deg,#14532d,#166534);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(20,83,45,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#fde68a;margin-bottom:6px}'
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
slug="balneario-arroio-silva-8-beach-summer-carros-antigos-domingo-3-janeiro-praca-central"
fotos=[
 ("3e/3e79297864e3d4bf0e4544c045fc7e105b1cabd2b0d09583e3a2dbe5be337398.jpg","arroio-beach-summer-carros-antigos-20261230-limpo.webp","Encontro de carros antigos do Beach Summer na Praça Central de Balneário Arroio do Silva, com Fuscas e visitantes"),
]
for rel,nome,alt in fotos:
    im=Image.open(ML/rel).convert("RGB");print(nome,im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=86)
capa=fotos[0][1]; og="arroio-beach-summer-carros-antigos-20261230-og-limpo.jpg"
im=Image.open(ML/fotos[0][0]).convert("RGB")
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("beach summer" in d.get("titulo","").lower() for d in dados),"duplicidade beach summer"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "Balneário Arroio do Silva recebe neste domingo, 3 de janeiro, a oitava edição do Beach Summer, o Encontro de Carros Antigos. O evento será realizado na Praça Central, reunindo expositores e admiradores de veículos antigos em um dia de lazer, integração e entretenimento, informou a Prefeitura.",
 "O encontro acontece das 9h às 16h e é aberto à visitação do público, com atrações musicais ao longo do dia.",
 "Os expositores interessados em participar deverão contribuir com 1 quilo de alimento não perecível por carro, em uma ação solidária do evento.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-30","hora":"15:10",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Turismo · Balneário Arroio do Silva · 30/12, 15:10","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"8º Beach Summer: Balneário Arroio do Silva recebe encontro de carros antigos neste domingo (3)",
 "subtitulo":"Evento na Praça Central, das 9h às 16h, reúne expositores e visitantes, com atrações musicais e ação solidária de 1 kg de alimento por carro",
 "resumo":"8º Beach Summer, Encontro de Carros Antigos, neste domingo, 3 de janeiro, das 9h às 16h na Praça Central de Balneário Arroio do Silva; expositores contribuem com 1 kg de alimento não perecível por carro",
 "cidade":"Balneário Arroio do Silva","cidade_key":"arroio-do-silva","cidades_keys":["arroio-do-silva"],
 "categoria":"Turismo","categoria_key":"turismo",
 "imagem_credito":"Encontro de carros antigos do Beach Summer na Praça Central. Foto: Prefeitura de Balneário Arroio do Silva/divulgação",
 "img_alt":"Carros antigos, entre eles Fuscas amarelo e bege, expostos na Praça Central de Balneário Arroio do Silva durante o Beach Summer, com visitantes ao redor",
 "fonte_nome":"Prefeitura de Balneário Arroio do Silva, 30/12/2026",
 "fontes":[{"titulo":"Prefeitura de Balneário Arroio do Silva — 8º Beach Summer, Encontro de Carros Antigos, domingo, 3 de janeiro, na Praça Central","slug_curto":"ARROIOBEACH2026-01"}],
 "corpo":corpo}
audio(art["audio"],
 "Oitavo Beach Summer: Balneário Arroio do Silva recebe encontro de carros antigos neste domingo, três de janeiro. "
 "O evento será na Praça Central, das nove da manhã às quatro da tarde, reunindo expositores e admiradores de veículos antigos, com atrações musicais ao longo do dia e visitação aberta ao público. "
 "Os expositores contribuem com um quilo de alimento não perecível por carro, em ação solidária. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🚗 8º Beach Summer — carros antigos",[
 ("📅 Domingo, 03/01",["Encontro de Carros Antigos"]),
 ("🕘 9h às 16h",["Praça Central","Balneário Arroio do Silva"]),
 ("🎶 Atrações musicais",["Ao longo do dia"]),
 ("❤️ Ação solidária",["Expositores: 1 kg de alimento","não perecível por carro"]),
 ("👀 Visitação",["Aberta ao público"]),
])
galeria=''
pagina=gp.render_artigo(art,dados)
ancora="<p>Balneário Arroio do Silva recebe"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
if "Fontes" in pagina:
    idx=pagina.rfind("Fontes")
    ini=max(pagina.rfind("<h2",0,idx),pagina.rfind("<div",0,idx))
    pagina=pagina[:ini]+galeria+pagina[ini:]
else:
    pagina=pagina.replace("</article>",galeria+"</article>",1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "ARROIOBEACH2026-01" in pagina and "Praça Central" in pagina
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
assert "ARROIOBEACH2026-01" not in fl["links"], list(fl["links"])[-5:]
fl["links"]["ARROIOBEACH2026-01"]={"criado":"2026-12-30","materia":slug,
 "titulo":art["fontes"][0]["titulo"],
 "url":"https://www.instagram.com/prefeituradoarroio/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte ARROIOBEACH2026-01 registrada",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,30,15,10,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T15:10:00-03:00</news:publication_date>\n"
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
