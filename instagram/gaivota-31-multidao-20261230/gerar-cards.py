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
FOTO=ML/"36/3637632a9af52f02051b9a4d9cca16ad9b10dce1b33b01b9ec6fe77ae69211da.jpg"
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

card(FOTO,"GAIVOTA 31 ANOS COM MULTIDÃO",["Bênção, bolo de 31 metros","DJ Cardoso e banda GDÓ · terça (29)"],"card-01-capa-limpo.jpg")
card(ML/"b2/b288fe75e648fcb0cd949d9bf74fbc6ad6deb9bc6b3c5a293286794b3ad606b1.jpg","PRIMEIRO PREFEITO PRESENTE",["Dr. Everaldo João Ferreira e Elania","Kekinha no meio do público"],"card-02-limpo.jpg")
card(ML/"8d/8d788880cc3af4650d55b8b93044601853852f5d73aa4eae12d69d981d57ef8a.jpg","HOJE E NO RÉVEILLON",["30/12 Garota Verão 93 + Plano B","31/12 fogos sem estampidos à meia-noite"],"card-03-limpo.jpg")
card(FOTO,"GAIVOTA 31 ANOS",["Multidão na festa de aniversário","Terça-feira (29)"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🎂 BALNEÁRIO GAIVOTA — 31 anos de emancipação com multidão, bênção de pastor e padre, coral de Parabéns a Você, bolo de 31 metros, DJ Cardoso e banda GDÓ nesta terça (29).\n\n"
"🏛️ O primeiro prefeito, Dr. Everaldo João Ferreira, prestigiou a festa com a esposa Elania. O prefeito Kekinha desceu do palco, caminhou entre o público e entrevistou turistas.\n"
"👑 Hoje (30) tem Escolha da Garota Verão 93, DJ Marlon Borges e Plano B. 🎆 No Réveillon (31): DJ Marlon Borges, Novos Garotos, fogos sem estampidos à meia-noite e Elton e Éverton.\n\n"
"📸 Prefeitura de Balneário Gaivota/divulgação\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro.html\n\n"
"@prefeiturabalneariogaivota\n\n#BalnearioGaivota #Gaivota31Anos #GarotaVerao #Reveillon #PortalLivreSom #AMESC #SulSC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
