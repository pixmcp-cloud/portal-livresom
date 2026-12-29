#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/d8/d8af0211e029b36dc998a7121f9eb732f84e74a2ddd634e1867cf484892b774f.jpg"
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
card("SOMBRIO 73 ANOS",["Emancipação político-administrativa","Quarta-feira (30) · Lei Estadual nº 133/1953"],"card-01-capa-limpo.jpg")
card("HISTÓRIA",["Tropeiros, figueiras e influência luso-açoriana","Instalado em 4 de abril de 1954"],"card-02-limpo.jpg",foto=False)
card("SOMBRIO HOJE",["Mais de 32 mil habitantes","Furnas, Lagoa de Sombrio e BR-101"],"card-03-limpo.jpg",foto=False)
card("SOMBRIO 73 ANOS",["Quarta-feira (30)","Uma história que atravessa gerações"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🎂 SOMBRIO 73 ANOS — O município completa nesta quarta-feira (30) seus 73 anos de emancipação político-administrativa. Criado pela Lei Estadual nº 133, de 30 de dezembro de 1953, desmembrou-se de Araranguá e foi instalado em 4 de abril de 1954.\n\n"
"🌳 História de povos indígenas, tropeiros e das sombras das grandes figueiras, com forte influência luso-açoriana, agricultura, comércio, confecções e mais de 32 mil habitantes, entre as Furnas e a Lagoa de Sombrio.\n\n"
"📍 Sombrio/SC\n📸 Arte oficial da Prefeitura de Sombrio/divulgação, enviada pela assessoria Potyra\n✍️ Matéria da redação do Portal LivreSom, com informações da Prefeitura de Sombrio via assessoria Potyra\n@prefeituradesombrio @agislainecunha\n"
"#Sombrio #73Anos #Emancipação #AMESC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/sombrio-73-anos-emancipacao-quarta-30-dezembro-historia-geracoes.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
