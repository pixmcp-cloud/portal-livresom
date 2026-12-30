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
    esc=max(W/im.width,H/im.height);im=im.resize((int(im.width*esc)+2,int(im.height*esc)+2))
    return im.crop(((im.width-W)//2,(im.height-H)//2,(im.width-W)//2+W,(im.height-H)//2+H))
def wrap(d,text,f,maxw):
    words,lines,cur=text.split(),[],""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur);cur=w
    if cur: lines.append(cur)
    return lines
FOTO=ML/"f6/f6acd3f138455242bba82c444c5c83710a08a4e63be2db58df42649d09fb4f9f.jpg"
def card(src,titulo,linhas,nome,W=1080,H=1350):
    im=cover(src,W,H)
    d=ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,H-500,W,H],fill=(0,0,0,205))
    lw=int(W*0.34);lh=int(logo.height*lw/logo.width);lg=logo.resize((lw,lh))
    d.rounded_rectangle([24,24,lw+52,lh+44],16,fill=(0,0,0,160));im.paste(lg,(38,34),lg)
    y=H-460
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
card(FOTO,"WHATSAPP EM CLIMA DE 2027",["Animações de Ano Novo no Android e iPhone","Confetes e neve direto na conversa"],"card-01-capa-limpo.jpg")
card(FOTO,"CHUVA DE CONFETES",["Toque e segure numa mensagem","Reaja com o emoji de lança-confetes","Globo de discoteca e 2027 no topo"],"card-02-limpo.jpg")
card(FOTO,"NEVE NA TELA",["Envie o floco de neve sozinho no chat","Todos na conversa veem o efeito","Atualize o app: chega em lotes"],"card-03-limpo.jpg")
card(FOTO,"WHATSAPP 2027",["Confetes e neve na conversa","Efeito temporário de Ano Novo"],"story-limpo.jpg",1080,1920)
(OUT/"legenda.txt").write_text(
"🎉 WHATSAPP EM CLIMA DE 2027 — O mensageiro liberou animações festivas de Ano Novo para Android e iPhone, direto nas conversas individuais e em grupo.\n\n"
"🎊 Chuva de confetes: toque e segure numa mensagem e reaja com 🎉 — confetes tomam a tela, com globo de discoteca e o número 2027 no topo.\n"
"❄️ Neve: envie ❄️ sozinho no chat e os flocos caem do topo da conversa. Todos os participantes veem o efeito em tempo real.\n"
"📱 Atualize o aplicativo na Google Play Store ou na App Store: a ativação chega em lotes pelo servidor e o recurso é temporário, até a primeira semana de janeiro.\n\n"
"✍️ Matéria da redação do Portal LivreSom — Brasil e Mundo\n"
"#WhatsApp #AnoNovo2027 #Reveillon #Tecnologia #Android #iPhone #PortalLivreSom\n"
"Link story: https://portal.livresom.com/brasil-e-mundo/whatsapp-animacoes-ano-novo-2027-confetes-neve-android-iphone.html\n"
"Conta: SOMENTE @portallivresom (conta maior; menor só emergência)\n"
"Comentário fixado exato: https://portal.livresom.com essas e outras noticias no Portal LivreSom\n",encoding="utf-8")
print("legenda ok")
