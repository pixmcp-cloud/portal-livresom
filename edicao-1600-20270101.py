#!/usr/bin/env python3
"""Edicao 16h 01/01/2027: item 1105 do coletor - II Torneio de Arremesso de Tarrafa, Arroio do Silva."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE=Path(__file__).resolve().parent
STAGE=Path("/tmp/edicao-1600-20270101-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="balneario-arroio-silva-ii-torneio-arremesso-tarrafa-31-janeiro-inscricoes-abertas"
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
SRC=BASE/"instagram/edicao-1600-20270101/media-generation-foto-jornal-stica-realista-hor-0-12272555-137f-441c-8420-501aad51e3d6.webp"
capa="balneario-arroio-silva-torneio-arremesso-tarrafa-20270101-limpo.webp"
og="balneario-arroio-silva-torneio-arremesso-tarrafa-20270101-og-limpo.jpg"
im=Image.open(SRC).convert("RGB");print("foto",im.size)
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=82)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=86)
print("capa bytes",(BASE/"images"/capa).stat().st_size)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert SLUG not in {d["slug"] for d in dados}
assert not any("tarrafa" in (d.get("titulo","")+d["slug"]).lower() for d in dados)
ordem_max=max(d.get("ordem",0) for d in dados)
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
nums=[int(k.rsplit("-",1)[1]) for k in fl["links"] if k.startswith("ARROIO2026-")]
fonte=f"ARROIO2026-{(max(nums)+1 if nums else 1):02d}"
corpo=[
 "Estão abertas as inscrições para o II Torneio de Arremesso de Tarrafa de Balneário Arroio do Silva, anunciou a Prefeitura nesta sexta-feira, 1º de janeiro. A competição integra a programação de verão do município e valoriza a tradição da pesca na região.",
 "O torneio será realizado no domingo, 31 de janeiro, às 9h, na Orla Central, conforme o calendário oficial de verão 2026/2027 da Prefeitura. No mesmo dia, a programação prevê ainda a Festa em Honra a Nossa Senhora dos Navegantes, às 10h.",
 "Quem quiser participar já pode se inscrever. Mais informações pelo telefone (48) 99637-0097, e o regulamento está disponível no site da Prefeitura de Balneário Arroio do Silva.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva."]
art={
 "slug":SLUG,"data":"2027-01-01","hora":"16:00",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Esporte · Balneário Arroio do Silva · 01/01, 16:00","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":SLUG+".mp3",
 "titulo":"Balneário Arroio do Silva: II Torneio de Arremesso de Tarrafa dia 31 de janeiro, inscrições abertas",
 "subtitulo":"Competição da programação de verão será às 9h na Orla Central; informações pelo telefone (48) 99637-0097",
 "resumo":"Inscrições abertas para o II Torneio de Arremesso de Tarrafa de Balneário Arroio do Silva, domingo, 31 de janeiro, às 9h, na Orla Central. Informações pelo telefone (48) 99637-0097 e regulamento no site da Prefeitura.",
 "cidade":"Balneário Arroio do Silva","cidade_key":"arroio-do-silva","cidades_keys":["arroio-do-silva"],
 "categoria":"Esporte","categoria_key":"esporte",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Pescador arremessa tarrafa aberta sobre a areia da orla de Balneário Arroio do Silva em manhã de verão",
 "fonte_nome":"Prefeitura de Balneário Arroio do Silva, 01/01/2027",
 "fontes":[{"titulo":"Prefeitura de Balneário Arroio do Silva — inscrições abertas para o II Torneio de Arremesso de Tarrafa, 31 de janeiro às 9h na Orla Central","slug_curto":fonte}],
 "corpo":corpo}
audio(art["audio"],
 "Balneário Arroio do Silva: segundo Torneio de Arremesso de Tarrafa dia trinta e um de janeiro, inscrições abertas. "
 "A competição integra a programação de verão do município e valoriza a tradição da pesca na região, anunciou a Prefeitura nesta sexta-feira, primeiro de janeiro. "
 "O torneio será no domingo, trinta e um de janeiro, às nove horas da manhã, na Orla Central. "
 "Quem quiser participar já pode se inscrever. Mais informações pelo telefone: quatro oito, nove nove seis três sete, zero zero nove sete. O regulamento está no site da Prefeitura. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_13210_pt_br")
dados.insert(1,art)
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and dados[0].get("fixado")
bloco=cards("🎣 Torneio de Tarrafa — serviço",[
 ("📅 Domingo, 31 de janeiro",["Às 9h","Programação de verão 2026/2027"]),
 ("📍 Local",["Orla Central","Balneário Arroio do Silva"]),
 ("✍️ Inscrições",["Já abertas","Regulamento no site da Prefeitura"]),
 ("📞 Informações",["(48) 99637-0097"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>Estão abertas"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1 and fonte in pagina and capa in pagina
(BASE/"noticias"/f"{SLUG}.html").write_text(pagina,encoding="utf-8")
print("pagina",SLUG,len(pagina),"fonte",fonte)
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((STAGE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
print("audio dur",out.stdout.strip(),[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
ha[SLUG]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[SLUG],"catalogo",len(dados))
assert fonte not in fl["links"]
fl["links"][fonte]={"criado":"2027-01-01","materia":SLUG,"titulo":art["fontes"][0]["titulo"],
 "url":"https://arroiodosilva.sc.gov.br/calendario-oficial-2026-2027/"}
(BASE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte registrada",fonte,len(fl["links"]))
agora=datetime(2027,1,1,16,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-01</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2027-01-01T16:00:00-03:00</news:publication_date>\n"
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
# Instagram
igdir=BASE/"instagram/edicao-1600-20270101";igdir.mkdir(parents=True,exist_ok=True)
def font(sz):
    for q in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if Path(q).exists(): return ImageFont.truetype(q,sz)
    return ImageFont.load_default()
def card_ig(nome,linhas,W=1080,Hh=1350,topo=1010):
    im2=inteiro_blur(Image.open(SRC).convert("RGB"),W,Hh);timbra(im2)
    d=ImageDraw.Draw(im2,"RGBA");d.rectangle([0,topo,W,Hh],fill=(0,0,0,180));d.rectangle([0,topo,W,topo+12],fill=(220,30,40,255))
    for i,linha in enumerate(linhas): d.text((48,topo+42+i*72),linha,font=font(54),fill=(255,255,255,255))
    im2.save(igdir/nome,quality=90);print("ig",nome)
card_ig("card-01-capa-limpo.jpg",["TORNEIO DE TARRAFA","NO ARROIO DO SILVA","31 DE JANEIRO, 9H"])
card_ig("card-02-limpo.jpg",["INSCRIÇÕES ABERTAS","ORLA CENTRAL","(48) 99637-0097"])
story=inteiro_blur(Image.open(SRC).convert("RGB"),1080,1920);timbra(story)
d=ImageDraw.Draw(story,"RGBA");d.rectangle([0,1450,1080,1920],fill=(0,0,0,180));d.rectangle([0,1450,1080,1462],fill=(220,30,40,255))
for i,linha in enumerate(["TORNEIO DE TARRAFA","NO ARROIO DO SILVA","31 DE JANEIRO, 9H"]):
    d.text((54,1500+i*92),linha,font=font(68),fill=(255,255,255,255))
story.save(igdir/"story-limpo.jpg",quality=90)
legenda=("🎣 II TORNEIO DE ARREMESSO DE TARRAFA EM BALNEÁRIO ARROIO DO SILVA 🌊\n\n"
"Estão abertas as inscrições para o torneio que valoriza a tradição da pesca na programação de verão do Arroio!\n\n"
"📅 Domingo, 31 de janeiro, às 9h\n"
"📍 Orla Central — Balneário Arroio do Silva\n"
"📞 Informações: (48) 99637-0097\n"
"✍️ Regulamento no site da Prefeitura\n\n"
"Marca quem manda bem na tarrafa e salva pra não perder! 🙌\n\n"
"📸 Imagem ilustrativa\n"
"✍️ Matéria da redação do Portal LivreSom\n"
f"Matéria completa 👇\nhttps://portal.livresom.com/noticias/{SLUG}.html\n\n"
"@prefeituradoarroio\n\n"
"#BalnearioArroioDoSilva #TorneioDeTarrafa #Verao2027 #PortalLivreSom #AMESC #SulSC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n")
(igdir/"legenda.txt").write_text(legenda,encoding="utf-8")
print("OK edicao 1600")
