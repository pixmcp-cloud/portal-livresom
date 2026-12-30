#!/usr/bin/env python3
"""30/12 00:08 Maikon: Arroio do Silva 31 anos desfecho + programacao. Atualiza mesma URL."""
import base64,json,re,subprocess,sys,urllib.request,urllib.error
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageFont
BASE=Path.home()/"workspace/portal-livresom"; ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/arroio31-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request,read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m,u,data=None):
 r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
 r.add_header("Accept","application/vnd.github+json");r.add_header("X-GitHub-Api-Version","2022-11-28")
 if data:r.add_header("Content-Type","application/json")
 add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
 try:
  with urllib.request.build_opener().open(r,timeout=300) as x:return x.status,read_json_response(x)
 except urllib.error.HTTPError as e:
  try:return e.code,read_json_response(e)
  except Exception:return e.code,{}
def fetch(f,ref):
 st,c=req("GET",f"{API}/contents/{f}?ref={ref}");assert st==200,(f,st)
 if c.get("content"):return base64.b64decode(c["content"])
 st,b=req("GET",f"{API}/git/blobs/{c['sha']}");assert st==200
 return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main");HEAD=ref["object"]["sha"];print("main",HEAD)
(STAGE/"HEAD.txt").write_text(HEAD)
slug="balneario-arroio-silva-31-anos-29-dezembro-show-ira-praca-central"
for f in ["noticias.json","fontes-links.json","home-audio.json",f"noticias/{slug}.html"]:
 (STAGE/Path(f).name).write_bytes(fetch(f,HEAD));print("remoto",f)
dados=json.loads((STAGE/"noticias.json").read_text())
art=[d for d in dados if d["slug"]==slug][0]
assert "Jeito Louco" not in json.dumps(art,ensure_ascii=False),"ja atualizado"
print("catalogo",len(dados),"alpha",dados[0]["slug"])
# images: capa IRA multidao 07, galeria 73 solenidade,27 parabens,93 IRA palco
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
 w,h=im.size;lw=int(w*0.26);lh=int(logo.height*lw/logo.width);lg=logo.resize((lw,lh))
 pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150));d=ImageDraw.Draw(pill)
 d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150));im.paste(pill,(16,16),pill);im.paste(lg,(30,26),lg);return im
def inteiro(src,W,H):
 esc=max(W/src.width,H/src.height);bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
 bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
 fg=src.resize((W,int(W*src.height/src.width))) if src.width/src.height>=W/H else src.resize((int(H*src.width/src.height),H))
 bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2));return bg
fotos={"capa":"07/076dbbe8ebbde250fa35f239652f95e3505ea24c804664e3f1125b3760d1b55e.jpg",
"solenidade":"73/73410bd7f9d320c10b855be9d9e9c6e5913dc2cbc6e8923a5ffd2985c0f0c3eb.jpg",
"parabens":"27/27cae01f7e86a5cd9e4c4149100afcf97aad5d1f551b4120593264a5ad9f59bd.jpg",
"ira":"93/9362c72fe81c0a7d36e098cfc348b43114dcfe2239759c6e9afcfa60d608e19f.jpg"}
capa="balneario-arroio-silva-31-anos-ira-multidao-20261229-limpo.webp";og="balneario-arroio-silva-31-anos-ira-multidao-20261229-og-limpo.jpg"
im=Image.open(ML/fotos["capa"]).convert("RGB");print("capa src",im.size)
timbra(inteiro(im,1200,800)).save(BASE/"images"/capa,quality=88)
timbra(inteiro(im,1200,630)).save(BASE/"images"/og,quality=90)
gal={}
for k in ("solenidade","parabens","ira"):
 src=Image.open(ML/fotos[k]).convert("RGB");nome=f"balneario-arroio-silva-31-anos-{k}-20261229-limpo.webp"
 timbra(inteiro(src,1200,800)).save(BASE/"images"/nome,quality=88);gal[k]=nome;print(k,src.size)
