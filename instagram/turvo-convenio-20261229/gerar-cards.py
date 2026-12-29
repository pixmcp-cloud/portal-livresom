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
    bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2)); return bg
def wrap(d,text,f,maxw):
    words,lines,cur=text.split(),[],""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur);cur=w
    if cur: lines.append(cur)
    return lines
GRUPO=ML/"b5/b532e8558c6f0aaf2366e0af339a68bbbf8c9ac1b14664d85f758e9df0d24af3.jpg"
REUNIAO=ML/"f9/f98c718649660132e095138220cac370a1d65cda489011928acf99a67b6a367d.jpg"
ASSIN=ML/"54/541012bbdd3ae48bc0bd2a3b3c3dfe5631fb9a53054d721739f189e25d60a7dc.jpg"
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
card(GRUPO,"TURVO: R$ 1,5 MILHÃO PARA 7 ENTIDADES",["Convênio assinado para 2027","R$ 1.510.214,10 no total"],"card-01-capa-limpo.jpg")
card(REUNIAO,"QUEM RECEBE",["Hospital São Sebastião · APAE · AMPARA","SOS 4 Patas · Vida Nova","Triagem de Lixo · Epagri"],"card-02-limpo.jpg")
card(ASSIN,"ÁREAS ATENDIDAS",["Saúde, inclusão e assistência social","Proteção animal e meio ambiente","Agricultura"],"card-03-limpo.jpg")
card(GRUPO,"TURVO",["R$ 1,5 milhão para 7 entidades","Repasse em 2027"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🤝 TURVO — A Prefeitura assinou convênio de R$ 1.510.214,10 para sete entidades em 2027.\n\n"
"🏥 Hospital São Sebastião, APAE e AMPARA.\n"
"🐾 SOS 4 Patas, Associação Vida Nova, Trabalhadores do Centro de Triagem de Lixo e Epagri.\n"
"✍️ Assinatura em 22 de dezembro, na sala de reuniões da Prefeitura.\n\n"
"📸 Prefeitura de Turvo/divulgação\n✍️ Matéria da redação do Portal LivreSom\n@prefeituradeturvo.sc\n"
"#Turvo #Convenio #Saude #Inclusao #AMESC #SulDeSC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/turvo-prefeitura-convenio-15-milhao-sete-entidades-2027.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
