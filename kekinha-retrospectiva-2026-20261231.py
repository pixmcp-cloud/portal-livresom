#!/usr/bin/env python3
"""31/12 19:05 Maikon: retrospectiva Kekinha 2026 + video oficial."""
import base64, html as H, importlib.util, json, re, shutil, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE=Path(__file__).resolve().parent
VIDEO_SRC=BASE.parent/"user/media_library/video/ea/eace7aa49a328f8aa9b0d50fe7381d30b89aa1283d21ebbe396fc0e9abcd6667.mp4"
STAGE=Path("/tmp/kekinha-retrospectiva-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="balneario-gaivota-prefeito-kekinha-retrospectiva-2026-desafios-entregas-compromisso-2027"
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
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#14532d);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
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
    assert voz in x.stdout,"voz divergente"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
# frame real do video (80s, prefeito falando)
frame=STAGE/"frame80.jpg"
subprocess.run(["ffmpeg","-v","error","-y","-ss","80","-i",str(VIDEO_SRC),"-frames:v","1",str(frame)],check=True)
im=Image.open(frame).convert("RGB");print("frame",im.size)
capa="balneario-gaivota-kekinha-retrospectiva-2026-20261231-limpo.webp"
og="balneario-gaivota-kekinha-retrospectiva-2026-20261231-og-limpo.jpg"
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=86)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
# video do Portal (copia) + Reel 1080x1920 com logo
video_nome="balneario-gaivota-kekinha-retrospectiva-2026-20261231.mp4"
shutil.copyfile(VIDEO_SRC,BASE/"videos"/video_nome)
igdir=BASE/"instagram/kekinha-retrospectiva-20261231";igdir.mkdir(parents=True,exist_ok=True)
reel=igdir/"reel-kekinha-retrospectiva-limpo.mp4"
logo_path=BASE/"images/logo-portal-branco.png"
# upscale 432x768 ->1080x1920, logo topo com fundo escuro semitransparente via drawbox+overlay
if not reel.exists():
 subprocess.run(["ffmpeg","-v","error","-y","-i",str(VIDEO_SRC),"-i",str(logo_path),
  "-filter_complex","[0:v]scale=1080:1920:flags=lanczos,drawbox=x=24:y=24:w=360:h=110:color=black@0.55:t=fill[bg];[1:v]scale=320:-1[lg];[bg][lg]overlay=44:40[v]",
  "-map","[v]","-map","0:a","-c:v","libx264","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",str(reel)],check=True)
# capa Reel fiel: frame + titulo + logo
cover=inteiro_blur(im,1080,1920)
d=ImageDraw.Draw(cover,"RGBA")
d.rectangle([0,1420,1080,1920],fill=(0,0,0,175))
d.rectangle([0,1420,1080,1432],fill=(220,30,40,255))
def font(sz):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if Path(p).exists(): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
timbra(cover)
d=ImageDraw.Draw(cover,"RGBA")
for i,linha in enumerate(["KEKINHA FAZ","RETROSPECTIVA","DE 2026","E PROJETA 2027"]):
    d.text((54,1470+i*96),linha,font=font(72),fill=(255,255,255,255))
