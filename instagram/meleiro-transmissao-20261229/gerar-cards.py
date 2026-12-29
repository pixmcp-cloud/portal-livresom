#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/f2/f2094984643386453a37289c18c7d8203733cf811f329df206eea50667fe7bc8.jpg"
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
    im=cover(W,H) if foto else Image.new("RGB",(W,H),(30,58,138))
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
card("MELEIRO: TRANSMISSÃO DE CARGO",["Prefeito Nino passa o comando","ao vice Jonas por 30 dias","Segunda, 04/01/2027 · 10h"],"card-01-capa-limpo.jpg",foto=False)
card("SEGUNDA, 04/01/2027 · 10H",["Gabinete do Prefeito","Prefeitura de Meleiro","Solenidade aberta à comunidade"], "card-02-limpo.jpg",foto=False)
card("30 DIAS NO EXECUTIVO",["Anderson Scarduelli, o Nino (PL)","Jonas Costa Ostetto (Progressistas)","Autoridades e lideranças convidadas"],"card-03-limpo.jpg",foto=False)
card("MELEIRO: TRANSMISSÃO DE CARGO",["Segunda, 04/01/2027 · 10h","Gabinete do Prefeito"],"story-limpo.jpg",1080,1920,foto=False)
(OUT/"legenda.txt").write_text(
"\U0001F3DB️ MELEIRO — O prefeito Anderson Scarduelli, o Nino (PL), transmite temporariamente o cargo ao vice-prefeito Jonas Costa Ostetto (Progressistas), que ficará à frente da Prefeitura pelos próximos 30 dias.\n\n"
"\U0001F4C5 Segunda-feira, 4 de janeiro de 2027\n\U0001F551 Às 10h\n\U0001F4CD Gabinete do Prefeito — Prefeitura de Meleiro\n\n"
"A solenidade é aberta à comunidade, com autoridades e lideranças convidadas.\n\n"
"\U0001F4CD Meleiro/SC\n\U0001F4F8 Prefeitura de Meleiro/divulgação\n✍️ Matéria da redação do Portal LivreSom\n@prefeiturameleiro\n"
"#Meleiro #Política #PrefeituraDeMeleiro #AMESC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/meleiro-transmissao-cargo-prefeito-nino-vice-jonas-30-dias-4-janeiro.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
