#!/usr/bin/env python3
"""30/12 15:10 Maikon: 8o Beach Summer Arroio do Silva."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/ararangua-coleta-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
def req(m,u,data=None):
    r=urllib.request.Request(u,method=m,data=json.dumps(data).encode() if data else None)
    r.add_header("Accept","application/vnd.github+json");r.add_header("X-GitHub-Api-Version","2022-11-28")
    if data: r.add_header("Content-Type","application/json")
    add_surrogate_to_request(r,"custom.github",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener().open(r,timeout=300) as x: return x.status,read_json_response(x)
    except urllib.error.HTTPError as e:
        try: return e.code,read_json_response(e)
        except Exception: return e.code,{}
def fetch(f,ref):
    st,c=req("GET",f"{API}/contents/{f}?ref={ref}");assert st==200,(f,st)
    if c.get("content"): return base64.b64decode(c["content"])
    st,b=req("GET",f"{API}/git/blobs/{c['sha']}");assert st==200,(f,st)
    return base64.b64decode(b["content"])
st,ref=req("GET",API+"/git/ref/heads/main");HEAD=ref["object"]["sha"];print("main base",HEAD)
(STAGE/"HEAD.txt").write_text(HEAD)
for f in ["noticias.json","fontes-links.json","home-audio.json","sitemap.xml","sitemap-news.xml","feed.xml"]:
    (STAGE/f).write_bytes(fetch(f,HEAD));print("remoto",f)
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w,h=im.size;lw=int(w*0.26);lh=int(logo.height*lw/logo.width)
    lg=logo.resize((lw,lh));pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150))
    d=ImageDraw.Draw(pill);d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150))
    im.paste(pill,(16,16),pill);im.paste(lg,(30,26),lg);return im
def inteiro_blur(src,W,Hh):
    esc=max(W/src.width,Hh/src.height)
    bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
    bg=bg.crop(((bg.width-W)//2,(bg.height-Hh)//2,(bg.width-W)//2+W,(bg.height-Hh)//2+Hh))
    fg=src.resize((W,int(W*src.height/src.width))) if src.width/src.height>=W/Hh else src.resize((int(Hh*src.width/src.height),Hh))
    bg.paste(fg,((W-fg.width)//2,(Hh-fg.height)//2));return bg
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#14532d,#166534);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(20,83,45,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#fde68a;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-galeria figure{margin:0}.pl-galeria img{width:100%;height:auto;border-radius:14px;display:block}'
'.pl-galeria figcaption{font-size:.85rem;opacity:.8;margin-top:6px}'
'@media(max-width:640px){.pl-servico-cards,.pl-galeria{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
slug="ararangua-coleta-lixo-2027-cinco-caminhoes-compactadores-administracao-direta"
fotos=[
 ("f1/f15932c6dee607cf7b6b3ec05ee9bca538535480417519f3ccb594ebe16049c6.jpg","ararangua-coleta-lixo-caminhao-20261230-limpo.webp","Caminhão compactador de coleta de lixo com a identidade do Município de Araranguá"),
 ("9d/9d5d179ce926653058af5897618161fcaa012c032b5821787050998fa7779d0d.jpg","ararangua-coleta-lixo-reuniao-1-20261230-limpo.webp","Reunião na Prefeitura de Araranguá sobre a coleta de lixo"),
 ("bb/bba43d7e8ffd48654088b9fc637cd5ca48c956a8b19eac5b69225d952dd49a28.jpg","ararangua-coleta-lixo-reuniao-2-20261230-limpo.webp","Reunião na Prefeitura de Araranguá sobre a coleta de lixo"),
 ("29/29db970ddbf617c4638985b905810c60b9936995eb4ffd5ff576a4de99097555.jpg","ararangua-coleta-lixo-reuniao-3-20261230-limpo.webp","Reunião na Prefeitura de Araranguá sobre a coleta de lixo"),
 ("01/01897722281bb8bb5be012f00a477a474b11a75be7d139f3c0ccdea4f5c54d58.jpg","ararangua-coleta-lixo-reuniao-4-20261230-limpo.webp","Reunião na Prefeitura de Araranguá sobre a coleta de lixo"),
 ("64/64ef3ad80dc0b530b6aef99558828807b44e1bb1552c2fc58d014cd7975ff9f0.jpg","ararangua-coleta-lixo-reuniao-5-20261230-limpo.webp","Reunião na Prefeitura de Araranguá sobre a coleta de lixo"),
]
for rel,nome,alt in fotos:
    im=Image.open(ML/rel).convert("RGB");print(nome,im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=86)
capa=fotos[0][1]; og="ararangua-coleta-lixo-caminhao-20261230-og-limpo.jpg"
im=Image.open(ML/fotos[0][0]).convert("RGB")
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("coleta" in d.get("titulo","").lower() and "ararangu" in d.get("titulo","").lower() and "2027" in d.get("titulo","") for d in dados),"duplicidade coleta"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "O Município de Araranguá assumirá a coleta de lixo em 2027. A decisão foi tomada pelo prefeito Cesar Cesa após anos consecutivos de descontentamento com os serviços prestados pela empresa terceirizada e reuniões realizadas nas últimas semanas com a comissão de secretários formada por Rony da Silva, João Inácio Barbosa, Sandro Ramos, Odilon Pietch e Fernanda Facin Rosso, além do procurador Daniel de Meneses, informou a Prefeitura.",
 "Para viabilizar a operação, o prefeito autorizou a compra de cinco caminhões compactadores com recursos próprios, que se juntarão aos dois que a Prefeitura já possui. A entrega dos novos caminhões está prevista para aproximadamente 90 dias.",
 "Com a aquisição autorizada, o secretário de Administração, Rony da Silva, e o secretário de Obras, Odilon Pietch, encaminham a formação das equipes e a readequação de rotas, dias e horários de coleta. O planejamento antecede a entrada em operação do serviço sob administração direta do município, prevista para 2027.",
 "Na transição, o atendimento à população segue com a empresa terceirizada até o final do contrato vigente. A coleta passa a ser executada diretamente pelo município no primeiro semestre de 2027.",
 "Para realizar a coleta, a Prefeitura lançará processo seletivo para a contratação de uma equipe de aproximadamente 45 funcionários.",
 "Com a frota própria, a administração municipal passa a responder pela estrutura física e pelas equipes que executam o serviço porta a porta, enquanto o destino do lixo permanece licitado.",
 "“Ter a administração direta dos equipamentos e das equipes de coleta dará maior autonomia na execução dos serviços prestados. Como o destino do lixo já está licitado, isso facilitará a prestação do serviço à comunidade”, afirmou o prefeito Cesar Cesa.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Araranguá. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-30","hora":"18:46",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Política · Araranguá · 30/12, 18:46","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Araranguá assume a coleta de lixo em 2027 e compra 5 novos caminhões compactadores",
 "subtitulo":"Município adquire cinco caminhões com recursos próprios, que se somam aos dois atuais; equipes e rotas começam a ser readequadas e a terceirizada segue até o fim do contrato",
 "resumo":"Araranguá assume a coleta de lixo em 2027: prefeito Cesar Cesa autorizou a compra de 5 caminhões compactadores com recursos próprios, além dos 2 existentes, entrega em cerca de 90 dias, processo seletivo para cerca de 45 funcionários e transição no primeiro semestre de 2027",
 "cidade":"Araranguá","cidade_key":"ararangua","cidades_keys":["ararangua"],
 "categoria":"Política","categoria_key":"politica",
 "imagem_credito":"Caminhão compactador com a identidade do Município de Araranguá. Imagem ilustrativa: Prefeitura de Araranguá/divulgação",
 "img_alt":"Caminhão compactador amarelo e azul de coleta de lixo com a identidade Município de Araranguá, Terra nossa, e a frase Cidade limpa é responsabilidade de todos",
 "fonte_nome":"Prefeitura de Araranguá, 30/12/2026",
 "fontes":[{"titulo":"Prefeitura de Araranguá — município assume a coleta de lixo em 2027 e adquire cinco caminhões compactadores","slug_curto":"ARARANGUA2026-09"}],
 "corpo":corpo}
audio(art["audio"],
 "Araranguá assume a coleta de lixo em dois mil e vinte e sete e compra cinco novos caminhões compactadores. "
 "A decisão foi tomada pelo prefeito Cesar Cesa após anos de descontentamento com a empresa terceirizada. Os cinco caminhões, comprados com recursos próprios, se juntam aos dois que a Prefeitura já possui, com entrega prevista para aproximadamente noventa dias. "
 "As equipes e as rotas de coleta começam a ser readequadas, e a Prefeitura lançará processo seletivo para contratar cerca de quarenta e cinco funcionários. A terceirizada segue até o fim do contrato vigente, e a coleta passa ao município no primeiro semestre de dois mil e vinte e sete, enquanto o destino do lixo permanece licitado. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Araranguá. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k")
dados.insert(1,art)
bloco=cards("🚛 Coleta de lixo de Araranguá em 2027",[
 ("📅 2027",["Município assume a coleta","Transição no 1º semestre"]),
 ("🚛 5 caminhões novos",["Compactadores, recursos próprios","Somam-se aos 2 atuais"]),
 ("⏳ Entrega",["Aproximadamente 90 dias"]),
 ("👥 Processo seletivo",["Equipe de cerca de","45 funcionários"]),
 ("🔄 Transição",["Terceirizada segue até","o fim do contrato vigente"]),
 ("♻️ Destino do lixo",["Permanece licitado"]),
])
galeria=CSS+'<h2 class="pl-servico-titulo">📸 Reunião na Prefeitura</h2><div class="pl-galeria">'+''.join(
 f'<figure><img src="/images/{n}" alt="{a}" loading="lazy"><figcaption>{a}. Foto: Prefeitura de Araranguá/divulgação</figcaption></figure>'
 for _,n,a in fotos[1:])+'</div>'
pagina=gp.render_artigo(art,dados)
ancora="<p>O Município de Araranguá assumirá"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
if "Fontes" in pagina:
    idx=pagina.rfind("Fontes")
    ini=max(pagina.rfind("<h2",0,idx),pagina.rfind("<div",0,idx))
    pagina=pagina[:ini]+galeria+pagina[ini:]
else:
    pagina=pagina.replace("</article>",galeria+"</article>",1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "ARARANGUA2026-09" in pagina and "Cesar Cesa" in pagina and "imagem ilustrativa" in pagina.lower()
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(STAGE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((STAGE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(STAGE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
assert "ARARANGUA2026-09" not in fl["links"], list(fl["links"])[-5:]
fl["links"]["ARARANGUA2026-09"]={"criado":"2026-12-30","materia":slug,
 "titulo":art["fontes"][0]["titulo"],
 "url":"https://ararangua.sc.gov.br/pagina-14454/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte ARARANGUA2026-09 registrada",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,30,18,46,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T18:46:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
limite=agora-timedelta(hours=48)
blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S)
vistos,manter,removidos=set(),[],[]
for b in blocos:
    loc=re.search(r"<loc>([^<]+)</loc>",b).group(1)
    dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
    if loc in vistos or dt<limite or dt>agora+timedelta(minutes=10):
        removidos.append(loc);continue
    vistos.add(loc);manter.append(b)
cab=sn[:sn.find("  <url>")]
(STAGE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(STAGE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap-news manter",len(manter),"removidos",len(removidos))
