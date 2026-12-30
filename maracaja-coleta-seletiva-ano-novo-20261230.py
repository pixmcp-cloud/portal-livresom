#!/usr/bin/env python3
"""30/12 14:33 Maikon: coleta seletiva Maracaja Ano Novo."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/maracaja-coleta-staging"); STAGE.mkdir(exist_ok=True)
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
slug="maracaja-coleta-seletiva-ano-novo-31-dezembro-1-janeiro-retorna-4"
fotos=[
 ("51/51beee2598d647a1601e7831a53d87eb3ba0f767695b3c192c833146cb80ae72.jpg","maracaja-coleta-seletiva-caminhao-20261230-limpo.webp","Caminhão da coleta seletiva de Maracajá durante o recolhimento de resíduos"),
 ("b3/b327149c4940db8edacbfdc6dc976eb3b7419cb0cda3545a5af78cc85f8af5c1.jpg","maracaja-coleta-seletiva-equipe-20261230-limpo.webp","Equipe da coleta seletiva de Maracajá recolhendo sacos em rua residencial"),
 ("11/11a2d898f712cca00fe361e6558897888a807f434fc775ec511e452b648bf940.jpg","maracaja-coleta-seletiva-caminhao-arvore-20261230-limpo.webp","Caminhão verde, amarelo e vermelho da coleta seletiva de Maracajá"),
]
for rel,nome,alt in fotos:
    im=Image.open(ML/rel).convert("RGB");print(nome,im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=86)
capa=fotos[0][1]; og="maracaja-coleta-seletiva-caminhao-20261230-og-limpo.jpg"
im=Image.open(ML/fotos[0][0]).convert("RGB")
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("coleta seletiva" in d.get("titulo","").lower() and d.get("cidade_key")=="maracaja" and d.get("data","")>="2026-12-29" for d in dados),"duplicidade"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "A coleta seletiva de Maracajá não será realizada nesta quinta-feira, 31 de dezembro, e na sexta-feira, 1º de janeiro, em razão das celebrações de Ano-Novo. O serviço será retomado normalmente na segunda-feira, 4 de janeiro, informou o Governo do Município.",
 "Além da alteração no cronograma, a Prefeitura reforça orientações para manter a cidade limpa e garantir a segurança dos profissionais da coleta. Os sacos de lixo devem ser colocados dentro das lixeiras ou em locais elevados, fora do alcance dos animais. Quando ficam diretamente no chão, podem ser rasgados por cães, espalhando os resíduos pelas ruas e dificultando o trabalho das equipes.",
 "Nesta época do ano, aumenta também o descarte de embalagens de vidro, principalmente garrafas de cerveja e de espumantes usadas nas confraternizações. A recomendação é colocar garrafas e outros objetos de vidro dentro de caixas de papelão devidamente fechadas e identificadas, evitando que fiquem soltos em sacolas. A medida ajuda a prevenir cortes e outros acidentes durante o manuseio e a coleta.",
 "O responsável pelo Centro de Triagem de Resíduos Sólidos de Maracajá, Clésio Zadroski Rocha, destaca que pequenas atitudes fazem diferença na rotina dos trabalhadores. “Pedimos que a população tenha esse cuidado na hora de disponibilizar os resíduos para a coleta. Os vidros precisam estar bem acondicionados, de preferência dentro de caixas, para evitar acidentes com os coletores. Também é importante deixar os sacos em locais adequados, protegidos dos animais, para que o lixo não fique espalhado pelas ruas”, orienta.",
 "Redação do Portal LivreSom, com informações do Governo do Município de Maracajá. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-30","hora":"14:33",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Serviço · Maracajá · 30/12, 14:33","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Maracajá: coleta seletiva para no Ano-Novo e retorna na segunda-feira, 4 de janeiro",
 "subtitulo":"Serviço não será realizado nesta quinta-feira (31) e na sexta-feira (1º); Prefeitura pede sacos em lixeiras ou locais elevados e vidro em caixas de papelão fechadas e identificadas",
 "resumo":"Coleta seletiva de Maracajá não será realizada em 31 de dezembro e 1º de janeiro pelo Ano-Novo e retorna segunda-feira, 4 de janeiro; vidro deve ir em caixas de papelão fechadas e identificadas",
 "cidade":"Maracajá","cidade_key":"maracaja","cidades_keys":["maracaja"],
 "categoria":"Serviço","categoria_key":"servico",
 "imagem_credito":"Caminhão da coleta seletiva de Maracajá. Foto: Prefeitura de Maracajá/divulgação",
 "img_alt":"Caminhão vermelho, amarelo e verde da coleta seletiva de Maracajá recolhendo resíduos em rua residencial",
 "fonte_nome":"Governo do Município de Maracajá, 30/12/2026",
 "fontes":[{"titulo":"Prefeitura de Maracajá — coleta seletiva não será realizada em 31 de dezembro e 1º de janeiro e retorna em 4 de janeiro","slug_curto":"MARACAJA2026-04"}],
 "corpo":corpo}
audio(art["audio"],
 "Maracajá: coleta seletiva para no Ano-Novo e retorna na segunda-feira, quatro de janeiro. "
 "A coleta seletiva não será realizada nesta quinta-feira, trinta e um de dezembro, e na sexta-feira, primeiro de janeiro, em razão das celebrações de Ano-Novo. O serviço volta ao normal na segunda-feira, quatro de janeiro. "
 "A Prefeitura pede que os sacos de lixo fiquem dentro das lixeiras ou em locais elevados, fora do alcance dos animais, para não serem rasgados por cães e espalharem resíduos pelas ruas. "
 "Com o aumento do descarte de garrafas de cerveja e de espumantes nas confraternizações, o vidro deve ser colocado em caixas de papelão fechadas e identificadas, nunca solto em sacolas, para evitar cortes e acidentes com os coletores. "
 "A orientação é do responsável pelo Centro de Triagem de Resíduos Sólidos, Clésio Zadroski Rocha. "
 "Redação do Portal LivreSom, com informações do Governo do Município de Maracajá. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("♻️ Coleta seletiva de Maracajá — Ano-Novo",[
 ("🚫 Quinta-feira, 31/12",["Sem coleta seletiva"]),
 ("🚫 Sexta-feira, 01/01",["Sem coleta seletiva"]),
 ("✅ Segunda-feira, 04/01",["Serviço retomado normalmente"]),
 ("🗑️ Sacos de lixo",["Em lixeiras ou locais elevados","Fora do alcance dos animais"]),
 ("🍾 Vidro",["Em caixas de papelão","Fechadas e identificadas"]),
])
galeria='<h2 class="pl-servico-titulo">📸 Galeria</h2><div class="pl-galeria">'+''.join(
 f'<figure><img src="/images/{nome}" alt="{alt}" loading="lazy"><figcaption>{alt}. Foto: Prefeitura de Maracajá/divulgação</figcaption></figure>'
 for _,nome,alt in fotos[1:])+'</div>'
pagina=gp.render_artigo(art,dados)
ancora="<p>A coleta seletiva de Maracajá"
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
assert "MARACAJA2026-04" in pagina and "Clésio Zadroski Rocha" in pagina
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
assert "MARACAJA2026-04" not in fl["links"], list(fl["links"])[-5:]
fl["links"]["MARACAJA2026-04"]={"criado":"2026-12-30","materia":slug,
 "titulo":art["fontes"][0]["titulo"],
 "url":"https://www.instagram.com/prefeiturademaracaja/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte MARACAJA2026-04 registrada",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,30,14,33,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T14:33:00-03:00</news:publication_date>\n"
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
