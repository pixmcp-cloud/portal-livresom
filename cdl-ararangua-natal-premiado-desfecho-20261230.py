#!/usr/bin/env python3
"""30/12 17:41 Maikon: desfecho Natal Premiado CDL Ararangua."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/cdl-ararangua-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="ararangua-cdl-sorteio-natal-premiado-quarta-30-dezembro-16h-scooters-bikes"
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
'.pl-ganhadores{background:linear-gradient(145deg,#14532d,#166534);border-radius:16px;padding:16px;color:#fff;margin:14px 0}'
'.pl-ganhadores h3{color:#fde68a;margin:4px 0 10px}.pl-ganhadores li{margin:6px 0;line-height:1.45}'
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
 ("db/dbbbf6d23be005f27006d409e8d3f3e5790a621dfa62f1948a2723cc3d01f44e.jpg","cdl-ararangua-natal-premiado-urna-20261230-limpo.webp","Urna do sorteio do Natal Premiado 2026 da CDL Araranguá, na sede da entidade"),
 ("b3/b355d3fa4f5f4b898684472eba1af4f1dcb3489397136e59ffdc299fe03dd493.jpg","cdl-ararangua-natal-premiado-sorteio-20261230-limpo.webp","Sorteio do Natal Premiado 2026 da CDL Araranguá, na tarde de quarta-feira, 30 de dezembro"),
 ("a7/a7688d3b2948edb1a46884dfd79621573afbbecb411d2fb3533c6383e202f736.jpg","cdl-ararangua-natal-premiado-conferencia-20261230-limpo.webp","Conferência de cupom durante o sorteio do Natal Premiado 2026 da CDL Araranguá"),
 ("bf/bff28ba1c4624d047e275c4916db5af4a3c8b244b60d681026c450b31e8731f7.jpg","cdl-ararangua-natal-premiado-equipe-20261230-limpo.webp","Equipe e participantes do sorteio do Natal Premiado 2026 da CDL Araranguá"),
]
for rel,nome,alt in fotos:
    im=Image.open(ML/rel).convert("RGB");print(nome,im.size)
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=86)
capa=fotos[0][1]; og="cdl-ararangua-natal-premiado-urna-20261230-og-limpo.jpg"
im=Image.open(ML/fotos[0][0]).convert("RGB")
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
bikes=[
 ("Cintia Arina Rosa Pereira","Abimar","Tássya"),("Kátia Gomes","Abimar","Valquíria"),
 ("Francielle Inacio Maia","Invazzão Jeans","Mila"),("Francine dos Santos","Avatim","Rosângela"),
 ("Lucinez G. Pardim Bellaver","Angeloni","Pietro"),("Wagner Gomes Junior","Mana Ltda","Rami"),
 ("Francielle Macan","Invazzão Jeans","Tati"),("Benigno Januário","Supermercado Sete","Preta"),
 ("André Luciano Vidal","Abimar","Mariza"),("Amanda dos Santos de Matos","Drogaria Lucrécio","Enio")]
scooters=[
 ("Fernando Scarssanela","Platosul","Inês"),("Sarah da Rosa da Silva","Beleza Pura","Jucinea"),
 ("Silvia Regina Peres de Matos","Angeloni","Gilmar Lemos"),("Camila Uliano","La Rue Homem","Bruna"),
 ("Sandra Regina Pinheiro","Avatim","Adriana"),("Zilda Maria Floriano","Lua Nova","Daniele P."),
 ("Katrine Martins da Silva","Angeloni","Elisandra"),("Jacson da Silva","Lopes Autopeças","Tiago"),
 ("Jeronimo Vieira","Adifarma","Talitha"),("Rosa Corso","Abimar","Robert"),
 ("Donizete Costa","Nego Auto Elétrica","Val"),("Gerson Luis","Abimar","Mariana"),
 ("Edval Machado","Abimar","Cauã Mota"),("Luiz Gregorio","Angeloni","Natália N."),
 ("Luidy Aparecido da Silva","Abimar","Mere")]
assert len(bikes)==10 and len(scooters)==15
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
art=next(d for d in dados if d["slug"]==SLUG)
dados=[d for d in dados if d["slug"]!=SLUG]
novo=[
 "Atualização — 30/12/2026 hr17:41: a CDL Araranguá realizou, na tarde desta quarta-feira (30), o grande sorteio da campanha Natal Premiado 2026, na sede da entidade, com transmissão ao vivo pelo Instagram oficial da CDL. Foram sorteadas 15 scooters elétricas e 10 bicicletas elétricas para os consumidores, além de vales-compras de R$ 300 para os vendedores premiados e R$ 15 mil para uma das empresas participantes: a Fretta Home Center.",
 "Todos os cupons sorteados passaram por conferência antes do anúncio oficial dos ganhadores, seguindo os critérios do regulamento da campanha. No sorteio destinado às empresas, os nomes dos estabelecimentos participantes também foram conferidos individualmente antes de serem inseridos na urna, informou a CDL Araranguá.",
 "A presidente da CDL Araranguá, Rejane Silva de Araújo, destacou que o Natal Premiado já é tradição no município e um dos maiores sorteios promovidos pelas CDLs de Santa Catarina, resultado do envolvimento dos empresários, da confiança dos consumidores e do apoio dos parceiros. A campanha contou com apoio do Abimar Supermercados, Sicredi e Center Shopping Araranguá. A lista completa dos ganhadores está nesta matéria, e o histórico segue abaixo.",
]
corpo=novo+art["corpo"]
# label original preserva data inicial; troca só atualizado
label=art.get("label","Cidade · Araranguá")
label=re.sub(r"atualizado.*$","atualizado às 17:41 de 30/12",label) if "atualizado" in label else label+" · atualizado às 17:41 de 30/12"
art.update({
 "imagem":capa,"img_w":1200,"img_h":800,"label":label,
 "audio":SLUG+"-v2.mp3",
 "titulo":"Natal Premiado da CDL Araranguá encerra campanha com sorteio de 25 prêmios e R$ 15 mil para empresa participante",
 "subtitulo":"Sorteio desta quarta-feira (30), na sede da CDL e ao vivo no Instagram, premiou consumidores com 15 scooters e 10 bicicletas elétricas; Fretta Home Center levou os R$ 15 mil",
 "resumo":"CDL Araranguá sorteou 15 scooters elétricas, 10 bicicletas elétricas, vales de R$ 300 para vendedores e R$ 15 mil para a Fretta Home Center no Natal Premiado 2026; confira todos os ganhadores",
 "imagem_credito":"Urna do sorteio do Natal Premiado 2026, na sede da CDL Araranguá. Foto: CDL Araranguá/divulgação",
 "img_alt":fotos[0][2],
 "fonte_nome":"CDL Araranguá, 30/12/2026",
 "corpo":corpo,
})
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
nums=[int(k.rsplit("-",1)[1]) for k in fl["links"] if k.startswith("CDLARARANGUA2026-")]
fonte=f"CDLARARANGUA2026-{max(nums)+1:02d}"
titulo_fonte="CDL Araranguá — resultado do sorteio do Natal Premiado 2026, 25 prêmios e R$ 15 mil para a Fretta Home Center, 30/12/2026"
art["fontes"]=[f for f in art.get("fontes",[]) if f.get("slug_curto")!=fonte]+[{"titulo":titulo_fonte,"slug_curto":fonte}]
audio(art["audio"],
 "Natal Premiado da C D L Araranguá encerra campanha com sorteio de vinte e cinco prêmios. "
 "Na tarde desta quarta-feira, trinta de dezembro, na sede da entidade e com transmissão ao vivo pelo Instagram oficial, foram sorteadas quinze scooters elétricas e dez bicicletas elétricas para os consumidores. "
 "Os vendedores premiados recebem vales-compras de trezentos reais, e a empresa Fretta Home Center levou quinze mil reais. "
 "A presidente Rejane Silva de Araújo destacou a tradição da campanha e a força do comércio local. A lista completa dos ganhadores, com lojas e vendedores, está nesta matéria do Portal LivreSom. "
 "Redação do Portal LivreSom, com informações da C D L Araranguá. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🎁 Natal Premiado 2026 — CDL Araranguá",[
 ("📅 Quarta-feira, 30/12",["Sede da CDL Araranguá","Ao vivo no Instagram oficial"]),
 ("🛵 15 scooters elétricas",["Consumidores ganhadores"]),
 ("🚲 10 bicicletas elétricas",["Consumidores ganhadores"]),
 ("🎟️ Vales de R$ 300",["Vendedores premiados"]),
 ("🏆 R$ 15 mil",["Fretta Home Center","Empresa ganhadora"]),
])
def lista(titulo,itens):
    return f'<div class="pl-ganhadores"><h3>{titulo}</h3><ol>'+''.join(
      f'<li><strong>{H.escape(n)}</strong> — comprou em {H.escape(loja)}, vendedor(a) {H.escape(v)}</li>' for n,loja,v in itens)+'</ol></div>'
ganhadores=('<h2 class="pl-servico-titulo">🏆 Confira os ganhadores do Natal Premiado 2026</h2>'
 +lista("🚲 Bicicletas elétricas — 10 ganhadores",bikes)
 +lista("🛵 Scooters elétricas — 15 ganhadores",scooters)
 +'<div class="pl-ganhadores"><h3>🏢 Empresa ganhadora dos R$ 15 mil</h3><p><strong>Fretta Home Center</strong></p></div>')
galeria='<h2 class="pl-servico-titulo">📸 Sorteio em imagens</h2><div class="pl-galeria">'+''.join(
 f'<figure><img src="/images/{nome}" alt="{H.escape(alt)}" loading="lazy"><figcaption>{H.escape(alt)}. Foto: CDL Araranguá/divulgação</figcaption></figure>'
 for rel,nome,alt in fotos[1:])+'</div>'
pagina=gp.render_artigo(art,dados)
ancora="<p>Atualização — 30/12/2026 hr17:41:"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ganhadores+ancora,1)
if "Fontes" in pagina:
    idx=pagina.rfind("Fontes")
    ini=max(pagina.rfind("<h2",0,idx),pagina.rfind("<div",0,idx))
    pagina=pagina[:ini]+galeria+pagina[ini:]
else:
    pagina=pagina.replace("</article>",galeria+"</article>",1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
pagina=re.sub(r'"dateModified": "[^"]+"','"dateModified": "2026-12-30T17:41:00-03:00"',pagina,count=1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
for n,loja,v in bikes+scooters:
    assert n in pagina and loja in pagina and v in pagina,(n,loja,v)
assert fonte in pagina and "Fretta Home Center" in pagina and "Rejane Silva de Araújo" in pagina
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
 "url":"https://cdlararangua.com.br/noticias-detalhe/797/na-reta-final-para-o-natal-comercio-de-ararangua-espera-consumidores-com-horario-ampliado"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte registrada",fonte,len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,30,17,41,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"
sm=re.sub(r"(<loc>"+re.escape(u)+r"</loc>\s*<lastmod>)[^<]+",r"\g<1>2026-12-30",sm)
if u not in sn:
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-28T12:00:00-03:00</news:publication_date>\n"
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
