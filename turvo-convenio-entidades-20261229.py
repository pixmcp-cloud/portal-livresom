#!/usr/bin/env python3
"""29/12 17:15 Maikon: Turvo convenio entidades 2027."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/turvo-convenio-staging"); STAGE.mkdir(exist_ok=True)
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
for f in ["noticias.json","fontes-links.json","home-audio.json","sitemap.xml","sitemap-news.xml"]:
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
'.pl-servico-card{background:linear-gradient(145deg,#065f46,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(6,95,70,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{margin:18px 0}.pl-galeria img{width:100%;border-radius:16px}.pl-galeria figcaption{font-size:.9rem;opacity:.8;margin-top:6px}'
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
slug="turvo-prefeitura-convenio-15-milhao-sete-entidades-2027"
capa="turvo-convenio-entidades-grupo-20261229-limpo.webp"
og="turvo-convenio-entidades-grupo-20261229-og-limpo.jpg"
fotos={
 "assinatura-epagri":("54/541012bbdd3ae48bc0bd2a3b3c3dfe5631fb9a53054d721739f189e25d60a7dc.jpg","Assinatura do convênio na sala de reuniões da Prefeitura de Turvo"),
 "assinatura-apae":("12/120489bf829a8b5b21fecb953c631468e409f964564a8a11851c43e42db5d241.jpg","Representantes das entidades assinam o convênio em Turvo"),
 "reuniao":("f9/f98c718649660132e095138220cac370a1d65cda489011928acf99a67b6a367d.jpg","Reunião de assinatura do convênio com as entidades de Turvo"),
 "mesa":("b1/b168ce210750915fa1ca689be0167c6f9b3424bf1c208d8e4ff7af8ae4e49258.jpg","Entidades reunidas na Prefeitura de Turvo para a assinatura do convênio"),
}
grupo=Image.open(ML/"b5/b532e8558c6f0aaf2366e0af339a68bbbf8c9ac1b14664d85f758e9df0d24af3.jpg").convert("RGB")
print("grupo",grupo.size)
timbra(inteiro_blur(grupo,1200,800)).save(BASE/"images"/capa,quality=86)
timbra(inteiro_blur(grupo,1200,630)).save(BASE/"images"/og,quality=88)
gal=[]
for nome,(rel,alt) in fotos.items():
    im=Image.open(ML/rel).convert("RGB")
    arq=f"turvo-convenio-entidades-{nome}-20261229-limpo.webp"
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/arq,quality=86)
    gal.append((arq,alt));print("galeria",arq,im.size)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("1.510.214,10" in json.dumps(d,ensure_ascii=False) for d in dados),"duplicidade"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "A Prefeitura Municipal de Turvo assinou o convênio que prevê o repasse de R$ 1.510.214,10, em 2027, a sete entidades e instituições que desenvolvem atividades de interesse público no município. Os recursos têm como objetivo apoiar a manutenção e a continuidade dos serviços prestados à população em diferentes áreas.",
 "O ato de assinatura foi realizado no dia 22 de dezembro, na sala de reuniões da Prefeitura.",
 "Serão contemplados o Hospital São Sebastião, a Associação de Pais e Amigos dos Excepcionais (APAE), a Associação de Mães, Pais e Rede de Amigos dos Autistas de Turvo (AMPARA), a SOS 4 Patas, a Associação Vida Nova, a Associação dos Trabalhadores do Centro de Triagem de Lixo e a Empresa de Pesquisa Agropecuária e Extensão Rural de Santa Catarina (Epagri).",
 "As instituições atuam em frentes como saúde, atendimento a pessoas com deficiência, apoio às famílias de pessoas autistas, proteção animal, assistência social, gestão de resíduos e desenvolvimento da agricultura.",
 "Ao destinar os recursos, o município reforça o apoio a organizações que desempenham funções importantes para a comunidade e contribui para o atendimento de diferentes demandas da população.",
 "A parceria entre o poder público e as entidades fortalece iniciativas que complementam os serviços oferecidos à comunidade e amplia o alcance das ações de interesse coletivo.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Turvo. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-29","hora":"17:39",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Política · Turvo · 29/12, 17:39","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Prefeitura de Turvo assina convênio de mais de R$ 1,5 milhão para sete entidades em 2027",
 "subtitulo":"Repasse de R$ 1.510.214,10 apoia ações em saúde, assistência social, inclusão, proteção animal, meio ambiente e agricultura",
 "resumo":"Prefeitura de Turvo assinou convênio de R$ 1.510.214,10 para sete entidades em 2027: Hospital São Sebastião, APAE, AMPARA, SOS 4 Patas, Vida Nova, Triagem de Lixo e Epagri",
 "cidade":"Turvo","cidade_key":"turvo","cidades_keys":["turvo"],
 "categoria":"Política","categoria_key":"politica",
 "imagem_credito":"Representantes das entidades com os convênios assinados na Prefeitura de Turvo. Foto: Prefeitura de Turvo/divulgação",
 "img_alt":"Grupo de representantes das sete entidades segurando os convênios assinados na sala de reuniões da Prefeitura de Turvo",
 "fonte_nome":"Prefeitura de Turvo, 29/12/2026",
 "fontes":[{"titulo":"Prefeitura de Turvo — convênio de R$ 1.510.214,10 em 2027 para sete entidades, assinado em 22 de dezembro","slug_curto":"TURVO2026-07"}],
 "corpo":corpo}
audio(art["audio"],
 "Prefeitura de Turvo assina convênio de mais de um milhão e meio de reais para sete entidades em dois mil e vinte e sete. "
 "O repasse previsto é de um milhão, quinhentos e dez mil, duzentos e quatorze reais e dez centavos, para apoiar a manutenção e a continuidade dos serviços prestados à população. "
 "A assinatura foi no dia vinte e dois de dezembro, na sala de reuniões da Prefeitura. "
 "Serão contemplados o Hospital São Sebastião, a A P A E, a A M P A R A, a S O S quatro Patas, a Associação Vida Nova, a Associação dos Trabalhadores do Centro de Triagem de Lixo e a Epagri. "
 "As instituições atuam em saúde, atendimento a pessoas com deficiência, apoio às famílias de pessoas autistas, proteção animal, assistência social, gestão de resíduos e desenvolvimento da agricultura. "
 "A parceria entre o poder público e as entidades fortalece iniciativas que complementam os serviços oferecidos à comunidade. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Turvo. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k")
dados.insert(1,art)
bloco=cards("🤝 Convênio de Turvo para 2027",[
 ("💰 R$ 1.510.214,10",["Repasse em 2027","Sete entidades contempladas"]),
 ("🏥 Saúde e inclusão",["Hospital São Sebastião","APAE","AMPARA"]),
 ("🐾 Social, ambiente e agro",["SOS 4 Patas","Associação Vida Nova","Trabalhadores do Centro de Triagem de Lixo","Epagri"]),
 ("✍️ Assinatura",["22 de dezembro","Sala de reuniões da Prefeitura"]),
])
galeria="".join(f'<figure class="pl-galeria"><img src="/images/{a}" alt="{alt}" loading="lazy">'
 f'<figcaption>{alt}. Foto: Prefeitura de Turvo/divulgação</figcaption></figure>' for a,alt in gal)
pagina=gp.render_artigo(art,dados)
ancora="<p>A Prefeitura Municipal de Turvo assinou"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
fecho="<p>Redação do Portal LivreSom"
assert fecho in pagina
pagina=pagina.replace(fecho,galeria+fecho,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "TURVO2026-07" in pagina and "1.510.214,10" in pagina and "AMPARA" in pagina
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
assert "TURVO2026-07" not in fl["links"], list(fl["links"])[-5:]
fl["links"]["TURVO2026-07"]={"criado":"2026-12-29","materia":slug,
 "titulo":art["fontes"][0]["titulo"],"url":"https://www.instagram.com/prefeituradeturvo.sc/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte TURVO2026-07 registrada",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,29,17,39,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-29T17:39:00-03:00</news:publication_date>\n"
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
