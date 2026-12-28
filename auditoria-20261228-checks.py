import json,re,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
B=Path(__file__).resolve().parent
d=json.loads((B/"noticias.json").read_text())
print("registros",len(d),"alpha1",d[0]["slug"])
recent=[x for x in d if x.get("data","")>="2026-12-26"]
print("ultimas48h(26-28/12)",len(recent))
# capas repetidas recent + audio field
print("capas repetidas recent",[k for k,v in Counter(x.get("imagem") for x in recent).items() if v>1])
print("sem audio recent",[x["slug"] for x in recent if not x.get("audio")])
# travas + player count in recent html
old=["Ouça esta notícia","Usar leitura do aparelho","Recomeçar"]; raw=["&lt;style","&lt;div","&lt;h2"]
bad=[]
for x in recent:
 p=B/"noticias"/(x["slug"]+".html")
 if not p.exists(): bad.append((x["slug"],"SEM HTML")); continue
 h=p.read_text(errors="ignore")
 hits=[m for m in old+raw if m in h]
 pa=h.count("portal:audio")
 if hits or pa!=1: bad.append((x["slug"],hits,"portal:audio="+str(pa)))
print("travas/player problemas",bad)
# OG dims recent
og=Counter()
for x in recent:
 p=B/"noticias"/(x["slug"]+".html")
 if p.exists():
  m=re.search(r'og:image:width" content="(\d+)"',p.read_text(errors="ignore")); m2=re.search(r'og:image:height" content="(\d+)"',p.read_text(errors="ignore"))
  og[(m.group(1) if m else "?",m2.group(1) if m2 else "?")]+=1
print("OG dims recent",dict(og))
# feed/rss
feed=(B/"feed.xml").read_text(); titles=re.findall(r"<item>.*?<title>(.*?)</title>",feed,re.S)
print("feed itens",len(titles),"primeira",titles[0][:90] if titles else None)
print("feed tem brasil-mundo slug?", "brasil-e-mundo" in feed)
for f in ["sitemap.xml","sitemap-news.xml"]:
 locs=re.findall(r"<loc>(.*?)</loc>",(B/f).read_text())
 print(f,len(locs),"dup",len(locs)-len(set(locs)),"primeiras",locs[:2])
# footer date index
idx=(B/"index.html").read_text()
print("rodape atualizado",re.findall(r"Conteúdo atualizado em[^<]*",idx)[:2])
print("GA4 index",idx.count("G-"),len(re.findall(r"googletagmanager",idx)))
print("alpha no index", "telemensagem-alpha" in idx, "Fixado" in idx)
# horoscopo
ha=json.loads((B/"horoscopo-audio.json").read_text()); print("horoscopo-audio keys", {k:(len(v) if isinstance(v,(list,dict)) else v) for k,v in ha.items()})
hh=(B/"horoscopo.html").read_text(); print("horoscopo datas", "28/12/2026" in hh, "29/12/2026" in hh, "Madame Astra" in hh, "Compartilhar no Status" in hh)
# anuncie precos
an=(B/"anuncie.html").read_text(); print("anuncie R$",an.count("R$"),"Ver preço",an.count("Ver preço"))
# publicidade vencidos
pub=json.loads((B/"publicidade.json").read_text())
print("publicidade tipo",type(pub).__name__, len(pub) if hasattr(pub,'__len__') else '')
s=json.dumps(pub,ensure_ascii=False)
print("publicidade datas",sorted(set(re.findall(r"202[67]-\d\d-\d\d",s)))[:20])
# servicos validade: extract dates mentions
for f in ["utilidade.html","praias-mares-transito.html","agenda.html","shows.html"]:
 h=(B/f).read_text(errors="ignore"); txt=re.sub(r"<[^>]+>"," ",h)
 dates=sorted(set(re.findall(r"\b\d{2}/\d{2}(?:/202[67])?\b",txt)))
 print(f,"datas",dates[:25])
# municipal pages
import glob
print("cidades html",sorted(Path(p).name for p in glob.glob(str(B/"cidades/*.html")))[:25])
# live checks
def live(url):
 try:
  r=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15","Cache-Control":"no-cache"})
  with urllib.request.urlopen(r,timeout=30) as x:
   body=x.read(200000); return x.status,x.headers.get("Content-Type"),len(body),body
 except Exception as e: return str(e),None,0,b""
for u in ["https://portal.livresom.com/?audit=20261228","https://portal.livresom.com/horoscopo.html?audit=20261228","https://portal.livresom.com/feed.xml","https://portal.livresom.com/sitemap-news.xml","https://portal.livresom.com/utilidade.html","https://portal.livresom.com/shows.html","https://portal.livresom.com/agenda.html","https://portal.livresom.com/praias-mares-transito.html","https://portal.livresom.com/anuncie.html"]:
 st,ct,n,_=live(u); print("LIVE",u,st,ct,n)
# live covers+audio recent (HEAD via GET range-ish, read small)
fails=[]
for x in recent[:20]:
 for kind,url in [("capa","https://portal.livresom.com/"+x["imagem"].lstrip("/")),("audio","https://portal.livresom.com/audios/"+x["audio"].lstrip("/")) if x.get("audio") else (None,None)]:
  if not url: continue
  st,ct,n,_=live(url)
  if st!=200: fails.append((x["slug"],kind,st,url))
print("live capa/audio falhas (20 recentes)",fails)
# live article mobile content check most recent
x=d[1]; st,ct,n,body=live(f"https://portal.livresom.com/noticias/{x['slug']}.html?audit=20261228")
t=body.decode("utf-8","ignore"); print("LIVE materia recente",x["slug"],st,"portal:audio",t.count("portal:audio"),"travas",[m for m in old+raw if m in t])
