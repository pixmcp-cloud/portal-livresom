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
FOTO=ML/"8c/8cacc9c2128a9642b4cd208fd1f7e789bbf39242c9f5ce59624b98dee00c73de.jpg"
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

card(FOTO,"ESPUMANTES GOETHE",["Primeira Denominação de Origem","de vinhos de Santa Catarina"],"card-01-capa-limpo.jpg")
card(FOTO,"15 RÓTULOS APROVADOS",["Banca de dezembro aprovou todos","Espumantes foram a maioria"],"card-02-limpo.jpg")
card(FOTO,"NATURE A DOCE: A ESCALA",["Nature até 3 g/l · Brut 8–15 g/l","Doçura também depende da acidez"],"card-03-limpo.jpg")
card(FOTO,"ESPUMANTES GOETHE",["Vindima de 8 a 31 de janeiro","Oito vinícolas participantes"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🍾 ESPUMANTES GOETHE — os Vales da Uva Goethe, no Sul de SC, têm a primeira Denominação de Origem de vinhos do Estado (2025), depois da Indicação Geográfica de 2012.\n\n"
"✅ Na banca de análise sensorial de dezembro, os 15 rótulos avaliados foram aprovados para o selo da DO, com os espumantes como maioria.\n"
"🏷️ A sommelière Luiza Mazon explica a escala de açúcar do rótulo — Nature até 3 g/l, Extra Brut 3–8, Brut 8–15, Sec 15–20, Demi-sec 20–60 e Doce acima de 60 — e por que a percepção de doçura também depende da acidez.\n"
"🍇 De 8 a 31 de janeiro, a XIX Vindima Goethe reúne oito vinícolas na época da colheita.\n\n"
"📸 ProGoethe/divulgação\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/sul-sc-espumantes-goethe-denominacao-origem-vindima-janeiro.html\n\n"
"#EspumanteGoethe #ValesDaUvaGoethe #VindimaGoethe #SulSC #PortalLivreSom #AMESC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
