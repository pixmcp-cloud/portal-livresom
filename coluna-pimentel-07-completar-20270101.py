#!/usr/bin/env python3
"""01/01/2027: completar coluna Pimentel 07 (timbre ja presente; audio Astonished Cello + player compacto + GA4)."""
import base64, json, re, subprocess, sys, urllib.request, urllib.error
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE=Path(__file__).resolve().parent
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
COL="pimentel/coluna-15cbc8242f13b02faa172ef3508786e1.html"
AUDIO="coluna-pimentel-07-kekinha-bracos-povo-20261231.mp3"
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
Path("/tmp/coluna07-base-head.txt").write_text(HEAD)
for f in [COL,"colunas.json","noticias.json","LOG-REGRAS-PORTAL.md","images/pimentel-coluna-15cbc8242f13b02faa172ef3508786e1.jpg"]:
    remoto=fetch(f,HEAD);local=BASE/f
    if not local.exists() or local.read_bytes()!=remoto:
        print("sincronizando do remoto",f);local.parent.mkdir(parents=True,exist_ok=True);local.write_bytes(remoto)
    else: print("identico ao remoto",f)
p=BASE/COL;h=p.read_text(encoding="utf-8")
assert "Opinião e visão pessoal do colunista." in h
# revisao obvia sem reescrever estilo: tirar linguagem de processo e dar titulo ao trecho regional
h=h.replace("Segundo o relato enviado para a coluna, o prefeito","O prefeito")
h=h.replace("<p>Olhar para o cenário regional Além da repercussão","<h2>Olhar para o cenário regional</h2>\n<p>Além da repercussão")
h=h.replace("o texto base da coluna aponta para um movimento","há um movimento")
h=h.replace("De acordo com as informações divulgadas, o prefeito deve assumir","O prefeito deve assumir")
assert "relato enviado" not in h and "texto base" not in h
# player compacto via meta portal:audio + css compacto + GA4 (padrao coluna Maikon 06)
if 'name="portal:audio"' not in h:
    h=h.replace('<meta name="twitter:card" content="summary_large_image">',
      '<meta name="twitter:card" content="summary_large_image"><meta name="portal:audio" content="/audios/'+AUDIO+'">',1)
