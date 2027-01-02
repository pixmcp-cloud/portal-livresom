#!/usr/bin/env python3
"""02/01/2027 varredura colunistas: completar Coluna 08 Pimentel (01/01) - audio Astonished Cello + player compacto + GA4 + legenda sem mencao a IA."""
import re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE=Path(__file__).resolve().parent
COL="pimentel/coluna-4804b5d3bb3f683c536eb4adb9bf0831.html"
AUDIO="coluna-pimentel-08-sucesso-te-acompanhe-2027-20270101.mp3"
p=BASE/COL;h=p.read_text(encoding="utf-8")
assert "Opinião e visão pessoal do colunista." in h
assert 'name="portal:audio"' not in h, "ja completada"
# revisao obvia sem reescrever estilo: grafia do Franco e legenda sem nome de ferramenta de IA (regra: so imagem ilustrativa)
h=h.replace("jornalista Franco Vasconcelos,","jornalista Franco Vasconcellos,")
h=h.replace("Foto: Google Gemini.","Imagem ilustrativa.")
assert "Google Gemini" not in h and "Vasconcelos," not in h
# player compacto via meta portal:audio + css/js compacto + GA4 (padrao Coluna 07)
h=h.replace('<meta name="twitter:card" content="summary_large_image">',
  '<meta name="twitter:card" content="summary_large_image"><meta name="portal:audio" content="/audios/'+AUDIO+'">',1)
# remove imports legados do leitor antigo, se houver
h=re.sub(r'<link[^>]+leitor-noticias\.css[^>]*>\s*','',h)
h=re.sub(r'<script[^>]+leitor-noticias\.js[^>]*></script>\s*','',h)
if "portal-leitor-compacto.css" not in h:
    h=h.replace('<script src="/portal-identidade.js?v=20261214-cabecalho1"></script></head>',
      '<script src="/portal-identidade.js?v=20261214-cabecalho1"></script><link rel="stylesheet" href="/portal-leitor-compacto.css?v=4">'
      '<script src="/portal-leitor-compacto.js?v=4" defer></script>\n'
      '<!-- Google tag (gtag.js) -->\n<script async src="https://www.googletagmanager.com/gtag/js?id=G-RJLD45385F"></script>\n'
      '<script>\nwindow.dataLayer = window.dataLayer || [];\nfunction gtag(){dataLayer.push(arguments);}\n'
      "gtag('js', new Date());\ngtag('config', 'G-RJLD45385F');\n</script>\n</head>",1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Google Gemini"):
    assert marca not in h,marca
assert h.count('name="portal:audio"')==1 and h.count("Opinião e visão pessoal do colunista.")==1
p.write_text(h,encoding="utf-8");print("pagina",len(h))
# texto da narracao extraido da propria coluna publicada (intro + poema creditado)
txt=re.sub(r'<script.*?</script>','',h,flags=re.S);txt=re.sub(r'<style.*?</style>','',txt,flags=re.S)
paras=[]
for q in re.findall(r'<p[^>]*>(.*?)</p>',txt,flags=re.S):
    t=re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',q)).strip()
    if t: paras.append(t)
inicio=next(i for i,t in enumerate(paras) if t.startswith("A primeira coluna de 2027"))
fim=next(i for i,t in enumerate(paras) if t.startswith("Autor:"))
corpo=" ".join(paras[inicio:fim+1])
texto=("Que o sucesso te acompanhe em 2027. Coluna de Jorge Pimentel, Bastidores da Política, Gente e Eventos. "
       +corpo+" Opinião e visão pessoal do colunista. Jorge Pimentel. Narração: repórter do Portal LivreSom.")
print("texto narracao chars",len(texto))
mp3=BASE/"audios"/AUDIO
if not mp3.exists():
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
Path("/tmp/coluna08-audio-dur.txt").write_text(out.stdout.strip())
# Instagram: carrossel 4:5 + story 9:16 a partir da capa da coluna, inteira com blur e timbre do Portal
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
igdir=BASE/"instagram/coluna-pimentel-08-20270102";igdir.mkdir(parents=True,exist_ok=True)
def font(sz):
    for q in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if Path(q).exists(): return ImageFont.truetype(q,sz)
    return ImageFont.load_default()
capa=Image.open(BASE/"images/pimentel-coluna-4804b5d3bb3f683c536eb4adb9bf0831.jpg").convert("RGB")
print("capa",capa.size)
def card(nome,linhas,sub):
    im=inteiro_blur(capa,1080,1350);timbra(im)
    d=ImageDraw.Draw(im,"RGBA");d.rectangle([0,980,1080,1350],fill=(0,0,0,185));d.rectangle([0,980,1080,992],fill=(220,30,40,255))
    for i,linha in enumerate(linhas): d.text((48,1024+i*74),linha,font=font(54),fill=(255,255,255,255))
    d.text((48,1024+len(linhas)*74+6),sub,font=font(34),fill=(255,210,63,255))
    im.save(igdir/nome,quality=90);print("ig",nome)
card("card-01-capa-limpo.jpg",["QUE O SUCESSO TE","ACOMPANHE EM 2027"],"Coluna 08 · Jorge Pimentel")
card("card-02-limpo.jpg",["SUCESSO É TER TEMPO","PARA GASTAR"],"Reflexão de Bráulio Bessa na coluna")
card("card-03-limpo.jpg",["PRIMEIRA COLUNA","DE 2027"],"Opinião e visão pessoal do colunista")
story=inteiro_blur(capa,1080,1920);timbra(story)
d=ImageDraw.Draw(story,"RGBA");d.rectangle([0,1450,1080,1920],fill=(0,0,0,185));d.rectangle([0,1450,1080,1462],fill=(220,30,40,255))
for i,linha in enumerate(["QUE O SUCESSO TE","ACOMPANHE EM 2027"]):
    d.text((54,1500+i*92),linha,font=font(64),fill=(255,255,255,255))
d.text((54,1700),"Coluna 08 · Jorge Pimentel",font=font(40),fill=(255,210,63,255))
story.save(igdir/"story-limpo.jpg",quality=90)
legenda=("📰 QUE O SUCESSO TE ACOMPANHE EM 2027\n\n"
"Na primeira coluna de 2027, Jorge Pimentel divide com os leitores uma reflexão do poeta Bráulio Bessa sobre o verdadeiro sucesso: ter tempo, seguir adiante e subir sem pisar em ninguém. ✨\n\n"
"✍️ Coluna de Jorge Pimentel — Bastidores da Política, Gente e Eventos\n"
"Opinião e visão pessoal do colunista.\n"
"Coluna completa 👇\nhttps://portal.livresom.com/pimentel/coluna-4804b5d3bb3f683c536eb4adb9bf0831.html\n\n"
"@jorg.pimentel\n\n"
"#Coluna #JorgePimentel #PortalLivreSom #AMESC #SulSC #Feliz2027\n")
(igdir/"legenda.txt").write_text(legenda,encoding="utf-8")
print("OK coluna Pimentel 08 preparada")
