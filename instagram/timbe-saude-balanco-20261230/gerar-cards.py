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
FOTO=OUT/"fonte-oficial-prefeitura.jpg"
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

card(FOTO,"SAÚDE DE TIMBÉ DO SUL",["Balanço de dezembro","Retorna segunda-feira, 04/01/2027"],"card-01-capa-limpo.jpg")
card(FOTO,"DEZEMBRO EM NÚMEROS",["454 transportados em 88 viagens","237 doses de vacinas aplicadas"],"card-02-limpo.jpg")
card(FOTO,"FARMÁCIA E FALTAS",["1.342 pacientes · 2.150 receitas","178 faltas: avise com antecedência"],"card-03-limpo.jpg")
card(FOTO,"SAÚDE DE TIMBÉ DO SUL",["Balanço de dezembro","Retorna segunda-feira, 04/01/2027"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🏥 TIMBÉ DO SUL — a Secretaria Municipal de Saúde encerrou nesta quarta-feira (30/12) as atividades de 2026 e apresentou o balanço de dezembro. O retorno será na segunda-feira, 04/01/2027.\n\n"
"🚐 Foram 454 pacientes e acompanhantes transportados em 88 viagens, 88 atendimentos odontológicos, 21 pediátricos, 344 de fisioterapia, 29 nutricionais e 102 psicológicos.\n"
"💉 Também foram 237 doses de vacinas aplicadas, 1.342 pacientes atendidos na Farmácia Municipal (2.150 receitas) e 426 exames e consultas agendados pelo CISAMREC.\n"
"⚠️ O balanço registra 178 faltas. Quem não puder comparecer deve avisar com antecedência, para a vaga atender outra pessoa.\n\n"
"📸 Prefeitura de Timbé do Sul/divulgação (foto de arquivo)\n✍️ Matéria da redação do Portal LivreSom\n"
"Matéria completa 👇\nhttps://portal.livresom.com/noticias/timbe-do-sul-saude-balanco-dezembro-encerra-30-retorna-4-janeiro.html\n\n"
"#TimbeDoSul #Saude #Balanco #PortalLivreSom #AMESC\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Marcar: @prefeituratimbedosul\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
