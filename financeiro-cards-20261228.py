from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
BASE=Path.home()/"workspace/portal-livresom"
capa=Image.open(BASE/"images/brasil-mundo-financeiro-b3-sede-sao-paulo-20261228-1900.webp").convert("RGB")
def F(t,bold=True):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,t)
def fundo(w,h):
 escala=max(w/capa.width,h/capa.height); im=capa.resize((int(capa.width*escala)+2,int(capa.height*escala)+2),Image.LANCZOS)
 x=(im.width-w)//2; y=(im.height-h)//2; im=im.crop((x,y,x+w,y+h)).filter(ImageFilter.GaussianBlur(7))
 d=ImageDraw.Draw(im,"RGBA"); d.rectangle([0,0,w,h],fill=(5,12,28,190)); return im,d
def centro(d,w,y,texto,tam,cor=(255,255,255),bold=True):
 d.text((w//2,y),texto,font=F(tam,bold),fill=cor,anchor="ma",stroke_width=2,stroke_fill=(0,0,0))
def card(w,h,linhas,arquivo):
 im,d=fundo(w,h)
 centro(d,w,60,"FINANCEIRO DO DIA · 19H",44,(255,209,26))
 centro(d,w,125,"SEGUNDA 28/12/2026",62)
 y=300 if h==1350 else 400
 for titulo,valor,detalhe in linhas:
  d.rounded_rectangle([70,y,w-70,y+230],radius=28,fill=(10,20,40,205),outline=(255,209,26,255),width=3)
  centro(d,w,y+25,titulo,40,(255,209,26)); centro(d,w,y+80,valor,64); centro(d,w,y+160,detalhe,34,(220,230,245),False)
  y+=265
 centro(d,w,h-110,"portal.livresom.com · Brasil e Mundo",36,(255,209,26))
 im.save(arquivo,quality=90); print(arquivo)
out=BASE/"instagram/financeiro-20261228-19h"; out.mkdir(parents=True,exist_ok=True)
cards=[
 [("DÓLAR COMERCIAL","R$ 5,6796","+0,57% após ataque dos EUA a Cuba"),("IBOVESPA","166.996,88 pts","+0,01% · estável nos 167 mil"),("EURO PTAX","R$ 6,0529","venda · −0,39% no dia")],
 [("LIBRA PTAX","R$ 7,2451","venda · −0,21%"),("CSN (CSNA3)","+5,72%","maior alta · venda na Alemanha"),("PETROBRAS (PETR4)","+1,44%","a R$ 41,63 · parque eólico BA")],
 [("PETRÓLEO BRENT","US$ 90,15","−0,7% · WTI US$ 79,89 (−1,3%)"),("OURO","US$ 3.607,50","−1,1% · dólar forte lá fora"),("BITCOIN","US$ 48,6 mil","abaixo de US$ 50 mil · Mt. Gox")],
 [("SELIC","13,75% ao ano","mantida pelo Copom em 9/12"),("FOCUS 2026","IPCA 5,21%","PIB 1,67% · 2027: IPCA 5,38%"),("AGENDA","até quarta (30)","último pregão do ano · ata do Fed")],
]
for i,c in enumerate(cards,1): card(1080,1350,c,out/f"card-{i}.jpg")
card(1080,1920,[("DÓLAR COMERCIAL","R$ 5,6796","+0,57% após ataque a Cuba"),("IBOVESPA","166.996,88 pts","+0,01% · estável"),("PETRÓLEO BRENT","US$ 90,15","−0,7% · ouro −1,1%"),("BITCOIN","US$ 48,6 mil","abaixo de US$ 50 mil")],out/"story.jpg")
