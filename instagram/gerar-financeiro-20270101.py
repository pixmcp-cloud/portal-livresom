from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
BASE=Path.home()/"workspace/portal-livresom"
OUT=BASE/"instagram/financeiro-20270101-19h"; OUT.mkdir(parents=True,exist_ok=True)
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(p,s): return ImageFont.truetype(p,s)
def bg(w,h):
    im=Image.open(BASE/".tmp-financeiro-20270101/capas/petroleo.jpg").convert("RGB")
    sc=max(w/im.width,h/im.height); im=im.resize((int(im.width*sc)+1,int(im.height*sc)+1),Image.LANCZOS)
    x=(im.width-w)//2; y=(im.height-h)//2; im=im.crop((x,y,x+w,y+h)).filter(ImageFilter.GaussianBlur(18))
    dark=Image.new("RGB",(w,h),(4,20,45)); return Image.blend(im,dark,0.55)
def center(d,y,text,f,fill,w=1080):
    d.text(((w-d.textlength(text,font=f))/2,y),text,font=f,fill=fill)
def card(path,items,w=1080,h=1350,top=55):
    im=bg(w,h); d=ImageDraw.Draw(im,"RGBA")
    center(d,top,"FINANCEIRO DO DIA · 19H",font(B,44),(255,210,63),w)
    center(d,top+62,"SEXTA 01/01/2027",font(B,64),(255,255,255),w)
    y=top+175; bh=(h-y-110)//len(items)-24
    for titulo,valor,sub in items:
        d.rounded_rectangle([60,y,w-60,y+bh],radius=28,fill=(7,27,58,235),outline=(255,210,63),width=3)
        center(d,y+26,titulo,font(B,42),(255,210,63),w)
        vf=font(B,72)
        while d.textlength(valor,font=vf)>w-180: vf=font(B,vf.size-4)
        center(d,y+82,valor,vf,(255,255,255),w)
        sf=font(R,36)
        while d.textlength(sub,font=sf)>w-160: sf=font(R,sf.size-2)
        center(d,y+bh-62,sub,sf,(220,232,255),w)
        y+=bh+24
    center(d,h-72,"portal.livresom.com · Brasil e Mundo",font(B,36),(255,210,63),w)
    im.save(path,quality=90); print(path,im.size)
card(OUT/"card-1.jpg",[
 ("FERIADO, SEM PREGÃO","DÓLAR R$ 5,73","último fechamento, quarta (30) · +4,39% em 2026"),
 ("IBOVESPA","168.104,04 pts","−0,07% quarta (30) · +4,33% em 2026"),
 ("EURO PTAX (VENDA)","R$ 6,0288","quarta (30) · libra perto de R$ 7,26")])
card(OUT/"card-2.jpg",[
 ("SALÁRIO MÍNIMO NOVO","R$ 1.743","já vale hoje (1º) · +R$ 122 sobre 2026"),
 ("PETRÓLEO BRENT","US$ 90,26","+5,62% na quinta (31) · pressão nos combustíveis"),
 ("PETRÓLEO WTI","US$ 80,64","+4,16% na quinta (31)")])
card(OUT/"card-3.jpg",[
 ("OURO","US$ 3.575,71","+1,54% na quinta (31) · busca por proteção"),
 ("BITCOIN","US$ 49.318,94","−1,25% no dia · −43,64% em 2026"),
 ("SELIC","13,75% ao ano","mantida pelo Copom · próxima decisão 27/01")])
card(OUT/"card-4.jpg",[
 ("IPCA (NOVEMBRO)","4,82% em 12 meses","0,36% no mês · IBGE"),
 ("IGP-M 2026","6,73% no ano","0,43% em dezembro · FGV"),
 ("BANCOS E B3","VOLTAM SEGUNDA (4)","Pix e aplicativos funcionam no feriado")])
card(OUT/"story.jpg",[
 ("FERIADO, SEM PREGÃO","DÓLAR R$ 5,73","último fechamento, quarta (30)"),
 ("IBOVESPA","168.104,04 pts","−0,07% quarta (30) · +4,33% em 2026"),
 ("SALÁRIO MÍNIMO","R$ 1.743","novo piso já vale hoje (1º)"),
 ("PETRÓLEO BRENT","US$ 90,26","+5,62% na quinta (31)")],h=1920,top=120)
