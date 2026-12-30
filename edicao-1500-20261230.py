#!/usr/bin/env python3
"""30/12 15h edicao executa coletor itens 1023 e 1025 (1024 ja publicado 14:33, 1026 apurar)."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
STAGE=Path("/tmp/edicao-1500-staging"); STAGE.mkdir(exist_ok=True)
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
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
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
TMP=BASE/".tmp-edicao-1500-20261230"
arts=[]
# 1023 Arroio Celesc
slug1="balneario-arroio-silva-celesc-quatro-equipes-prontidao-reveillon-pontos-apoio"
capa1="balneario-arroio-silva-celesc-equipes-reveillon-20261230-limpo.webp"; og1="balneario-arroio-silva-celesc-equipes-reveillon-20261230-og-limpo.jpg"
im=Image.open(TMP/"media-generation-foto-jornal-stica-realista-hor-0-7551a61f-b606-4c42-9f35-cefdeb3ba6d7.webp").convert("RGB")
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa1,quality=86)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og1,quality=88)
corpo1=[
 "Quem passar a virada do ano em Balneário Arroio do Silva contará com reforço no atendimento de energia elétrica. A Celesc terá quatro equipes de prontidão para possíveis ocorrências na rede elétrica durante as celebrações de fim de ano, informou a Prefeitura nesta quarta-feira (30).",
 "Os pontos de apoio serão Arroio do Silva lado Norte, Arroio do Silva lado Sul, Comunidade de Ilhas e Morro dos Conventos. As equipes ficam mobilizadas do meio-dia de quinta-feira, 31 de dezembro, até o fim do dia 1º de janeiro.",
 "Segundo a Prefeitura, a iniciativa busca dar mais agilidade ao atendimento e proporcionar mais segurança e tranquilidade a moradores, turistas e visitantes durante a virada do ano. O aviso não informa um telefone ou canal específico para registrar ocorrências nesta operação.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."]
art1={"slug":slug1,"data":"2026-12-30","hora":"15:00","imagem":capa1,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","label":"Serviço · Balneário Arroio do Silva · 30/12, 15:00","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug1+".mp3",
 "titulo":"Balneário Arroio do Silva: Celesc terá quatro equipes de prontidão no Réveillon; veja os pontos de apoio",
 "subtitulo":"Equipes ficam mobilizadas do meio-dia de quinta-feira (31) até o fim de 1º de janeiro, com apoio no Arroio lado Norte e lado Sul, Ilhas e Morro dos Conventos",
 "resumo":"Celesc terá quatro equipes de prontidão no Réveillon em Balneário Arroio do Silva, do meio-dia de 31 de dezembro ao fim de 1º de janeiro; pontos de apoio no Arroio Norte e Sul, Ilhas e Morro dos Conventos",
 "cidade":"Balneário Arroio do Silva","cidade_key":"arroio-do-silva","cidades_keys":["arroio-do-silva"],
 "categoria":"Serviço","categoria_key":"servico",
 "imagem_credito":"Equipe de manutenção elétrica em rua litorânea. Imagem ilustrativa",
 "img_alt":"Dois eletricistas uniformizados ao lado de caminhonete branca de manutenção elétrica em rua litorânea ao entardecer",
 "fonte_nome":"Prefeitura de Balneário Arroio do Silva, 30/12/2026",
 "fontes":[{"titulo":"Prefeitura de Balneário Arroio do Silva — Celesc reforça atendimento para o Réveillon com quatro equipes de prontidão","slug_curto":"CELESC2026-25"}],
 "corpo":corpo1,
 "_bloco":cards("⚡ Celesc no Réveillon — Balneário Arroio do Silva",[
  ("🕛 Quando",["Do meio-dia de quinta-feira, 31/12","Até o fim de sexta-feira, 01/01"]),
  ("👷 Quatro equipes",["De prontidão para ocorrências","na rede elétrica"]),
  ("📍 Pontos de apoio",["Arroio do Silva — lado Norte","Arroio do Silva — lado Sul","Comunidade de Ilhas","Morro dos Conventos"])]),
 "_ancora":"<p>Quem passar a virada",
 "_audio_texto":("Balneário Arroio do Silva: a Celesc terá quatro equipes de prontidão no Réveillon. "
  "As equipes ficam mobilizadas do meio-dia de quinta-feira, trinta e um de dezembro, até o fim do dia primeiro de janeiro, para possíveis ocorrências na rede elétrica durante as celebrações de fim de ano. "
  "Os pontos de apoio serão Arroio do Silva lado Norte, Arroio do Silva lado Sul, Comunidade de Ilhas e Morro dos Conventos. "
  "Segundo a Prefeitura, a iniciativa busca mais agilidade no atendimento e mais segurança e tranquilidade para moradores, turistas e visitantes na virada do ano. "
  "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."),
 "_og":og1,"_fonte_url":"https://www.instagram.com/p/DhlI4BXhlsk/"}
# 1025 Passo de Torres abafadores
slug2="passo-de-torres-reveillon-abafadores-ruido-ambulancia-campo-beira-mar-bellatorres"
capa2="passo-de-torres-reveillon-abafadores-ruido-20261230-limpo.webp"; og2="passo-de-torres-reveillon-abafadores-ruido-20261230-og-limpo.jpg"
im=Image.open(TMP/"media-generation-foto-jornal-stica-realista-hor-0-3c26065f-bbd6-4eb4-94fb-4b8e27cd3c82.webp").convert("RGB")
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa2,quality=86)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og2,quality=88)
corpo2=[
 "A chegada de 2027 em Passo de Torres terá uma ação de cuidado e inclusão. Durante o Réveillon, a Secretaria Municipal de Saúde vai disponibilizar abafadores de ruído para pessoas com sensibilidade auditiva, informou a Prefeitura nesta quarta-feira (30).",
 "Quem precisar do equipamento poderá procurá-lo diretamente na ambulância que estará no evento, no Campo à Beira-Mar Bellatorres. A programação começa às 23h de quinta-feira, 31 de dezembro, com show da Banda Indústria Nacional.",
 "Segundo a Prefeitura, a iniciativa é para que mais pessoas possam participar da celebração e aproveitar a virada do ano com conforto e segurança. O aviso não informa a quantidade de abafadores disponíveis.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Passo de Torres. Narração: repórter do Portal LivreSom."]
art2={"slug":slug2,"data":"2026-12-30","hora":"15:00","imagem":capa2,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","label":"Saúde · Passo de Torres · 30/12, 15:00","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug2+".mp3",
 "titulo":"Passo de Torres: Réveillon terá abafadores de ruído para quem tem sensibilidade auditiva; veja onde retirar",
 "subtitulo":"Equipamento ficará na ambulância do evento, no Campo à Beira-Mar Bellatorres; programação começa às 23h de quinta-feira (31), com a Banda Indústria Nacional",
 "resumo":"Réveillon de Passo de Torres terá abafadores de ruído para pessoas com sensibilidade auditiva, na ambulância do Campo à Beira-Mar Bellatorres; festa começa às 23h de 31 de dezembro",
 "cidade":"Passo de Torres","cidade_key":"passo-de-torres","cidades_keys":["passo-de-torres"],
 "categoria":"Saúde","categoria_key":"saude",
 "imagem_credito":"Abafadores de ruído em evento de Réveillon à beira-mar. Imagem ilustrativa",
 "img_alt":"Pessoa segurando abafadores de ruído coloridos perto de ambulância em festa de Réveillon à beira-mar",
 "fonte_nome":"Prefeitura de Passo de Torres, 30/12/2026",
 "fontes":[{"titulo":"Prefeitura de Passo de Torres — Secretaria de Saúde disponibilizará abafadores de ruído no Réveillon","slug_curto":"PASSO2026-01"}],
 "corpo":corpo2,
 "_bloco":cards("🎧 Réveillon inclusivo — Passo de Torres",[
  ("📍 Onde retirar",["Na ambulância do evento","Campo à Beira-Mar Bellatorres"]),
  ("🕚 Quando",["Quinta-feira, 31/12","Programação a partir das 23h"]),
  ("🎤 Show",["Banda Indústria Nacional"]),
  ("🎧 Para quem",["Pessoas com sensibilidade auditiva"])]),
 "_ancora":"<p>A chegada de 2027",
 "_audio_texto":("Passo de Torres: o Réveillon terá abafadores de ruído para quem tem sensibilidade auditiva. "
  "Durante a festa, a Secretaria Municipal de Saúde vai disponibilizar os equipamentos, que poderão ser procurados diretamente na ambulância do evento, no Campo à Beira-Mar Bellatorres. "
  "A programação começa às vinte e três horas de quinta-feira, trinta e um de dezembro, com show da Banda Indústria Nacional. "
  "Segundo a Prefeitura, a iniciativa é para que mais pessoas participem da celebração com conforto e segurança. "
  "Redação do Portal LivreSom, com informações da Prefeitura de Passo de Torres. Narração: repórter do Portal LivreSom."),
 "_og":og2,"_fonte_url":"https://www.instagram.com/p/DhlLFeqTl_C/"}
arts=[art1,art2]
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
slugs={d["slug"] for d in dados}
for a in arts: assert a["slug"] not in slugs, a["slug"]
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max=max(d.get("ordem",0) for d in dados)
for i,a in enumerate(arts): a["ordem"]=ordem_max+1+i
for a in arts: audio(a["audio"],a["_audio_texto"],"avocado_v2:vdc_5723_pt_br_2324b424")
# insert after Alpha: Passo first? ordem feed: mais recente primeiro; both 15:00, Arroio then Passo
dados[1:1]=arts
for a in arts:
    bloco=a.pop("_bloco"); ancora=a.pop("_ancora"); a.pop("_audio_texto"); og=a.pop("_og"); fonte_url=a.pop("_fonte_url")
    pagina=gp.render_artigo(a,dados)
    assert ancora in pagina, a["slug"]
    pagina=pagina.replace(ancora,bloco+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{a['imagem']}",f"https://portal.livresom.com/images/{og}")
    pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
        assert marca not in pagina,(a["slug"],marca)
    assert pagina.count('name="portal:audio"')==1
    assert a["fontes"][0]["slug_curto"] in pagina
    (BASE/"noticias"/f"{a['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",a["slug"],len(pagina))
    a["_fonte_url"]=fonte_url
(STAGE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((STAGE/"home-audio.json").read_text(encoding="utf-8"))
for a in arts:
    mp3=BASE/"audios"/a["audio"]
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
    ha[a["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{a['audio']}"}
    print("home-audio",a["slug"],ha[a["slug"]])
(STAGE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
for a in arts:
    sc=a["fontes"][0]["slug_curto"]; assert sc not in fl["links"],sc
    fl["links"][sc]={"criado":"2026-12-30","materia":a["slug"],"titulo":a["fontes"][0]["titulo"],"url":a.pop("_fonte_url")}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fontes",len(fl["links"]),"catalogo",len(dados))
agora=datetime(2026,12,30,15,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
for a in arts:
    u=f"https://portal.livresom.com/noticias/{a['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-30T15:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(a['titulo'])}</news:title>\n"
     f"      <news:keywords>{a['cidade']}, {a['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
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
