#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/cd/cd9341c156e7b32b36dbff37043cf6908a62beb2bdf81eac02f8f3562eef1423.jpg"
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
    im=cover(W,H) if foto else Image.new("RGB",(W,H),(6,95,70))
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
card("VERÃO EM TIMBÉ DO SUL",["Cachoeiras, cânions e paleotocas","Natureza e aventura nas férias"],"card-01-capa-limpo.jpg")
card("ÁGUAS CRISTALINAS",["Poço do Caixão · Cascata do Padre","Poço do Violão · Cachoeira da Cortina","Cânion Rio Fortuna e corredeiras"],"card-02-limpo.jpg",foto=False)
card("PLANEJE SUA VISITA",["turismo.timbedosul.sc.gov.br","@euamotimbe · Secretaria (48) 99180-1605","BR-285 pavimentada"],"card-03-limpo.jpg",foto=False)
card("VERÃO EM TIMBÉ DO SUL",["Cachoeiras, cânions e paleotocas","(48) 99180-1605"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"\U0001F33F TIMBÉ DO SUL — O verão no município é convite para viver a natureza: montanhas, águas cristalinas, cachoeiras e cânions para descanso e aventura nas férias.\n\n"
"\U0001F4A7 Balneário Poço do Caixão · Cascata do Padre · Poço do Violão · Cachoeira da Cortina · Cânion Rio Fortuna\n"
"\U0001F97E Trilhas do Cânion Rio Fortuna e do Portal do Palmiro, paleotocas, asa-delta, balão, rapel, escalada e trekking com condutores capacitados\n"
"\U0001F3D5️ Cabanas, pousadas, hostel e camping · BR-285 (Serra da Rocinha) pavimentada\n"
"\U0001F4DE Planeje: turismo.timbedosul.sc.gov.br · @euamotimbe · Secretaria de Turismo (48) 99180-1605\n\n"
"\U0001F4CD Timbé do Sul/SC\n\U0001F4F8 Prefeitura de Timbé do Sul/divulgação\n✍️ Matéria da redação do Portal LivreSom\n@euamotimbe @prefeituratimbedosul\n"
"#TimbéDoSul #Turismo #Verão #Cachoeiras #CânionRioFortuna #Natureza #AMESC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/timbe-do-sul-verao-natureza-cachoeiras-canions-turismo-ferias.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
