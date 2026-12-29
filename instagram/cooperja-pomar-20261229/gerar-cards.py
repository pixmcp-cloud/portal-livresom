#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/f9/f977cf6f59d890ee3010f02d0fda76f472098ae472eb353ad4daddd79a59dfcc.jpg"
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def font(sz,bold=True):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try: return ImageFont.truetype(p,sz)
    except: return ImageFont.load_default()
def cover(W,H):
    im=Image.open(SRC).convert("RGB")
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
def card(titulo,linhas,nome,W=1080,H=1350,foto=True):
    im=cover(W,H) if foto else Image.new("RGB",(W,H),(20,83,45))
    d=ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,H-620,W,H],fill=(0,0,0,205))
    lw=int(W*0.34);lh=int(logo.height*lw/logo.width);lg=logo.resize((lw,lh))
    d.rounded_rectangle([24,24,lw+52,lh+44],16,fill=(0,0,0,160));im.paste(lg,(38,34),lg)
    y=H-580
    for ln in wrap(d,titulo,font(56),W-90):
        d.text((45,y),ln,font=font(56),fill=(255,210,63));y+=66
    y+=12
    for linha in linhas:
        for ln in wrap(d,linha,font(39,False),W-90):
            d.text((45,y),ln,font=font(39,False),fill=(255,255,255));y+=49
        y+=6
    d.text((45,H-58),"@portallivresom · portal.livresom.com",font=font(30),fill=(255,255,255))
    im.save(OUT/nome,quality=88);print(nome,im.size)
card("POMAR COOPERJA",["Produtores de maracujá e pitaia reunidos","Jacinto Machado · balanço da safra 2026"],"card-01-capa-limpo.jpg")
card("MARACUJÁ · 9/12",["Encontro no auditório da Sede Administrativa da Cooperja","Resultados, desafios e planejamento"],"card-02-limpo.jpg",foto=False)
card("PITAIA · 17/12",["Mesmo local, mesma proposta de avaliação","Estratégias para o ciclo produtivo de 2027"],"card-03-limpo.jpg",foto=False)
card("POMAR COOPERJA",["Maracujá 9/12 · Pitaia 17/12","Balanço 2026 e planejamento 2027"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"\U0001F348 JACINTO MACHADO — O Pomar Cooperja reuniu produtores de maracujá e de pitaia em dois encontros de final de ano, no auditório da Sede Administrativa da Cooperja.\n\n"
"\U0001F7E1 Maracujá: 9 de dezembro\n"
"\U0001F335 Pitaia: 17 de dezembro\n"
"\U0001F4CA Balanços das safras de 2026, resultados e desafios avaliados e estratégias alinhadas para o ciclo produtivo de 2027, com orientações de manejo e boas práticas de produção.\n\n"
"\U0001F4CD Jacinto Machado/SC\n\U0001F4F8 Cooperja/divulgação\n✍️ Matéria da redação do Portal LivreSom\n@cooperja.oficial\n"
"#JacintoMachado #Cooperja #PomarCooperja #Maracujá #Pitaia #Fruticultura #AMESC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/jacinto-machado-pomar-cooperja-produtores-maracuja-pitaia-balanco-safra-2026.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
