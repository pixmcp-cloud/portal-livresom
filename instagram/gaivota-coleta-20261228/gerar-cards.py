#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent; OUT.mkdir(parents=True,exist_ok=True)
SRC=BASE.parent/"user/media_library/image/1f/1f85be4b9b711fe9caf5a32a947e4f2fade8357fde02d84d2f649a9e38bae030.jpg"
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
card("COLETA REFORÇADA",["Balneário Gaivota no fim de ano","3 caminhões · 40 toneladas por dia"],"card-01-capa-limpo.jpg")
card("COMO FICA O SERVIÇO",["Terceiro caminhão em terceiro turno","Além dos 3 dias normais de cada rota","Não para: chuva ou feriado","Atrasos pontuais podem ocorrer, mas o caminhão passa"],"card-02-limpo.jpg",foto=False)
card("PLANTÃO SAMAE",["(48) 7602-8154","Dúvidas e informações","Média de 40 toneladas coletadas por dia"],"card-03-limpo.jpg",foto=False)
card("COLETA REFORÇADA",["Gaivota: 3 caminhões no fim de ano","Plantão SAMAE (48) 7602-8154"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🗑️ BALNEÁRIO GAIVOTA — A coleta de lixo está reforçada neste final de ano: três caminhões, com terceiro turno além dos três dias normais de cada rota, e média de 40 toneladas coletadas por dia.\n\n"
"🌧️ O serviço não para, mesmo com chuva ou feriado. Atrasos pontuais podem ocorrer, mas o caminhão passa.\n"
"☎️ Plantão do SAMAE: (48) 7602-8154\n\n"
"📍 Balneário Gaivota/SC\n📸 Arquivo SAMAE\n✍️ Matéria do jornalista Jorge Pimentel\n@jorg.pimentel @prefeiturabalneariogaivota\n"
"#BalneárioGaivota #ColetaDeLixo #SAMAE #Serviço #AMESC #PortalLivreSom\n"
"Link story: https://portal.livresom.com/noticias/balneario-gaivota-coleta-lixo-reforcada-fim-ano-tres-caminhoes-40-toneladas-dia.html\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
