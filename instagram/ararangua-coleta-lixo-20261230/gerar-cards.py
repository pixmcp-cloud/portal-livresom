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
FOTO=ML/"f1/f15932c6dee607cf7b6b3ec05ee9bca538535480417519f3ccb594ebe16049c6.jpg"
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

card(FOTO,"COLETA DE LIXO 2027",["Araranguá assume o serviço","Administração direta do município"],"card-01-capa-limpo.jpg")
card(FOTO,"5 CAMINHÕES NOVOS",["Compactadores, recursos próprios","Somam-se aos 2 atuais · entrega ~90 dias"],"card-02-limpo.jpg")
card(FOTO,"CERCA DE 45 VAGAS",["Processo seletivo para a equipe","Transição no 1º semestre de 2027"],"card-03-limpo.jpg")
card(FOTO,"COLETA DE LIXO 2027",["Araranguá assume o serviço","Confira no Portal"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🚛 ARARANGUÁ — o município assumirá a coleta de lixo em 2027, com administração direta. A decisão do prefeito Cesar Cesa veio após anos de descontentamento com a empresa terceirizada.\n\n"
"✅ Foram autorizados 5 novos caminhões compactadores, comprados com recursos próprios, que se somam aos 2 atuais. A entrega está prevista para aproximadamente 90 dias.\n"
"👥 A Prefeitura lançará processo seletivo para cerca de 45 funcionários, e as equipes e rotas já começam a ser readequadas. A terceirizada segue até o fim do contrato, com a transição no primeiro semestre de 2027. O destino do lixo permanece licitado.\n\n"
"📸 Prefeitura de Araranguá/divulgação (imagem ilustrativa)\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/ararangua-coleta-lixo-2027-cinco-caminhoes-compactadores-administracao-direta.html\n\n"
"#Ararangua #ColetaDeLixo #LimpezaUrbana #PortalLivreSom #AMESC #SulSC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Marcar: @prefeituraararangua\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