if "portal-leitor-compacto.css" not in h:
    h=h.replace('<script src="/portal-identidade.js?v=20261214-cabecalho1"></script></head>',
      '<script src="/portal-identidade.js?v=20261214-cabecalho1"></script><link rel="stylesheet" href="/portal-leitor-compacto.css?v=4">\n'
      '<!-- Google tag (gtag.js) -->\n<script async src="https://www.googletagmanager.com/gtag/js?id=G-RJLD45385F"></script>\n'
      '<script>\nwindow.dataLayer = window.dataLayer || [];\nfunction gtag(){dataLayer.push(arguments);}\n'
      "gtag('js', new Date());\ngtag('config', 'G-RJLD45385F');\n</script>\n</head>",1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in h,marca
assert h.count('name="portal:audio"')==1 and h.count("Opinião e visão pessoal do colunista.")==1
p.write_text(h,encoding="utf-8");print("pagina",len(h))
# audio Astonished Cello
mp3=BASE/"audios"/AUDIO
if not mp3.exists():
    texto=("Kekinha nos braços do povo! Coluna de Jorge Pimentel, Bastidores da Política, Gente e Eventos. "
    "A comemoração pelos 31 anos de emancipação político-administrativa de Balneário Gaivota, realizada no dia 29 de dezembro, também movimentou o cenário político local e regional. "
    "O prefeito Everaldo dos Santos, conhecido como Kekinha, atualmente em seu segundo mandato consecutivo ao lado do vice-prefeito Jonatã Coelho, quebrou o protocolo durante a festa de aniversário: desceu do palco e foi até o público para conversar com turistas, interagir com torcedores do seu time e parabenizar a equipe responsável pelo bolo de 31 metros. "
    "Na avaliação de apoiadores e observadores locais que acompanham sua trajetória desde a gestão 1997 a 2000, quando foi eleito o vereador mais jovem da Câmara Municipal, o gesto reflete um estilo próximo e simples que tem sustentado a popularidade do prefeito ao longo da história do município. "
    "Olhar para o cenário regional. Além da repercussão em Balneário Gaivota, há um movimento de ampliação da liderança de Kekinha no Extremo Sul catarinense. "
    "O prefeito deve assumir a vice-presidência da A M E S C, Associação dos Municípios da Região do Vale do Araranguá, com expectativa de chegar à presidência da entidade em 2028. "
    "Nos bastidores da política do Sul de Santa Catarina, a projeção à frente da associação também alimenta especulações sobre o futuro eleitoral do gestor, incluindo a possibilidade de uma candidatura a deputado estadual em 2030. "
    "Como de costume em projeções de médio e longo prazo, os próximos passos dependerão do desempenho da gestão municipal, da articulação com demais lideranças da região e do cenário partidário até lá. "
    "Opinião e visão pessoal do colunista. Jorge Pimentel. Narração: repórter do Portal LivreSom.")
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR",
                      "--voice","avocado_v2:vd2_suave_cello"],input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert "avocado_v2:vd2_suave_cello" in x.stdout,"voz divergente"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",AUDIO,mp3.stat().st_size)
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
print("audio dur",out.stdout.strip(),[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
Path("/tmp/coluna07-audio-dur.txt").write_text(out.stdout.strip())
# Instagram: carrossel 4:5 + story 9:16 a partir da capa real, inteira com blur e timbre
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
igdir=BASE/"instagram/coluna-pimentel-07-20270101";igdir.mkdir(parents=True,exist_ok=True)
def font(sz):
    for q in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if Path(q).exists(): return ImageFont.truetype(q,sz)
    return ImageFont.load_default()
capa=Image.open(BASE/"images/pimentel-coluna-15cbc8242f13b02faa172ef3508786e1.jpg").convert("RGB")
print("capa",capa.size)
def card(nome,linhas,sub):
    im=inteiro_blur(capa,1080,1350);timbra(im)
    d=ImageDraw.Draw(im,"RGBA");d.rectangle([0,980,1080,1350],fill=(0,0,0,185));d.rectangle([0,980,1080,992],fill=(220,30,40,255))
    for i,linha in enumerate(linhas): d.text((48,1024+i*74),linha,font=font(56),fill=(255,255,255,255))
    d.text((48,1024+len(linhas)*74+6),sub,font=font(34),fill=(255,210,63,255))
    im.save(igdir/nome,quality=90);print("ig",nome)
card("card-01-capa-limpo.jpg",["KEKINHA NOS","BRAÇOS DO POVO!"],"Coluna 07 · Jorge Pimentel")
card("card-02-limpo.jpg",["PREFEITO DESCEU DO PALCO","E FOI ATÉ O PÚBLICO"],"Na festa de 31 anos da Gaivota")
card("card-03-limpo.jpg",["VICE-PRESIDÊNCIA DA AMESC","E PROJEÇÃO REGIONAL"],"Opinião e visão pessoal do colunista")
story=inteiro_blur(capa,1080,1920);timbra(story)
d=ImageDraw.Draw(story,"RGBA");d.rectangle([0,1450,1080,1920],fill=(0,0,0,185));d.rectangle([0,1450,1080,1462],fill=(220,30,40,255))
for i,linha in enumerate(["KEKINHA NOS","BRAÇOS DO POVO!"]):
    d.text((54,1500+i*92),linha,font=font(68),fill=(255,255,255,255))
d.text((54,1700),"Coluna 07 · Jorge Pimentel",font=font(40),fill=(255,210,63,255))
story.save(igdir/"story-limpo.jpg",quality=90)
legenda=("📰 KEKINHA NOS BRAÇOS DO POVO!\n\n"
"Na festa de 31 anos de Balneário Gaivota, o prefeito Kekinha quebrou o protocolo: desceu do palco e foi até o público conversar com turistas e parabenizar a equipe do bolo de 31 metros. 🎂🌊\n\n"
"Na coluna desta semana, Jorge Pimentel analisa o estilo próximo do prefeito, a vice-presidência da AMESC e a projeção regional que já movimenta os bastidores do Extremo Sul catarinense.\n\n"
"✍️ Coluna de Jorge Pimentel — Bastidores da Política, Gente e Eventos\n"
"Opinião e visão pessoal do colunista.\n"
"📸 Foto: Lucas Martins\n"
"Coluna completa 👇\nhttps://portal.livresom.com/pimentel/coluna-15cbc8242f13b02faa172ef3508786e1.html\n\n"
"@jorg.pimentel @prefeiturabalneariogaivota\n\n"
"#BalnearioGaivota #Coluna #JorgePimentel #PortalLivreSom #AMESC #SulSC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n")
(igdir/"legenda.txt").write_text(legenda,encoding="utf-8")
print("OK coluna Pimentel 07 preparada")
