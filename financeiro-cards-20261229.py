from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
BASE=Path.home()/"workspace/portal-livresom"
capa=Image.open(BASE/"images/brasil-mundo-financeiro-b3-noite-sao-paulo-20261229-1900.webp").convert("RGB")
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
 centro(d,w,125,"TERÇA 29/12/2026",62)
 y=300 if h==1350 else 400
 for titulo,valor,detalhe in linhas:
  d.rounded_rectangle([70,y,w-70,y+230],radius=28,fill=(10,20,40,205),outline=(255,209,26,255),width=3)
  centro(d,w,y+25,titulo,40,(255,209,26)); centro(d,w,y+80,valor,64); centro(d,w,y+160,detalhe,34,(220,230,245),False)
  y+=265
 centro(d,w,h-110,"portal.livresom.com · Brasil e Mundo",36,(255,209,26))
 im.save(arquivo,quality=90); print(arquivo)
out=BASE/"instagram/financeiro-20261229-19h"; out.mkdir(parents=True,exist_ok=True)
cards=[
 [("DÓLAR COMERCIAL","R$ 5,6778","−0,03% · estável no penúltimo pregão"),("IBOVESPA","168.224,93 pts","+0,74% · Petrobras e Assaí"),("EURO PTAX","R$ 6,0546","venda · +0,03% no dia")],
 [("DESEMPREGO","5,0%","menor da história · IBGE"),("HAPVIDA / ASSAÍ","+6,71% / +4,26%","maiores altas do dia"),("MAGAZINE LUIZA","−19,76%","negou negociação com a JD")],
 [("PETRÓLEO BRENT","US$ 89,37","−0,87% · WTI US$ 78,93 (−1,2%)"),("OURO","US$ 3.620","cerca de +0,5% · proteção"),("BITCOIN","US$ 48 mil","abaixo de US$ 49 mil")],
 [("SELIC","13,75% ao ano","mantida pelo Copom em 9/12"),("IGP-M 2026","6,73%","dezembro: +0,43% · aluguéis"),("AGENDA","quarta (30)","último pregão do ano · ata do Fed")],
]
for i,c in enumerate(cards,1): card(1080,1350,c,out/f"card-{i}.jpg")
card(1080,1920,[("DÓLAR COMERCIAL","R$ 5,6778","−0,03% · estável"),("IBOVESPA","168.224,93 pts","+0,74% · Petrobras e Assaí"),("DESEMPREGO","5,0%","menor da história · IBGE"),("PETRÓLEO BRENT","US$ 89,37","−0,87% · ouro perto de US$ 3.620")],out/"story.jpg")
