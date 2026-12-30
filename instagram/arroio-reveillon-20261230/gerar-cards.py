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
FOTO=ML/"51/51883440bf9505ea26335bb81eda0108d40274272c25dea279ffe391084e7662.jpg"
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

card(FOTO,"RÉVEILLON NO ARROIO DO SILVA",["Quinta (31) · gratuito · área central","Jonas & Thiago 21h30 · Matusa 00h20"],"card-01-capa-limpo.jpg")
card(FOTO,"FOGOS EM 4 PONTOS",["Centro · Plataforma · Jardim Atlântico","Praia da Caçamba · 23h59"],"card-02-limpo.jpg")
card(FOTO,"SEM ESTAMPIDO",["Lei Municipal nº 1.214/2026","Limite de ruído: até 100 decibéis"],"card-03-limpo.jpg")
card(FOTO,"RÉVEILLON ARROIO DO SILVA",["Quinta (31) a partir das 21h30","Gratuito, na área central"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🎆 RÉVEILLON EM BALNEÁRIO ARROIO DO SILVA — quinta (31), gratuito, na área central: Jonas & Thiago às 21h30, espetáculo pirotécnico às 23h59 e Banda Matusa às 00h20.\n\n"
"📍 Fogos em quatro pontos: Centro, Plataforma, Jardim Atlântico e Praia da Caçamba, com limite de ruído de até 100 decibéis. 🚫 A Lei Municipal nº 1.214/2026 proíbe fogos com estampido no município.\n"
"🎵 Hoje (30) tem Jeito Louco às 22h. No fim de semana: Três & Um (01), Elton & Everton (02) e Beach Summer, encontro de carros antigos (03).\n\n"
"📸 Prefeitura de Balneário Arroio do Silva/divulgação\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/arroio-silva-reveillon-jonas-thiago.html\n\n"
"@prefeiturabalnearioarroiodosilva\n\n#BalnearioArroioDoSilva #Reveillon #AnoNovo2027 #PortalLivreSom #AMESC #SulSC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
