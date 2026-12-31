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
FOTO=ML/"86/86f94ef3e247a3d5dea58a05ad0cadcf6045f67e86569c0958056eb7d82d446f.jpg"
def card(titulo,linhas,nome,W=1080,H=1350):
    im=cover(FOTO,W,H); d=ImageDraw.Draw(im,"RGBA")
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
card("POSSE DA MESA DIRETORA",["Segunda-feira, 4 de janeiro · 19h","Câmara de Araranguá · biênio 2027/2028"],"card-01-capa-limpo.jpg")
card("PAULINHO SOUZA PRESIDENTE",["Carlos da Funerária e Neno Fontoura, vices","Alternância na vice-presidência em 2028"],"card-02-limpo.jpg")
card("RETORNO EM 11 DE JANEIRO",["Atendimento das 7h às 13h até 31/01","Sessões ordinárias começam em 01/02"],"card-03-limpo.jpg")
card("POSSE DA MESA DIRETORA",["Segunda-feira, 4 de janeiro · 19h","Confira no Portal"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🏛️ ARARANGUÁ — a Câmara de Vereadores realizará na segunda-feira, 4 de janeiro, às 19h, a sessão solene de posse da nova Mesa Diretora do biênio 2027/2028.\n\n"
"👤 Presidente: Pedro Paulo de Souza, o Paulinho Souza (MDB).\n"
"👥 Vices: Carlos da Funerária (Republicanos) e Neno Fontoura (PSD), com alternância na vice-presidência em 2028.\n"
"✍️ Secretários: Douglas Michels (PP) e Samuel Duarte Nunes, o Samuca (União Brasil).\n\n"
"🕖 O atendimento administrativo retorna em 11 de janeiro, de segunda a sexta, das 7h às 13h até 31 de janeiro. As sessões ordinárias começam em 1º de fevereiro, às 19h, no Plenário Altícimo Tournier.\n\n"
"📸 Câmara de Araranguá/divulgação\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/ararangua-camara-horario-especial-janeiro-2027-portaria-074-posse-mesa-diretora.html\n\n"
"#Ararangua #CamaraDeArarangua #MesaDiretora #PortalLivreSom #AMESC #SulSC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Marcar: @camaraararangua\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