cover.save(igdir/"capa-reel-limpo.jpg",quality=90)
# story com link (arte)
story=cover.copy(); story.save(igdir/"story-limpo.jpg",quality=90)
print("reel",reel.stat().st_size)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert SLUG not in {d["slug"] for d in dados}
assert not any("retrospectiva" in d.get("titulo","").lower() and "kekinha" in d.get("titulo","").lower() for d in dados)
ordem_max=max(d.get("ordem",0) for d in dados)
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
nums=[int(k.rsplit("-",1)[1]) for k in fl["links"] if k.startswith("GAIVOTA2026-")]
fonte=f"GAIVOTA2026-{(max(nums)+1 if nums else 1):02d}"
corpo=[
 "O prefeito Kekinha fez, nesta quinta-feira (31), uma breve retrospectiva de 2026 em Balneário Gaivota. Em vídeo gravado enquanto percorria a orla, ele definiu o ano como de desafios, superação e entregas, e afirmou que o compromisso de trabalho continua firme para 2027, com dois anos ainda de mandato, informou a Prefeitura.",
 "Perguntado sobre como foi 2026, Kekinha agradeceu a Deus e reconheceu um ano difícil, com muitas dificuldades e imprevistos. Segundo ele, mesmo assim a equipe conseguiu chegar ao fim do ano e fazer algo diferente na Gaivota. Como resultado, citou as passarelas enfeitadas, a cidade limpa e segura e moradores e turistas aproveitando o calçadão da orla. O prefeito afirmou estar muito feliz por estar à frente do município, no sexto ano como prefeito, e disse que pretende fazer muito mais.",
 "Perguntado sobre o que Balneário Gaivota pode esperar em 2027, Kekinha respondeu que será o mesmo ritmo desde o primeiro ano de mandato: pé no acelerador, trabalhando para melhorar a vida dos gaivotenses que moram na cidade e dos que querem fazer seus investimentos. Ele afirmou que, com dois anos ainda de mandato, ele e a equipe vão trabalhar muito para desenvolver ainda mais o município.",
 "Ao fechar a mensagem, o prefeito desejou um 2027 com muita saúde, paz e prosperidade, disse ter certeza de que será um ano maravilhoso para cada morador e se despediu com um forte abraço e um pedido de bênção.",
 "Redação do Portal LivreSom, com informações e vídeo da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]
art={
 "slug":SLUG,"data":"2026-12-31","hora":"19:05",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Política · Balneário Gaivota · 31/12, 19:05","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":SLUG+".mp3",
 "titulo":"Prefeito Kekinha faz retrospectiva de 2026 e projeta 2027 em Balneário Gaivota",
 "subtitulo":"Em vídeo pela orla, prefeito fala de ano difícil, passarelas enfeitadas, cidade limpa e segura e promete pé no acelerador nos dois anos restantes de mandato",
 "resumo":"Kekinha faz retrospectiva de 2026 em Balneário Gaivota: desafios, superação e entregas, passarelas enfeitadas e calçadão movimentado; para 2027, promete pé no acelerador e deseja saúde, paz e prosperidade",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
 "categoria":"Política","categoria_key":"politica",
 "imagem_credito":"Prefeito Kekinha em vídeo gravado percorrendo a orla de Balneário Gaivota. Imagem: Prefeitura de Balneário Gaivota/divulgação",
 "img_alt":"Prefeito Kekinha de camisa branca dirigindo e falando, em frame do vídeo oficial da retrospectiva de 2026",
 "fonte_nome":"Prefeitura de Balneário Gaivota, 31/12/2026",
 "fontes":[{"titulo":"Prefeitura de Balneário Gaivota — prefeito Kekinha faz retrospectiva de 2026 e projeta 2027 em vídeo pela orla","slug_curto":fonte}],
 "corpo":corpo}
audio(art["audio"],
 "Prefeito Kekinha faz retrospectiva de dois mil e vinte e seis e projeta dois mil e vinte e sete em Balneário Gaivota. "
 "Em vídeo gravado percorrendo a orla, ele definiu o ano como de desafios, superação e entregas. Disse que foi um ano difícil, com imprevistos, mas que a equipe conseguiu fazer algo diferente na Gaivota, citando as passarelas enfeitadas, a cidade limpa e segura e moradores e turistas aproveitando o calçadão. "
 "No sexto ano como prefeito, afirmou estar muito feliz à frente do município. Para dois mil e vinte e sete, prometeu pé no acelerador, como desde o primeiro ano de mandato, para melhorar a vida dos gaivotenses e de quem quer investir, nos dois anos restantes de mandato. "
 "Ao fechar, desejou saúde, paz e prosperidade e um ano maravilhoso para cada morador. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k")
dados.insert(1,art)
bloco=cards("🌊 Retrospectiva 2026 do prefeito Kekinha",[
 ("📅 2026",["Desafios, superação e entregas","Ano difícil, com imprevistos"]),
 ("🏖️ Na orla",["Passarelas enfeitadas","Cidade limpa e segura","Moradores e turistas no calçadão"]),
 ("👤 Sexto ano",["Kekinha à frente do município","Pretende fazer muito mais"]),
 ("🚀 2027",["Pé no acelerador","Dois anos ainda de mandato","Desenvolver ainda mais a Gaivota"]),
 ("🙏 Mensagem",["Saúde, paz e prosperidade","Forte abraço e bênção"]),
])
video_html=(f'<figure style="margin:16px auto;max-width:420px"><video controls playsinline preload="metadata" '
 f'poster="/images/{capa}" style="width:100%;aspect-ratio:9/16;border-radius:16px;background:#000">'
 f'<source src="/videos/{video_nome}" type="video/mp4"></video>'
 f'<figcaption>Prefeito Kekinha responde como foi 2026 e o que Balneário Gaivota pode esperar em 2027. Vídeo: Prefeitura de Balneário Gaivota/divulgação</figcaption></figure>')
pagina=gp.render_artigo(art,dados)
ancora="<p>O prefeito Kekinha fez"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
# inserir video apos primeiro paragrafo do corpo
marcador="informou a Prefeitura.</p>"
assert marcador in pagina
pagina=pagina.replace(marcador,marcador+video_html,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert fonte in pagina and video_nome in pagina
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
fl["links"][fonte]={"criado":"2026-12-31","materia":SLUG,"titulo":art["fontes"][0]["titulo"],
 "url":"https://www.instagram.com/prefeiturabalneariogaivota/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte registrada",fonte,len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,31,19,5,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-31</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-31T19:05:00-03:00</news:publication_date>\n"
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
# gate audio reel inicio/meio/fim
for t in (2,50,100):
    v=subprocess.run(["ffmpeg","-ss",str(t),"-t","3","-i",str(reel),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    print("reel gate",t,[l.strip() for l in v.splitlines() if "mean_volume" in l or "max_volume" in l])
legenda=("🌊 KEKINHA FAZ RETROSPECTIVA DE 2026 E PROJETA 2027\n\n"
"Em vídeo pela orla de Balneário Gaivota, o prefeito Kekinha definiu 2026 como ano de desafios, superação e entregas: passarelas enfeitadas, cidade limpa e segura e moradores e turistas aproveitando o calçadão.\n\n"
"Para 2027, a promessa é pé no acelerador nos dois anos restantes de mandato, trabalhando para melhorar a vida dos gaivotenses e de quem quer investir na cidade. 🙏 Saúde, paz e prosperidade!\n\n"
"Matéria completa no Portal LivreSom — link na bio.\n\n"
"@prefeito_kekinha @prefeiturabalneariogaivota\n"
"#BalneárioGaivota #Retrospectiva2026 #2027 #GestãoMunicipal #PortalLivreSom #AMESC\n")
(igdir/"legenda.txt").write_text(legenda,encoding="utf-8")
print("legenda ok")
