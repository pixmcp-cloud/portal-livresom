#!/usr/bin/env python3
"""01/01/2027 11:58 Maikon: desfecho Reveillon Arroio, mesma URL."""
import base64, html as H, json, re, subprocess, sys, urllib.request, urllib.error
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="arroio-silva-reveillon-jonas-thiago"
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
Path("/tmp/arroio-reveillon-desfecho-head.txt").write_text(HEAD)
for f in ["noticias.json","fontes-links.json","home-audio.json","sitemap.xml","sitemap-news.xml","feed.xml",
          "LOG-REGRAS-PORTAL.md",f"noticias/{SLUG}.html","cidades/arroio-do-silva.html"]:
    remoto=fetch(f,HEAD); local=BASE/f
    if not local.exists() or local.read_bytes()!=remoto:
        print("sincronizando do remoto",f); local.parent.mkdir(parents=True,exist_ok=True); local.write_bytes(remoto)
    else: print("identico ao remoto",f)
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
fotos=[("d7/d7fe39549eb1eebae3e3da0ed42d23dae45a825c33df4756c02afc342388e3a5.jpg",
        "balneario-arroio-silva-reveillon-virada-2027-fogos-multidao-20270101-limpo.webp",
        "Multidão de guarda-chuvas acompanha os fogos da virada para 2027 na praça central de Balneário Arroio do Silva"),
       ("b6/b6e464ab70307a9a7b10f1c52a7f80034b7166e91891843dc182239a1f3faeaf.jpg",
        "balneario-arroio-silva-reveillon-virada-2027-palco-multidao-20270101-limpo.webp",
        "Cantores no palco diante da multidão na Festa da Virada em Balneário Arroio do Silva"),
       ("cd/cdbae5b97b8791720dc283aba01b574f8aa4ad0fba8b07dda4a685126f134555.jpg",
        "balneario-arroio-silva-reveillon-virada-2027-matusa-praca-20270101-limpo.webp",
        "Vista aérea da praça central lotada durante o show da Banda Matusa na virada para 2027"),
       ("08/08fe9f616c1ab112739ec17776dc861c9bee04ff3d6733cf3837f4ff1eee9b96.jpg",
        "balneario-arroio-silva-reveillon-virada-2027-multidao-guarda-chuvas-20270101-limpo.webp",
        "Multidão com guarda-chuvas em frente ao palco principal na virada para 2027 em Balneário Arroio do Silva")]
for src,nome,alt in fotos:
    im=Image.open(ML/src).convert("RGB");print("foto",src,im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=86)
