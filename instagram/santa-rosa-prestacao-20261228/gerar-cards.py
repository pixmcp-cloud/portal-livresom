#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/56/56e36828016d32ecda1376fcd88dc0f5c181d9a578b1e1686c2d2119961f6dcb.jpg"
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
    im=cover(W,H) if foto else Image.new("RGB",(W,H),(10,42,94))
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
card("PRESTAÇÃO DE CONTAS 2026",["Santa Rosa do Sul · terça (29), 16h","Auditório da Prefeitura","R$ 10 milhões em ordens de serviço"],"card-01-capa-limpo.jpg")
card("ESTRADA BOA RURAL",["Etapa 1","Vila Bitencourt · Lageado · Peroba"],"card-02-limpo.jpg",foto=False)
card("PARQUE INDUSTRIAL",["Pavimentação","Construção de cinco pavilhões","Terça (29), 16h · Auditório da Prefeitura"],"card-03-limpo.jpg",foto=False)
card("PRESTAÇÃO DE CONTAS",["Santa Rosa do Sul · terça (29), 16h","R$ 10 milhões em ordens de serviço"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"\U0001F4CB SANTA ROSA DO SUL — A Prefeitura apresenta nesta terça (29), às 16h, no auditório da Prefeitura, a prestação de contas de 2026 e entrega R$ 10 milhões em ordens de serviço.\n\n"
"\U0001F69C Estrada Boa Rural, Etapa 1: Vila Bitencourt, Lageado e Peroba\n"
"\U0001F3ED Parque Industrial: pavimentação e construção de cinco pavilhões\n\n"
"\U0001F4CD Auditório da Prefeitura de Santa Rosa do Sul/SC\n\U0001F4F8 Arte oficial/divulgação\n✍️ Matéria da redação do Portal LivreSom\n@prefeiturasantarosadosul\n"
"#SantaRosaDoSul #PrestaçãoDeContas #EstradaBoaRural #ParqueIndustrial #AMESC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro.html\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
