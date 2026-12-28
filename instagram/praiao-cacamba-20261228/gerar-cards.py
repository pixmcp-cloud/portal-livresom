#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/5b/5b57241a3cd2eaf40ff246c845c003f8de7ac25a9d388a1534c490689bea52e3.jpg"
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def font(sz,bold=True):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(p,sz)
        except: pass
    return ImageFont.load_default()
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
    d.rectangle([0,H-560,W,H],fill=(0,0,0,205))
    lw=int(W*0.34);lh=int(logo.height*lw/logo.width);lg=logo.resize((lw,lh))
    d.rounded_rectangle([24,24,lw+52,lh+44],16,fill=(0,0,0,160));im.paste(lg,(38,34),lg)
    y=H-520
    for ln in wrap(d,titulo,font(58),W-90):
        d.text((45,y),ln,font=font(58),fill=(255,210,63));y+=68
    y+=14
    for linha in linhas:
        for ln in wrap(d,linha,font(40,False),W-90):
            d.text((45,y),ln,font=font(40,False),fill=(255,255,255));y+=50
        y+=8
    d.text((45,H-58),"@portallivresom · portal.livresom.com",font=font(30),fill=(255,255,255))
    im.save(OUT/nome,quality=88);print(nome,im.size)
card("PRAIÃO DA CAÇAMBA",["Rodada de domingo (27): 4 jogos e 22 gols","Taça Manoel Mota · Copa Casa do Pintor"],"card-01-capa-limpo.jpg")
card("RESULTADOS DE DOMINGO",["Boralá 4x1 Cipó City (veteranos)","Cipó City 3x2 Erechim (livre)","Pinheirinho 7x1 Colona Preta (livre)","Unidos Santa Luzia 3x2 Amigos da Barranca (veteranos)"],"card-02-limpo.jpg",foto=False)
card("PRÓXIMA RODADA · 10/01",["13h45 Amigos Santa Luzia x Boralá","15h Hey Pai x Amigos Cleitinho","16h Amigos Will x Garrincha","17h Amigos Bereta x Amigos da Barranca"],"card-03-limpo.jpg",foto=False)
card("PRAIÃO DA CAÇAMBA",["Pinheirinho goleia por 7 a 1","Confira todos os resultados no Portal"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"⚽ PRAIÃO DA CAÇAMBA — Rodada movimentada neste domingo (27) pelo campeonato praiano da Praia da Caçamba, Taça Manoel Mota e Copa Casa do Pintor: 4 jogos e 22 gols.\n\n"
"🏆 Veteranos: Boralá 4x1 Cipó City · Unidos da Santa Luzia 3x2 Amigos da Barranca\n"
"🏆 Livre: Cipó City 3x2 Erechim · Pinheirinho FC 7x1 Colona Preta\n"
"⭐ Destaques: Maykon Curió, Alexandro e Popoca\n"
"📅 Próxima rodada: domingo, 10/01, a partir das 13h45\n\n"
"📍 Praião da Caçamba, Balneário Arroio do Silva/SC\n📸 Divulgação da organização\n✍️ Matéria da redação do Portal LivreSom\n@maciel.esportes\n"
"#PraiãoDaCaçamba #FutebolDeAreia #ArroioDoSilva #Esporte #AMESC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/arroio-do-silva-praiao-cacamba-rodada-domingo-resultados-proxima-10-janeiro.html\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
