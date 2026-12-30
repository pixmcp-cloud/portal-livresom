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
FOTO=ML/"07/076dbbe8ebbde250fa35f239652f95e3505ea24c804664e3f1125b3760d1b55e.jpg"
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
card(FOTO,"CLARA, 5 ANOS, NO SERVIÇO DO ALTAR",["Deficiência visual, formação de coroinhas","Forquilhinha · 27 de dezembro"],"card-01-capa-limpo.jpg")
card(FOTO,"PRIMEIRA NA DIOCESE",["Primeira criança com deficiência visual","na formação para servir ao altar","Levantamento apura se é a primeira do Estado"],"card-02-limpo.jpg")
card(FOTO,"ARROIO DO SILVA 31 ANOS",["Solenidade, parabéns e IRA!","Praça Central lotada · terça (29)"],"card-01-capa-limpo.jpg")
card(ML/"27/27cae01f7e86a5cd9e4c4149100afcf97aad5d1f551b4120593264a5ad9f59bd.jpg","A NOITE DE ANIVERSÁRIO",["19h30 Ruan Machado","20h30 solenidade oficial","21h30 show nacional IRA!"],"card-02-limpo.jpg")
card(ML/"93/9362c72fe81c0a7d36e098cfc348b43114dcfe2239759c6e9afcfa60d608e19f.jpg","PROGRAMAÇÃO ATÉ DOMINGO",["30/12 Jeito Louco · Réveillon 31/12","Shows, ginástica na praia","03/01 Beach Summer carros antigos"],"card-03-limpo.jpg")
card(FOTO,"ARROIO DO SILVA 31 ANOS",["IRA! lotou a Praça Central","Terça-feira (29)"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🎂 BALNEÁRIO ARROIO DO SILVA — 31 anos de emancipação com solenidade oficial, o tradicional parabéns e show nacional da banda IRA!, que lotou a Praça Central nesta terça (29).\n\n"
"🎤 Ruan Machado abriu a noite às 19h30, a solenidade foi às 20h30 e o IRA! subiu ao palco às 21h30.\n"
"📅 A programação segue: 30/12 Jeito Louco, Réveillon com Jonas & Thiago, pirotécnico e Matusa, e até domingo (3) com ginástica na praia e o 8º Beach Summer.\n\n"
"📸 Prefeitura de Balneário Arroio do Silva/divulgação\n✍️ Matéria da redação do Portal LivreSom\n"
"#BalnearioArroioDoSilva #ArroioDoSilva31Anos #IRA #Reveillon #SulDeSC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/balneario-arroio-silva-31-anos-29-dezembro-show-ira-praca-central.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