capa=fotos[0][1]; og="balneario-arroio-silva-reveillon-virada-2027-fogos-multidao-20270101-og-limpo.jpg"
timbra(inteiro_blur(Image.open(ML/fotos[0][0]).convert("RGB"),1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
art=next(d for d in dados if d["slug"]==SLUG)
fl=json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8"))
nums=[int(k.rsplit("-",1)[1]) for k in fl["links"] if k.startswith("ARROIOREVEILLON2026-")]
fonte=f"ARROIOREVEILLON2026-{(max(nums)+1):02d}"
paras=[
 "Atualização — 01/01/2027 às 11:58: mesmo com chuva, a Festa da Virada movimentou Balneário Arroio do Silva e celebrou a chegada de 2027 com multidão na praça central e na orla, na noite de quinta-feira (31), informou a Prefeitura. Moradores, turistas e visitantes marcaram presença em uma noite de música, confraternização e celebração à beira-mar.",
 "A programação começou às 21h30, com o show de Jonas & Thiago no palco principal. Às 23h59, o público acompanhou a contagem regressiva e o espetáculo pirotécnico que anunciou a chegada do novo ano. Na sequência, a Banda Matusa subiu ao palco e animou o público nas primeiras horas de 2027.",
 "“Que 2027 seja um ano de muita saúde, paz e prosperidade. Agradeço a todos que escolheram Balneário Arroio do Silva para celebrar essa virada. Feliz Ano Novo a todos”, destacou o prefeito Jorge Luiz Freitas, ao lado da primeira-dama Luzia.",
 "O espetáculo de fogos seguiu a legislação municipal e as normas estaduais, com efeitos visuais coloridos e limite de ruído de até 100 decibéis. O show de luzes aconteceu simultaneamente em quatro pontos do município: Centro, Plataforma, Jardim Atlântico e Praia da Caçamba, permitindo que diferentes regiões também participassem da celebração.",
 "A festa integrou a programação da temporada de verão, que segue com atrações musicais gratuitas: nesta sexta-feira (1º), Banda Três & Um; no sábado (2), Elton & Everton; e no domingo (3), música na Praça. A programação é realizada pela Prefeitura, por meio da Secretaria de Turismo, com patrocínio de Rede Furnas, De Bem Tintas, Unesc, Sicredi e Salvetti Atacadista.",
 "Redação do Portal LivreSom, com informações e fotos da Prefeitura de Balneário Arroio do Silva. O histórico desta matéria, com a programação divulgada antes da virada, segue abaixo."]
titulo="Festa da virada movimenta Balneário Arroio do Silva e celebra a chegada de 2027"
subtitulo="Mesmo com chuva, Réveillon reuniu multidão na praça central e na orla, com Jonas & Thiago, fogos em quatro pontos e Banda Matusa nas primeiras horas do novo ano"
resumo="Réveillon no Arroio do Silva: mesmo com chuva, multidão celebra a chegada de 2027 na praça central e na orla, com Jonas & Thiago, fogos em quatro pontos e Banda Matusa"
audio_nome=SLUG+"-v5.mp3"
audio(audio_nome,
 "Festa da virada movimenta Balneário Arroio do Silva e celebra a chegada de dois mil e vinte e sete. "
 "Mesmo com chuva, moradores, turistas e visitantes lotaram a praça central e a orla na noite de quinta-feira, segundo a Prefeitura. "
 "A programação começou às vinte e uma horas e trinta minutos, com Jonas e Thiago. Às vinte e três horas e cinquenta e nove minutos, o público acompanhou a contagem regressiva e os fogos que anunciaram o novo ano. Depois, a Banda Matusa animou as primeiras horas de dois mil e vinte e sete. "
 "O prefeito Jorge Luiz Freitas, ao lado da primeira-dama Luzia, desejou saúde, paz e prosperidade e agradeceu a quem escolheu o Arroio do Silva para a virada. "
 "Os fogos, com limite de ruído de até cem decibéis, foram vistos em quatro pontos: Centro, Plataforma, Jardim Atlântico e Praia da Caçamba. "
 "A programação de verão segue nesta sexta-feira com a Banda Três e Um, no sábado com Elton e Everton e no domingo com música na Praça. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
historico=[p for p in art["corpo"] if not p.startswith("Atualização — 01/01/2027 hr06:00")
           and not p.startswith("A estimativa oficial de público")]
art.update({"titulo":titulo,"subtitulo":subtitulo,"resumo":resumo,
 "label":"Eventos · Balneário Arroio do Silva · 30/12, 10:43 · atualizado às 11:58 de 01/01",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":audio_nome,"imagem":capa,"img_w":1200,"img_h":800,
 "imagem_credito":"Multidão acompanha os fogos da virada para 2027, mesmo com chuva, na praça central de Balneário Arroio do Silva. Foto: Prefeitura de Balneário Arroio do Silva/divulgação",
 "img_alt":fotos[0][2],
 "fonte_nome":"Prefeitura de Balneário Arroio do Silva, Secretaria de Turismo, 01/01/2027",
 "corpo":paras+historico,"ordem":max(d.get("ordem",0) for d in dados)+1})
if not any(f.get("slug_curto")==fonte for f in art.get("fontes",[])):
    art.setdefault("fontes",[]).append({"titulo":"Prefeitura de Balneário Arroio do Silva — festa da virada movimenta o município e celebra a chegada de 2027, 01/01/2027","slug_curto":fonte})
dados.remove(art); dados.insert(1,art)
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"posicao",1,"fonte",fonte)
bloco=cards("🎆 Festa da virada — como foi a chegada de 2027",[
 ("🌧️ Mesmo com chuva",["Multidão na praça central e na orla","Moradores, turistas e visitantes"]),
 ("🎤 Quinta-feira (31)",["21h30 — Jonas & Thiago","23h59 — contagem regressiva e fogos"]),
 ("🎸 Primeiras horas de 2027",["Banda Matusa no palco principal","Festa à beira-mar"]),
 ("📍 Fogos em 4 pontos",["Centro · Plataforma","Jardim Atlântico · Praia da Caçamba","Limite de ruído: até 100 decibéis"]),
 ("📅 Programação de verão",["Sexta (1º) — Banda Três & Um","Sábado (2) — Elton & Everton","Domingo (3) — música na Praça"]),
 ("🤝 Patrocínio",["Rede Furnas · De Bem Tintas · Unesc","Sicredi · Salvetti Atacadista"]),
])
galeria='<div class="pl-galeria">'+''.join(
 f'<figure><img src="../images/{nome}" alt="{H.escape(alt)}" loading="lazy">'
 f'<figcaption>{H.escape(alt)}. Foto: Prefeitura de Balneário Arroio do Silva/divulgação</figcaption></figure>'
 for _,nome,alt in fotos[1:])+'</div>'
p=BASE/"noticias"/f"{SLUG}.html"; h=p.read_text(encoding="utf-8")
def troca(padrao,novo,flags=0):
    global h; h2=re.sub(padrao,novo,h,count=1,flags=flags); assert h2!=h,padrao; h=h2
troca(r"<title>.*?</title>",f"<title>{H.escape(titulo)} — Portal LivreSom</title>")
troca(r'(<meta name="description" content=")[^"]*(")',r"\g<1>"+H.escape(resumo)+r"\g<2>")
troca(r'(<meta property="og:title" content=")[^"]*(")',r"\g<1>"+H.escape(titulo)+r"\g<2>")
troca(r'(<meta property="og:description" content=")[^"]*(")',r"\g<1>"+H.escape(resumo)+r"\g<2>")
troca(r'(<meta property="og:image" content=")[^"]*(")',r"\g<1>https://portal.livresom.com/images/"+og+r"\g<2>")
troca(r'(<meta property="og:image:height" content=")[^"]*(")',r"\g<1>630\g<2>")
troca(r'(<meta property="article:modified_time" content=")[^"]*(")',r"\g<1>2027-01-01T11:58:00-03:00\g<2>")
troca(r'(<meta name="twitter:title" content=")[^"]*(")',r"\g<1>"+H.escape(titulo)+r"\g<2>")
troca(r'(<meta name="twitter:description" content=")[^"]*(")',r"\g<1>"+H.escape(resumo)+r"\g<2>")
troca(r'(<meta name="twitter:image" content=")[^"]*(")',r"\g<1>https://portal.livresom.com/images/"+og+r"\g<2>")
troca(r'("headline": ")[^"]*(")',r"\g<1>"+titulo+r"\g<2>")
troca(r'("description": ")[^"]*(")',r"\g<1>"+resumo+r"\g<2>")
troca(r'("image": \[\s*")[^"]*(")',r"\g<1>https://portal.livresom.com/images/"+capa+r"\g<2>")
troca(r'("dateModified": ")[^"]*(")',r"\g<1>2027-01-01T11:58:00-03:00\g<2>")
h=re.sub(r'"author": \{.*?\n  \},','"author": {\n    "@type": "Organization",\n    "name": "Redação Portal LivreSom",\n    "url": "https://portal.livresom.com/"\n  },',h,count=1,flags=re.S)
troca(r'(<meta name="portal:audio" content=")[^"]*(")',r"\g<1>/audios/"+audio_nome+r"\g<2>")
troca(r'<span class="section-label">.*?</span>','<span class="section-label">Eventos · Balneário Arroio do Silva · 30/12 · atualizado às 11:58 de 01/01</span>')
troca(r"<h1>.*?</h1>",f"<h1>{H.escape(titulo)}</h1>")
troca(r'<p class="byline">.*?</p>','<p class="byline">Por Redação Portal LivreSom</p>')
troca(r'<p class="artigo-data">.*?</p>','<p class="artigo-data">30 de dezembro de 2026 · atualizado em 1º de janeiro de 2027 às 11:58 · Balneário Arroio do Silva</p>')
troca(r'<figure class="artigo-cover">.*?</figure>',
 f'<figure class="artigo-cover"><img src="../images/{capa}" alt="{H.escape(fotos[0][2])}">'
 f'<figcaption>{H.escape(art["imagem_credito"])}</figcaption></figure>',flags=re.S)
ini=h.find('</figure>',h.find('artigo-cover'))+len('</figure>')
fim=h.find('<p class="source fonte-box">'); assert ini>0 and fim>ini
historico_html=cards("📅 Antes da virada — programação divulgada",[
 ("🎤 21h30",["Jonas & Thiago · Palco Principal"]),
 ("🎆 23h59",["Espetáculo pirotécnico em 4 pontos","Limite de ruído: até 100 decibéis"]),
 ("🎸 00h20",["Banda Matusa · Palco Principal"]),
 ("🚫 Sem estampido",["Lei Municipal nº 1.214/2026","Proíbe fogos com estampido"]),
])+''.join(f"<p>{H.escape(x)}</p>" for x in historico)
novo_corpo=bloco+''.join(f"<p>{H.escape(x)}</p>" for x in paras)+galeria+historico_html
h=h[:ini]+"\n    "+novo_corpo+"\n    "+h[fim:]
fontes_todas=[("Prefeitura de Balneário Arroio do Silva — Réveillon com Jonas & Thiago, fogos em quatro pontos, Banda Matusa e proibição de estampido, 30/12/2026","ARROIOREVEILLON2026-01"),
 ("Prefeitura de Balneário Arroio do Silva — abertura da programação do Réveillon e show de Jonas e Thiago, 31/12/2026","ARROIOREVEILLON2026-03"),
 ("Prefeitura de Balneário Arroio do Silva — município recebe 2027 com festa na praça central e na orla mesmo com chuva, 01/01/2027","ARROIOREVEILLON2026-04"),
 ("Prefeitura de Balneário Arroio do Silva — festa da virada movimenta o município e celebra a chegada de 2027, 01/01/2027",fonte)]
sec='<section class="pl-fontes"><h2>Fontes</h2><ul>'+''.join(
 f'<li><span class="pl-fonte-titulo">{H.escape(t)}</span><br><a href="https://fonte.livresom.com/{s}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{s}</a></li>'
 for t,s in fontes_todas)+'</ul></section>'
h=re.sub(r'<section class="pl-fontes">.*?</section>',sec,h,count=1,flags=re.S)
assert h.count('>Fontes<')==1 and h.count('class="pl-fontes"')==1
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Atualização — 01/01/2027 hr06:00"):
    assert marca not in h,marca
assert h.count('name="portal:audio"')==1 and fonte in h and capa in h
p.write_text(h,encoding="utf-8");print("pagina",len(h))
r=subprocess.run(["python3","tools/fonte_curta.py","registrar",fonte,fontes_todas[-1][0],
 "https://www.instagram.com/prefeiturabalnearioarroiodosilva/",SLUG],cwd=BASE,capture_output=True,text=True)
print("fonte curta",r.stdout.strip(),r.stderr.strip());assert r.returncode==0
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/audio_nome
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
print("audio dur",out.stdout.strip(),[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
ha[SLUG]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{audio_nome}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
sm=re.sub(r'('+re.escape(SLUG)+r'\.html</loc>\s*<lastmod>)[^<]*(</lastmod>)',r'\g<1>2027-01-01\g<2>',sm)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
subprocess.run(["python3","tools/gerar-feed.py"],cwd=BASE,check=True)
# Instagram: carrossel 4:5 + story 9:16, fotos inteiras com blur e timbre
igdir=BASE/"instagram/arroio-reveillon-desfecho-20270101";igdir.mkdir(parents=True,exist_ok=True)
from PIL import ImageFont
def font(sz):
    for q in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if Path(q).exists(): return ImageFont.truetype(q,sz)
    return ImageFont.load_default()
def card_ig(src,nome,linhas):
    im=inteiro_blur(Image.open(ML/src).convert("RGB"),1080,1350);timbra(im)
    d=ImageDraw.Draw(im,"RGBA");d.rectangle([0,1010,1080,1350],fill=(0,0,0,180));d.rectangle([0,1010,1080,1022],fill=(220,30,40,255))
    for i,linha in enumerate(linhas): d.text((48,1052+i*72),linha,font=font(54),fill=(255,255,255,255))
    im.save(igdir/nome,quality=90);print("ig",nome)
card_ig(fotos[0][0],"card-01-capa-limpo.jpg",["VIRADA MOVIMENTA","O ARROIO DO SILVA","E CELEBRA 2027"])
card_ig(fotos[2][0],"card-02-limpo.jpg",["MESMO COM CHUVA,","MULTIDÃO NA PRAÇA","E NA ORLA"])
card_ig(fotos[1][0],"card-03-limpo.jpg",["JONAS & THIAGO,","FOGOS E BANDA","MATUSA NA VIRADA"])
story=inteiro_blur(Image.open(ML/fotos[0][0]).convert("RGB"),1080,1920);timbra(story)
d=ImageDraw.Draw(story,"RGBA");d.rectangle([0,1450,1080,1920],fill=(0,0,0,180));d.rectangle([0,1450,1080,1462],fill=(220,30,40,255))
for i,linha in enumerate(["VIRADA MOVIMENTA","O ARROIO DO SILVA","E CELEBRA 2027"]):
    d.text((54,1500+i*92),linha,font=font(68),fill=(255,255,255,255))
story.save(igdir/"story-limpo.jpg",quality=90)
legenda=("🎆 FESTA DA VIRADA MOVIMENTA BALNEÁRIO ARROIO DO SILVA E CELEBRA A CHEGADA DE 2027\n\n"
"Mesmo com chuva, moradores, turistas e visitantes lotaram a praça central e a orla na noite de quinta-feira (31). Jonas & Thiago abriram a programação às 21h30, os fogos anunciaram o novo ano às 23h59 e a Banda Matusa animou as primeiras horas de 2027. 🌊✨\n\n"
"📍 Fogos em quatro pontos — Centro, Plataforma, Jardim Atlântico e Praia da Caçamba — com limite de ruído de até 100 decibéis.\n"
"🎵 A programação de verão segue: sexta (1º) Banda Três & Um, sábado (2) Elton & Everton e domingo (3) música na Praça.\n\n"
"📸 Prefeitura de Balneário Arroio do Silva/divulgação\n"
"✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/arroio-silva-reveillon-jonas-thiago.html\n\n"
"@prefeiturabalnearioarroiodosilva\n\n"
"#BalnearioArroioDoSilva #Reveillon #AnoNovo2027 #PortalLivreSom #AMESC #SulSC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n")
(igdir/"legenda.txt").write_text(legenda,encoding="utf-8")
print("OK desfecho Arroio")