# audio v4 so fato novo
mp3=BASE/f"audios/{slug}-v4.mp3"
if not mp3.exists():
 texto=("Atualização do Portal LivreSom. Balneário Arroio do Silva celebrou trinta e um anos de emancipação na noite desta terça-feira, dia vinte e nove, "
 "com solenidade oficial, o tradicional parabéns e show nacional da banda Ira, que lotou a Praça Central. "
 "A programação começou às sete e meia da noite com Ruan Machado, teve a solenidade às oito e meia e o Ira às nove e meia. "
 "O prefeito Jorge Luiz Freitas destacou as conquistas construídas por muitas pessoas e o compromisso de cuidar das pessoas e construir um futuro cada vez melhor. "
 "A festa continua: nesta quarta, dia trinta, Jeito Louco às dez da noite. No Réveillon, Jonas e Thiago, show pirotécnico e Banda Matusa. "
 "E a programação segue até domingo, dia três de janeiro, com ginástica na praia e o oitavo Beach Summer, encontro de carros antigos. "
 "Narração: repórter do Portal LivreSom.")
 bruto=mp3.with_name(".bruto-"+mp3.name)
 x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice","avocado_v2:vdc_5723_pt_br_2324b424"],input=texto,capture_output=True,text=True,timeout=900)
 print(x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
 y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
 assert y.returncode==0,y.stderr[:400];bruto.unlink()
print("audio",mp3.stat().st_size)
# catalog update
art["titulo"]="Balneário Arroio do Silva comemora 31 anos com solenidade, parabéns e show nacional do IRA!"
art["subtitulo"]="Comemoração nesta terça (29) reuniu o público na Praça Central lotada; programação de verão segue até domingo (3), com Réveillon e Beach Summer"
art["resumo"]="Arroio do Silva 31 anos: solenidade, parabéns e IRA! lotando a Praça Central nesta terça (29); programação segue até 3 de janeiro"
art["imagem"]=capa;art["img_w"]=1200;art["img_h"]=800
art["imagem_credito"]="Show nacional da banda IRA! lotou a Praça Central nos 31 anos de Balneário Arroio do Silva. Foto: Prefeitura de Balneário Arroio do Silva/divulgação"
art["img_alt"]="Multidão à noite em frente ao palco principal durante o show da banda IRA! nos 31 anos de Balneário Arroio do Silva"
art["label"]="Cultura · Balneário Arroio do Silva · 23/12, 16:45 · atualizado às 00:08 de 30/12"
art["audio"]=f"{slug}-v4.mp3"
if not any(f["slug_curto"]=="ARROIO31ANOS2026-03" for f in art.get("fontes",[])):
 art.setdefault("fontes",[]).append({"titulo":"Prefeitura de Balneário Arroio do Silva — 31 anos: solenidade, parabéns, show do IRA! e programação até 03/01, 29/12/2026","slug_curto":"ARROIO31ANOS2026-03"})
novo=("Atualização — 30/12 às 00:08: Balneário Arroio do Silva celebrou na noite desta terça-feira (29) os 31 anos de emancipação, com solenidade oficial, o tradicional canto de “Parabéns pra Você” e show nacional da banda IRA!, que lotou a Praça Central. Moradores, autoridades e visitantes participaram da noite de valorização da história do município. "
"A programação começou às 19h30, com show de Ruan Machado. Às 20h30, o palco central recebeu a solenidade de aniversário, e às 21h30 o IRA! levou música e animação ao público. "
"“É uma alegria e uma grande responsabilidade fazer parte da história de Balneário Arroio do Silva. São 31 anos de conquistas, construídos por muitas pessoas que acreditaram no potencial da cidade. Seguimos com o compromisso de trabalhar pelo desenvolvimento do município, cuidar das pessoas e construir um futuro cada vez melhor para todos. Tenho muito orgulho de fazer parte dessa trajetória”, ressaltou o prefeito Jorge Luiz Freitas. "
"A comemoração representa mais do que uma data no calendário: celebra a história construída, as conquistas alcançadas e as perspectivas de crescimento. Ao longo dos anos, o município consolidou sua vocação turística, tornando-se um dos destinos procurados do litoral sul catarinense, especialmente na temporada de verão, com belezas naturais, extensa faixa de areia, hospitalidade e programação diversificada. A programação dos próximos dias está nos cards abaixo.")
art["corpo"]=[novo]+[c for c in art["corpo"] if not c.startswith("Atualização — 29/12 às 21h")]
# move to position 1 (after Alpha) like fresh update? keep ordem; insert after alpha
dados.remove(art);dados.insert(1,art)
(STAGE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n")
# page edit
s=(STAGE/f"{slug}.html").read_text()
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#065f46,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(6,95,70,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{margin:18px 0}.pl-galeria img{width:100%;border-radius:16px}.pl-galeria figcaption{font-size:.9rem;opacity:.8;margin-top:6px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def card(t,l):return f'<div class="pl-servico-card"><b>{t}</b><span>'+"<br>".join(l)+'</span></div>'
bloco=CSS+'<h2 class="pl-servico-titulo">🎂 31 anos de Balneário Arroio do Silva — terça-feira (29)</h2><div class="pl-servico-cards">'
bloco+=card("🎤 19h30",["Show de Ruan Machado","Palco central"])
bloco+=card("🏛️ 20h30",["Solenidade oficial","Parabéns pra Você"])
bloco+=card("🎸 21h30",["Show nacional IRA!","Praça Central lotada"])
bloco+='</div><h2 class="pl-servico-titulo">📅 Programação dos próximos dias</h2><div class="pl-servico-cards">'
bloco+=card("🎶 Quarta 30/12",["22h — Show Jeito Louco"])
bloco+=card("🎆 Quinta 31/12 · Réveillon",["21h30 — Jonas &amp; Thiago · Palco Principal","23h59 — Show pirotécnico","00h20 — Banda Matusa · Palco Principal"])
bloco+=card("🎵 Sexta 01/01",["20h — Música na Praça · Palco 2","22h30 — Banda Três &amp; Um · Palco Principal"])
bloco+=card("🏖️ Sábado 02/01",["9h — Início da ginástica na praia","20h — Música na Praça · Palco 2","22h30 — Elton &amp; Everton · Palco Principal"])
bloco+=card("🚗 Domingo 03/01",["9h — 8º Beach Summer, encontro de carros antigos · Praça Central","18h — Música na Praça · Palco 2"])
bloco+='</div>'
bloco+=f'<p>{novo}</p>'
for k,alt,leg in [("solenidade","Autoridades e convidados no palco durante a solenidade dos 31 anos","Solenidade oficial dos 31 anos no palco central."),
("parabens","Prefeito e convidados aplaudindo o bolo de aniversário de 31 anos","O tradicional parabéns pelos 31 anos de emancipação."),
("ira","Banda IRA! no palco diante da multidão na Praça Central","Show nacional do IRA! lotou a Praça Central.")]:
 bloco+=f'<figure class="pl-galeria"><img src="/images/{gal[k]}" alt="{alt}" loading="lazy"><figcaption>{leg} Foto: Prefeitura de Balneário Arroio do Silva/divulgação</figcaption></figure>'
# insert before first existing servico style or first corpo p
idx=s.find('<style>.pl-servico-cards')
if idx<0:
 idx=s.find('<p>Atualização')
assert idx>0,idx
s=s[:idx]+bloco+s[idx:]
# cover/og/title/audio/fontes
s=re.sub(r'(<meta name="portal:audio" content=")[^"]+(")',rf'\g<1>/audios/{slug}-v4.mp3\g<2>',s,count=1)
s=s.replace(art.get("_old",""),"")
# og image replace any images/... in og:image
s=re.sub(r'(<meta property="og:image" content="https://portal\.livresom\.com/images/)[^"]+(")',rf'\g<1>{og}\g<2>',s,count=1)
s=re.sub(r'(<meta name="twitter:image" content="https://portal\.livresom\.com/images/)[^"]+(")',rf'\g<1>{og}\g<2>',s,count=1)
s=re.sub(r'<title>[^<]*</title>',f'<title>{art["titulo"]} — Portal LivreSom</title>',s,count=1)
if "ARROIO31ANOS2026-03" not in s:
 # insert into Fontes block before closing of fontes list: find fonte.livresom.com/ARROIO31ANOS2026-02 line
 m=re.search(r'(<li[^>]*>.*?ARROIO31ANOS2026-02.*?</li>)',s,re.S)
 if m:
  s=s[:m.end()]+'<li><a href="https://fonte.livresom.com/ARROIO31ANOS2026-03" target="_blank" rel="nofollow noopener">Prefeitura de Balneário Arroio do Silva — 31 anos: solenidade, parabéns, show do IRA! e programação até 03/01, 29/12/2026</a></li>'+s[m.end():]
 else:
  print("WARN fontes li nao achado")
for marca in ("Ouça esta notícia","&lt;style","&lt;div","inteligência artificial"):
 assert marca not in s,marca
assert s.count('name="portal:audio"')==1
assert "Jeito Louco" in s and "Beach Summer" in s
(STAGE/f"{slug}.html").write_text(s);print("pagina",len(s))
# home-audio + fontes-links
ha=json.loads((STAGE/"home-audio.json").read_text())
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{slug}-v4.mp3"}
(STAGE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n");print("home-audio",ha[slug])
fl=json.loads((STAGE/"fontes-links.json").read_text())
if "ARROIO31ANOS2026-03" not in fl["links"]:
 fl["links"]["ARROIO31ANOS2026-03"]={"criado":"2026-12-30","materia":slug,"titulo":art["fontes"][-1]["titulo"],"url":"https://www.arroiodosilva.sc.gov.br/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n");print("fontes",len(fl["links"]))
print("OK staging")
