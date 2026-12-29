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
AEREA=ML/"7f/7f26cf48f352d6d73b71df314b6413ed2a1bf3ff73da404e9b5293abb04edcc6.jpg"
MACACOS=ML/"8a/8add9d4d411d2367f3b6dbc49ab59d47bd15e6f073738dcc6e6fb922229f9271.jpg"
ARARA=ML/"ac/ac681dcdbebe4ac4fb1a55a71c01a8f73f5d3edec92b08316be06b45c4f03de9.jpg"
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
card(AEREA,"PARQUE DE MARACAJÁ FECHA NO ANO-NOVO",["31/12 e 01/01 fechado","Reabre sábado, 2 de janeiro"],"card-01-capa-limpo.jpg")
card(MACACOS,"REABRE SÁBADO E DOMINGO",["2 e 3 de janeiro · 9h às 17h","Trilhas, macacos e quiosques"],"card-02-limpo.jpg")
card(ARARA,"INGRESSOS",["R$ 25 · moradores R$ 12","Até 5 anos grátis","Dinheiro, Pix e cartões"],"card-03-limpo.jpg")
card(AEREA,"PARQUE DE MARACAJÁ",["Reabre sábado, 2 de janeiro","Das 9h às 17h"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🌳 MARACAJÁ — O Parque Ecológico estará fechado em 31 de dezembro e 1º de janeiro, pelo Ano-Novo, e reabre no sábado, 2 de janeiro, e no domingo, 3, das 9h às 17h.\n\n"
"🐒 Trilhas, macacos, quiosques, churrasqueiras e parque infantil.\n"
"🎟️ Ingresso R$ 25 · moradores R$ 12 · até 5 anos grátis.\n"
"💳 Dinheiro, Pix e cartões (acréscimo no cartão).\n\n"
"📸 Prefeitura de Maracajá/divulgação\n✍️ Matéria da redação do Portal LivreSom\n@prefeiturademaracaja\n"
"#Maracaja #ParqueEcologico #Turismo #AMESC #SulDeSC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/maracaja-parque-ecologico-fecha-ano-novo-reabre-sabado-2-janeiro.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
