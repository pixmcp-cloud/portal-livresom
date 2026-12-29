#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/1c/1c32da329e5f67e28349a997b09672bfce68f33b302ad19504f9e816479b0bbe.jpg"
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
    im=cover(W,H) if foto else Image.new("RGB",(W,H),(127,29,29))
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
card("RIO MÃE LUZIA",["Bombeiros fazem limpeza preventiva nas margens do rio","Nova Veneza · segunda-feira (28)"],"card-01-capa-limpo.jpg")
card("O QUE FOI RETIRADO",["Galhos e vegetação acumulada","Materiais que dificultavam o fluxo da água"],"card-02-limpo.jpg",foto=False)
card("PREVENÇÃO",["Evitar obstruções em chuva intensa","Auxiliar o escoamento natural do rio"],"card-03-limpo.jpg",foto=False)
card("RIO MÃE LUZIA",["Limpeza preventiva dos Bombeiros","Nova Veneza · segunda (28)"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🚒 NOVA VENEZA — O Corpo de Bombeiros realizou nesta segunda-feira (28) uma limpeza manual nas margens do Rio Mãe Luzia, com a retirada de galhos, vegetação acumulada e outros materiais que poderiam dificultar o fluxo da água.\n\n"
"🌧️ A ação previne obstruções, especialmente em períodos de chuva intensa, reduz o risco de acúmulo de água e auxilia o escoamento natural do rio.\n\n"
"📍 Rio Mãe Luzia, Nova Veneza/SC\n📸 Corpo de Bombeiros/divulgação\n✍️ Matéria da redação do Portal LivreSom\n@cbmsc.17bbm @cbmscoficial\n"
"#NovaVeneza #RioMãeLuzia #Bombeiros #Prevenção #SulDeSC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/nova-veneza-bombeiros-limpeza-preventiva-margens-rio-mae-luzia-segunda-28-dezembro.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
