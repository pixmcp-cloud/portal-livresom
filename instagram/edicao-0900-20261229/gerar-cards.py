#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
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
def card(src,titulo,linhas,nome,W=1080,H=1350):
    im=cover(src,W,H) if src else Image.new("RGB",(W,H),(127,29,29))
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
palio=BASE/"images/sombrio-palio-vermelho-januaria-20261229-limpo.webp"
onibus=BASE/"images/ararangua-onibus-incendio-br-101-sanga-toca-20261229-limpo.webp"
card(palio,"SOMBRIO: PALIO FURTADO NA JANUÁRIA",["Fiat Palio vermelho, placas IJY0G59","Madrugada desta terça (29), por volta das 00h14","Viu o carro? Ligue 190"],"card-01-capa-limpo.jpg")
card(onibus,"ARARANGUÁ: ÔNIBUS PEGA FOGO NA BR-101",["33 ocupantes escaparam ilesos","Noite de segunda (28), na Sanga da Toca","Causa ainda sem confirmação oficial"],"card-02-limpo.jpg")
card(None,"SERVIÇO",["Palio IJY0G59: informações pelo 190","Emergência na rodovia: Bombeiros 193 · PRF 191","Matérias completas no site — link na bio"],"card-03-limpo.jpg")
card(palio,"SOMBRIO: PALIO FURTADO",["Placas IJY0G59 · Januária","Informações: 190"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🚗 SOMBRIO — Um Fiat Palio vermelho, de placas IJY0G59, foi furtado na madrugada desta terça-feira (29) na Januária, por volta das 00h14, segundo o Portal C1. O paradeiro seguia desconhecido. Quem tiver visto o carro deve avisar a Polícia Militar pelo 190, sem abordar o veículo.\n\n"
"🚌 ARARANGUÁ — Um ônibus da Lise Turismo com 33 ocupantes pegou fogo na noite de segunda-feira (28) na marginal da BR-101, na Sanga da Toca. Todos escaparam ilesos, segundo o 2Linhas. O ônibus seguia para Rivera, no Uruguai, e a causa do incêndio ainda não foi confirmada oficialmente.\n\n"
"📸 Imagens ilustrativas\n✍️ Matérias de Maikon Cristian — Portal LivreSom\nMatéria completa no site — link na bio\n"
"#Sombrio #Araranguá #BR101 #Segurança #AMESC #PortalLivreSom\n"
"Links: https://portal.livresom.com/noticias/sombrio-fiat-palio-vermelho-furtado-januaria-madrugada-terca-29-dezembro.html e https://portal.livresom.com/noticias/ararangua-onibus-lise-turismo-pega-fogo-br-101-33-ocupantes-ilesos.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
