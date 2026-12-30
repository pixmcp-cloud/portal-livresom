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
FOTO=ML/"d2/d2f123669968f6b739c14107b8995065195e9e853512609a71242b201714cce5.jpg"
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

card(FOTO,"R$ 40 MILHÕES EM 2026",["Santa Rosa do Sul encerra o ano","com investimentos e novas obras"],"card-01-capa-limpo.jpg")
card(FOTO,"8,17 KM DE ASFALTO",["Estrada Boa Rural","Vila Bitencourt · Lageado · Peroba"],"card-02-limpo.jpg")
card(FOTO,"2027: R$ 19,5 MILHÕES",["Calçadas, ciclovia, lagoa","cancha de laço e iluminação"],"card-03-limpo.jpg")
card(FOTO,"R$ 40 MILHÕES EM 2026",["Santa Rosa do Sul","Prestação de contas"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"📊 SANTA ROSA DO SUL — o município encerrou 2026 com cerca de R$ 40 milhões em investimentos, apresentados na prestação de contas de terça-feira (29), conduzida pelo prefeito Almides Roberg Silva da Rosa.\n\n"
"🛣️ Foram assinadas ordens do Estrada Boa Rural para pavimentar 8,17 km entre Vila Bitencourt, Lageado e Peroba, investimento de aproximadamente R$ 7 milhões, metade do Governo de SC e metade do município.\n"
"🔭 Para 2027, a previsão é de cerca de R$ 19,5 milhões em obras e ações.\n\n"
"📸 Prefeitura de Santa Rosa do Sul/divulgação\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro.html\n\n"
"#SantaRosaDoSul #PrestacaoDeContas #EstradaBoaRural #PortalLivreSom #AMESC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Marcar: @prefeiturasantarosadosul (confirmar no conector antes de publicar)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
