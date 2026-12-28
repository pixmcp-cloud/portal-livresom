#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/1d/1d104aae203a216e687dac65e22d78eff5175fa5a4d875b6ebdc712c5d9bf0c9.jpg"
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
card("ARENA VERÃO GWP",["Balneário Gaivota · aulas gratuitas","Surf, futevôlei, vôlei, muay thai e zumba"],"card-01-capa-limpo.jpg")
card("ARENA DA PRAIA",["Orla, ao final da Terceira Avenida","Surf ter/qui 9h–10h30","Futevôlei seg/qua 16h30–17h30","Vôlei de praia seg/qua 17h30–18h30"],"card-02-limpo.jpg",foto=False)
card("TERCEIRA AVENIDA",["Perto da rótula / Jonatã Imóveis · ter/qui","Ginástica 3ª idade 17h15–18h","Muay thai 18h–19h · Zumba 18h–19h","Surf: WhatsApp (48) 99695-9813"],"card-03-limpo.jpg",foto=False)
card("ARENA VERÃO GWP",["Gaivota: aulas gratuitas","Surf (48) 99695-9813"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🏖️ BALNEÁRIO GAIVOTA — A Arena Verão GWP Empreendimentos tem aulas gratuitas na Temporada 2027, em dois pontos da cidade.\n\n"
"🌊 Arena da Praia (orla, final da Terceira Avenida): surf ter/qui 9h–10h30 · futevôlei seg/qua 16h30–17h30 · vôlei de praia seg/qua 17h30–18h30\n"
"🌴 Arena da Terceira Avenida (rótula/Jonatã Imóveis), ter/qui: ginástica 3ª idade 17h15–18h · muay thai 18h–19h · zumba 18h–19h\n"
"🏄 Inscrições do surf: WhatsApp (48) 99695-9813 — vagas limitadas\n\n"
"📍 Balneário Gaivota/SC\n📸 Arte oficial/divulgação\n✍️ Matéria do jornalista Jorge Pimentel\n@jorg.pimentel @prefeiturabalneariogaivota\n"
"#BalneárioGaivota #ArenaVerão #GWP #Esporte #Surf #AMESC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/balneario-gaivota-arena-verao-gwp-aulas-gratuitas-surf-futevolei-volei-muay-thai-zumba.html\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
