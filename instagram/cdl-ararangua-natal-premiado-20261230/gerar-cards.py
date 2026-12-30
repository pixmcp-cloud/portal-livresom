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
FOTO=ML/"db/dbbbf6d23be005f27006d409e8d3f3e5790a621dfa62f1948a2723cc3d01f44e.jpg"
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

card(FOTO,"25 PRÊMIOS SORTEADOS",["Natal Premiado CDL Araranguá","15 scooters + 10 bicicletas elétricas"],"card-01-capa-limpo.jpg")
card(FOTO,"R$ 15 MIL",["Fretta Home Center","empresa ganhadora"],"card-02-limpo.jpg")
card(FOTO,"CONFIRA OS GANHADORES",["Lista completa com lojas","e vendedores no Portal"],"card-03-limpo.jpg")
card(FOTO,"25 PRÊMIOS SORTEADOS",["Natal Premiado CDL Araranguá","Confira os ganhadores"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🎁 ARARANGUÁ — a CDL realizou nesta quarta-feira (30), na sede da entidade e ao vivo no Instagram oficial, o sorteio do Natal Premiado 2026.\n\n"
"🛵 Foram 15 scooters elétricas e 10 bicicletas elétricas para os consumidores, vales-compras de R$ 300 para os vendedores premiados e R$ 15 mil para a empresa Fretta Home Center.\n"
"🏆 A lista completa dos ganhadores, com lojas e vendedores, está na matéria.\n\n"
"📸 CDL Araranguá/divulgação\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/ararangua-cdl-sorteio-natal-premiado-quarta-30-dezembro-16h-scooters-bikes.html\n\n"
"#Ararangua #CDLArarangua #NatalPremiado #ComercioLocal #PortalLivreSom #AMESC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Marcar: CDL Araranguá (confirmar @ no conector antes de publicar)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
