from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
BASE=Path.home()/"workspace/portal-livresom"
OUT=BASE/"instagram/financeiro-20261231-19h"; OUT.mkdir(parents=True,exist_ok=True)
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def font(p,s): return ImageFont.truetype(p,s)
def bg(w,h):
    im=Image.open(BASE/".tmp-financeiro-20261231/capas/nyse.jpg").convert("RGB")
    sc=max(w/im.width,h/im.height); im=im.resize((int(im.width*sc)+1,int(im.height*sc)+1),Image.LANCZOS)
    x=(im.width-w)//2; y=(im.height-h)//2; im=im.crop((x,y,x+w,y+h)).filter(ImageFilter.GaussianBlur(18))
    dark=Image.new("RGB",(w,h),(4,20,45)); return Image.blend(im,dark,0.55)
def center(d,y,text,f,fill,w=1080):
    d.text(((w-d.textlength(text,font=f))/2,y),text,font=f,fill=fill)
def card(path,items,w=1080,h=1350,top=55):
    im=bg(w,h); d=ImageDraw.Draw(im,"RGBA")
    center(d,top,"FINANCEIRO DO DIA · 19H",font(B,44),(255,210,63),w)
    center(d,top+62,"QUINTA 31/12/2026",font(B,64),(255,255,255),w)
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
 ("B3 FECHADA HOJE (31)","DÓLAR R$ 5,73","+4,39% em 2026 · fechamento de quarta (30)"),
 ("IBOVESPA","168.104,04 pts","−0,07% quarta (30) · +4,33% em 2026"),
 ("EURO PTAX (VENDA)","R$ 6,0288","quarta (30) · libra perto de R$ 7,26")])
card(OUT/"card-2.jpg",[
 ("PETRÓLEO BRENT","US$ 90,33","dispara nesta quinta (31) · risco Irã"),
 ("PETRÓLEO WTI","US$ 80,70","cerca de +5,7% no dia"),
 ("OURO","US$ 3.585","cerca de +1,5% · busca por proteção")])
card(OUT/"card-3.jpg",[
 ("DOW JONES","49.517,98 pts","−0,89% no último pregão de 2026"),
 ("S&P 500","7.265,50 pts","−0,90% no dia · +6,1% no ano"),
 ("NASDAQ","24.493,16 pts","−0,96% no dia · +5,4% no ano")])
card(OUT/"card-4.jpg",[
 ("SELIC","13,75% ao ano","mantida pelo Copom em dezembro"),
 ("IPCA-15 DEZEMBRO","0,67% no mês","5,08% em 12 meses (IBGE, 23/12)"),
 ("BITCOIN","US$ 49,2 mil","abaixo de US$ 50 mil no fim da tarde")])
card(OUT/"story.jpg",[
 ("B3 FECHADA HOJE (31)","DÓLAR R$ 5,73","+4,39% em 2026 · fechamento de quarta (30)"),
 ("IBOVESPA","168.104,04 pts","−0,07% quarta (30) · +4,33% em 2026"),
 ("PETRÓLEO BRENT","US$ 90,33","dispara com risco de ataque ao Irã"),
 ("WALL STREET","S&P 500 −0,90%","Dow −0,89% · Nasdaq −0,96%")],h=1920,top=120)
