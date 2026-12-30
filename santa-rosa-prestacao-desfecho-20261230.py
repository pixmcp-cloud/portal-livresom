#!/usr/bin/env python3
"""30/12 16:14 Maikon: desfecho prestacao de contas Santa Rosa do Sul."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/santa-rosa-prestacao-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro"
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
for f in ["noticias.json","fontes-links.json","home-audio.json","sitemap.xml","sitemap-news.xml","feed.xml",f"noticias/{SLUG}.html"]:
    (STAGE/Path(f).name).write_bytes(fetch(f,HEAD));print("remoto",f)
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
    print("tts",nome,x.stdout[:500]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:500];bruto.unlink();print("audio",nome,mp3.stat().st_size)
fotos=[
 ("d2/d2f123669968f6b739c14107b8995065195e9e853512609a71242b201714cce5.jpg","santa-rosa-prestacao-contas-prefeito-20261230-limpo.webp","Prefeito Almides Roberg Silva da Rosa durante a prestação de contas de 2026 de Santa Rosa do Sul"),
 ("05/05b790c0eb7a0b16845214c606d531f4de9b08ee7aeee45eb4caff26166d42a8.jpg","santa-rosa-prestacao-contas-apresentacao-20261230-limpo.webp","Apresentação da prestação de contas de 2026 de Santa Rosa do Sul para autoridades, servidores e comunidade"),
 ("84/84026b63692f1361bf291089a3918c121d73c1d75214004d50b28c958ce8bba8.jpg","santa-rosa-prestacao-contas-assinatura-20261230-limpo.webp","Assinatura de ordens de serviço durante a prestação de contas de 2026 de Santa Rosa do Sul"),
 ("af/afa277f4586f8c0bbd812621388b9fea6f2c3745f7fa3c12c254444f1c586104.jpg","santa-rosa-prestacao-contas-equipe-20261230-limpo.webp","Equipe e participantes da prestação de contas de 2026 de Santa Rosa do Sul"),
]
for rel,nome,alt in fotos:
    im=Image.open(ML/rel).convert("RGB");print(nome,im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=86)
capa=fotos[0][1]; og="santa-rosa-prestacao-contas-prefeito-20261230-og-limpo.jpg"
im=Image.open(ML/fotos[0][0]).convert("RGB")
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
art=next(d for d in dados if d["slug"]==SLUG)
dados=[d for d in dados if d["slug"]!=SLUG]
novo=[
 "Atualização — 30/12/2026 hr16:14: Santa Rosa do Sul encerrou 2026 com cerca de R$ 40 milhões em investimentos, apresentados na tarde de terça-feira (29), durante a prestação de contas do ano. O encontro, conduzido pelo prefeito Almides Roberg Silva da Rosa, reuniu autoridades, servidores municipais e representantes da comunidade, e cada secretário apresentou as principais ações de sua área, informou a Prefeitura.",
 "Na oportunidade, foram assinadas ordens de serviço do programa Estrada Boa Rural para a pavimentação asfáltica de 8,17 quilômetros da estrada geral que liga as comunidades de Vila Bitencourt, Lageado e Peroba. A obra representa investimento de aproximadamente R$ 7 milhões, com recursos divididos igualmente entre o Governo de Santa Catarina e o município, para melhorar o deslocamento, a segurança e o escoamento da produção agrícola.",
 "Para 2027, a Prefeitura prevê aproximadamente R$ 19,5 milhões em obras e ações já nos primeiros meses do ano. Entre os destaques estão novas etapas do Estrada Boa Rural, construção de calçadas e ciclovia, melhorias na infraestrutura turística da lagoa, cobertura da cancha de laço, projetos de eficiência energética, ampliação da iluminação pública e investimentos na Defesa Civil e na estrutura dos serviços municipais. O histórico desta matéria segue abaixo.",
]
corpo=novo+[p for p in art["corpo"] if not p.startswith("Atualização — 30/12/2026 hr06:00")]
# preserva historico anterior da atualizacao das 06h depois do desfecho novo
corpo=novo+[p for p in art["corpo"][:2]]+corpo[3:]
art.update({
 "imagem":capa,"img_w":1200,"img_h":800,
 "label":"Cidade · Santa Rosa do Sul · 28/12, 21:29 · atualizado às 16:14 de 30/12",
 "audio":SLUG+"-v3.mp3",
 "titulo":"Santa Rosa do Sul encerra 2026 com R$ 40 milhões em investimentos e anuncia novas obras",
 "subtitulo":"Prestação de contas de terça (29) teve assinatura de ordens do Estrada Boa Rural para pavimentar 8,17 km e previsão de R$ 19,5 milhões em investimentos em 2027",
 "resumo":"Santa Rosa do Sul encerra 2026 com cerca de R$ 40 milhões em investimentos; Estrada Boa Rural pavimentará 8,17 km entre Vila Bitencourt, Lageado e Peroba, e 2027 prevê R$ 19,5 milhões em obras",
 "imagem_credito":"Prefeito Almides Roberg Silva da Rosa na prestação de contas de 2026. Foto: Prefeitura de Santa Rosa do Sul/divulgação",
 "img_alt":fotos[0][2],
 "fonte_nome":"Prefeitura de Santa Rosa do Sul, 30/12/2026",
 "corpo":corpo,
})
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
nums=[int(k.rsplit("-",1)[1]) for k in fl["links"] if k.startswith("SANTAROSA2026-")]
fonte=f"SANTAROSA2026-{max(nums)+1:02d}"
titulo_fonte="Prefeitura de Santa Rosa do Sul — prestação de contas de 2026, R$ 40 milhões em investimentos e ordens do Estrada Boa Rural, 30/12/2026"
art["fontes"]=[f for f in art.get("fontes",[]) if f.get("slug_curto")!=fonte]+[{"titulo":titulo_fonte,"slug_curto":fonte}]
audio(art["audio"],
 "Santa Rosa do Sul encerra dois mil e vinte e seis com cerca de quarenta milhões de reais em investimentos. "
 "Na prestação de contas de terça-feira, vinte e nove de dezembro, o prefeito Almides Roberg Silva da Rosa e os secretários apresentaram os resultados do ano para autoridades, servidores e comunidade. "
 "Foram assinadas ordens do programa Estrada Boa Rural para pavimentar oito quilômetros e dezessete metros da estrada que liga Vila Bitencourt, Lageado e Peroba, investimento de aproximadamente sete milhões de reais, metade do Governo de Santa Catarina e metade do município. "
 "Para dois mil e vinte e sete, a previsão é de cerca de dezenove milhões e meio de reais em obras e ações, com novas etapas do Estrada Boa Rural, calçadas, ciclovia, melhorias na lagoa, cobertura da cancha de laço, eficiência energética, iluminação pública e Defesa Civil. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Santa Rosa do Sul. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("📊 Prestação de contas 2026 — Santa Rosa do Sul",[
 ("💰 Cerca de R$ 40 milhões",["Investimentos em 2026"]),
 ("📅 Terça-feira, 29/12",["Prestação de contas","Prefeito Almides Roberg Silva da Rosa"]),
 ("🛣️ 8,17 km de pavimentação",["Estrada Boa Rural","Vila Bitencourt · Lageado · Peroba"]),
 ("🤝 Aproximadamente R$ 7 milhões",["Metade Governo de SC","Metade município"]),
 ("🔭 2027: cerca de R$ 19,5 milhões",["Estrada Boa, calçadas e ciclovia","Lagoa, cancha de laço e iluminação"]),
])
galeria='<h2 class="pl-servico-titulo">📸 Prestação de contas em imagens</h2><div class="pl-galeria">'+''.join(
 f'<figure><img src="/images/{nome}" alt="{H.escape(alt)}" loading="lazy"><figcaption>{H.escape(alt)}. Foto: Prefeitura de Santa Rosa do Sul/divulgação</figcaption></figure>'
 for rel,nome,alt in fotos[1:])+'</div>'
pagina=gp.render_artigo(art,dados)
ancora="<p>Atualização — 30/12/2026 hr16:14:"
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
pagina=re.sub(r'"dateModified": "[^"]+"','"dateModified": "2026-12-30T16:14:00-03:00"',pagina,count=1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert fonte in pagina and "8,17" in pagina and "Almides Roberg Silva da Rosa" in pagina
(BASE/"noticias"/f"{SLUG}.html").write_text(pagina,encoding="utf-8")
print("pagina",SLUG,len(pagina),"fonte",fonte)
(STAGE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((STAGE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[SLUG]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(STAGE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[SLUG],"catalogo",len(dados))
assert fonte not in fl["links"]
fl["links"][fonte]={"criado":"2026-12-30","materia":SLUG,"titulo":titulo_fonte,
 "url":"https://www.instagram.com/prefeiturasantarosadosul/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte registrada",fonte,len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,30,16,14,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"
sm=re.sub(r"(<loc>"+re.escape(u)+r"</loc>\s*<lastmod>)[^<]+",r"\g<1>2026-12-30",sm)
if u not in sn:
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-28T21:29:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx=sn.find("  <url>");sn=sn[:idx]+entrada+sn[idx:]
else:
    sn=re.sub(r"(<loc>"+re.escape(u)+r"</loc>.*?<news:title>).*?(</news:title>)",r"\g<1>"+H.escape(art["titulo"])+r"\g<2>",sn,flags=re.S)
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
