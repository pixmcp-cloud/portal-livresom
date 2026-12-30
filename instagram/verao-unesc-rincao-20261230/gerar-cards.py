#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
ML=BASE.parent/"user/media_library/image"
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def font(sz,bold=True):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
def cover(src,W,H):
    im=Image.open(src).convert("RGB")
    esc=max(W/im.width,H/im.height)
    bg=im.resize((int(im.width*esc)+2,int(im.height*esc)+2)).filter(ImageFilter.GaussianBlur(35))
    bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
    fg=im.resize((W,int(W*im.height/im.width))) if im.width/im.height>=W/H else im.resize((int(H*im.width/im.height),H))
    bg.paste(fg,((W-fg.width)//2,max(120,(H-fg.height)//2-180))); return bg
def wrap(d,text,f,maxw):
    words,lines,cur=text.split(),[],""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur);cur=w
    if cur: lines.append(cur)
    return lines
FOTO=ML/"63/63844d79235df93cf0349b62effb3b648a216c8c4ddf9f72838a0b95fe67dc74.jpg"
def card(src,titulo,linhas,nome,W=1080,H=1350):
    im=cover(src,W,H)
    d=ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,H-620,W,H],fill=(0,0,0,205))
    lw=int(W*0.34);lh=int(logo.height*lw/logo.width);lg=logo.resize((lw,lh))
    d.rounded_rectangle([24,24,lw+52,lh+44],16,fill=(0,0,0,160));im.paste(lg,(38,34),lg)
    y=H-580
    for ln in wrap(d,titulo,font(54),W-90):
        d.text((45,y),ln,font=font(54),fill=(255,210,63));y+=64
    y+=12
    for linha in linhas:
        for ln in wrap(d,linha,font(39,False),W-90):
            d.text((45,y),ln,font=font(39,False),fill=(255,255,255));y+=49
        y+=6
    d.text((45,H-58),"@portallivresom · portal.livresom.com",font=font(30),fill=(255,255,255))
    im.save(OUT/nome,quality=88);print(nome,im.size)

card(FOTO,"VERÃO UNESC 2027 NO RINCÃO",["2 a 31 de janeiro · sábados e domingos","Esporte, lazer e saúde na orla"],"card-01-capa-limpo.jpg")
card(FOTO,"RITMOS 10H–11H + QUADRAS",["Vôlei de areia · beach tennis","Futebol de areia · Área Kids"],"card-02-limpo.jpg")
card(FOTO,"CONTAINER 16H–22H",["Container Food Park, no Centro","Biblioteca de Verão e auriculoterapia"],"card-03-limpo.jpg")
card(FOTO,"VERÃO UNESC 2027",["Balneário Rincão · 2 a 31 de janeiro","Sábados e domingos"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🏖️ VERÃO UNESC 2027 NO BALNEÁRIO RINCÃO — de 2 a 31 de janeiro, sempre aos sábados e domingos, com esporte, lazer e promoção da saúde para crianças, jovens, adultos e terceira idade.\n\n"
"💃 Na orla: aulas de ritmos das 10h às 11h, treinamento funcional, quadras de vôlei de areia, beach tennis e futebol de areia, brinquedos infláveis, camas elásticas e Área Kids.\n"
"📦 O Container Verão Unesc funciona das 16h às 22h no Container Food Park, no Centro, com Biblioteca de Verão, jogos de tabuleiro e auriculoterapia.\n\n"
"📸 Unesc/Agecom/divulgação\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/balneario-rincao-verao-unesc-2027-esporte-lazer-2-31-janeiro.html\n\n"
"@unescoficial\n\n#BalnearioRincao #VeraoUnesc #Unesc #PortalLivreSom #AMESC #SulSC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
