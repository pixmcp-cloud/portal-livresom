#!/usr/bin/env python3
"""31/12 09:26 Maikon: posse Mesa Diretora Camara Ararangua (atualiza mesma URL)."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/ararangua-camara-mesa-staging"); STAGE.mkdir(exist_ok=True)
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
API="https://api.github.com/repos/pixmcp-cloud/portal-livresom"
SLUG="ararangua-camara-horario-especial-janeiro-2027-portaria-074-posse-mesa-diretora"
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
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#14532d);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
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
    print("tts",nome,x.stdout[:500]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout,"voz divergente no retorno do TTS"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
foto="86/86f94ef3e247a3d5dea58a05ad0cadcf6045f67e86569c0958056eb7d82d446f.jpg"
capa="ararangua-camara-mesa-diretora-2027-20261231-limpo.webp"
og="ararangua-camara-mesa-diretora-2027-20261231-og-limpo.jpg"
im=Image.open(ML/foto).convert("RGB");print("foto",im.size)
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=86)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
art=next(d for d in dados if d["slug"]==SLUG)
dados=[d for d in dados if d["slug"]!=SLUG]
ordem_max=max(d.get("ordem",0) for d in dados)
novo=[
 "Atualização — 31/12/2026 hr09:26: a Câmara de Vereadores de Araranguá realizará na segunda-feira, 4 de janeiro de 2027, às 19h, sessão solene para a posse da nova Mesa Diretora, eleita para conduzir os trabalhos do Legislativo no biênio 2027-2028, informou a Câmara.",
 "A composição eleita é formada pelo vereador Pedro Paulo de Souza, o Paulinho Souza (MDB), na presidência; José Carlos dos Santos, o Carlos da Funerária (Republicanos), como 1º vice-presidente; José Carlos da Rosa, o Neno Fontoura (PSD), como 2º vice-presidente; Douglas Michels (PP), como 1º secretário; e Samuel Duarte Nunes, o Samuca (União Brasil), como 2º secretário.",
 "O acordo firmado entre as bancadas prevê a alternância entre Carlos da Funerária e Neno Fontoura na vice-presidência em 2028.",
 "A Câmara está em recesso e retomará o atendimento ao público e as atividades administrativas no dia 11 de janeiro. Até 31 de janeiro, o funcionamento será em horário especial, de segunda a sexta-feira, das 7h às 13h, conforme a Portaria nº 074/2026. As sessões ordinárias de 2027 terão início em 1º de fevereiro, às 19h, no Plenário Altícimo Tournier. O histórico segue abaixo.",
]
corpo=novo+art["corpo"]
label=art.get("label","Política · Araranguá")
label=re.sub(r"atualizado.*$","atualizado às 09:26 de 31/12",label) if "atualizado" in label else label+" · atualizado às 09:26 de 31/12"
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
nums=[int(k.rsplit("-",1)[1]) for k in fl["links"] if k.startswith("CAMARAARARANGUA2026-")]
fonte=f"CAMARAARARANGUA2026-{(max(nums)+1 if nums else 1):02d}"
titulo_fonte="Câmara de Vereadores de Araranguá — sessão solene de posse da Mesa Diretora do biênio 2027-2028, segunda-feira, 4 de janeiro, às 19h"
art.update({
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","label":label,"ordem":ordem_max+1,
 "audio":SLUG+"-v2.mp3",
 "titulo":"Câmara de Araranguá realizará sessão solene de posse da nova Mesa Diretora na segunda-feira (4)",
 "subtitulo":"Posse do biênio 2027-2028 será às 19h, com Paulinho Souza (MDB) na presidência; atendimento administrativo retorna em 11 de janeiro, das 7h às 13h até o dia 31",
 "resumo":"Câmara de Araranguá empossa a Mesa Diretora 2027-2028 na segunda-feira, 4 de janeiro, às 19h: Paulinho Souza presidente, Carlos da Funerária e Neno Fontoura vices, Douglas Michels e Samuca secretários; retorno administrativo em 11/01 e sessões ordinárias em 01/02",
 "imagem_credito":"Mesa Diretora eleita da Câmara de Vereadores de Araranguá para o biênio 2027-2028. Foto: Câmara de Araranguá/divulgação",
 "img_alt":"Cinco vereadores da Mesa Diretora eleita da Câmara de Araranguá posando de terno no plenário",
 "fonte_nome":"Câmara de Vereadores de Araranguá, 31/12/2026",
 "fontes":[f for f in art.get("fontes",[]) if f.get("slug_curto")!=fonte]+[{"titulo":titulo_fonte,"slug_curto":fonte}],
 "corpo":corpo,
})
audio(art["audio"],
 "Câmara de Araranguá realizará sessão solene de posse da nova Mesa Diretora na segunda-feira, quatro de janeiro, às dezenove horas. "
 "A Mesa eleita para o biênio dois mil e vinte e sete a dois mil e vinte e oito terá Pedro Paulo de Souza, o Paulinho Souza, do M D B, na presidência. "
 "José Carlos dos Santos, o Carlos da Funerária, do Republicanos, será o primeiro vice-presidente, e José Carlos da Rosa, o Neno Fontoura, do P S D, o segundo vice-presidente, com alternância entre os dois na vice-presidência em dois mil e vinte e oito. "
 "Douglas Michels, do P P, será o primeiro secretário, e Samuel Duarte Nunes, o Samuca, do União Brasil, o segundo secretário. "
 "A Câmara retomará o atendimento administrativo no dia onze de janeiro, das sete às treze horas até o dia trinta e um, conforme a Portaria número zero setenta e quatro de dois mil e vinte e seis. As sessões ordinárias começam em primeiro de fevereiro, às dezenove horas, no Plenário Altícimo Tournier. "
 "Redação do Portal LivreSom, com informações da Câmara de Vereadores de Araranguá. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k")
dados.insert(1,art)
bloco=cards("🏛️ Mesa Diretora da Câmara de Araranguá — 2027/2028",[
 ("📅 Segunda-feira, 04/01",["Sessão solene de posse","Às 19h"]),
 ("👤 Presidente",["Pedro Paulo de Souza","Paulinho Souza (MDB)"]),
 ("👥 Vice-presidentes",["1º Carlos da Funerária (Republicanos)","2º Neno Fontoura (PSD)"]),
 ("🔄 Alternância em 2028",["Carlos da Funerária e","Neno Fontoura na vice-presidência"]),
 ("✍️ Secretários",["1º Douglas Michels (PP)","2º Samuca (União Brasil)"]),
 ("🕖 Retorno administrativo",["11/01, seg. a sex., 7h às 13h","Até 31/01 · Portaria nº 074/2026"]),
 ("🏛️ Sessões ordinárias",["01/02, às 19h","Plenário Altícimo Tournier"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>Atualização — 31/12/2026 hr09:26:"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
pagina=re.sub(r'"dateModified": "[^"]+"','"dateModified": "2026-12-31T09:26:00-03:00"',pagina,count=1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
for nome in ("Pedro Paulo de Souza","Paulinho Souza","Carlos da Funerária","Neno Fontoura","Douglas Michels","Samuel Duarte Nunes","Altícimo Tournier",fonte):
    assert nome in pagina,nome
(BASE/"noticias"/f"{SLUG}.html").write_text(pagina,encoding="utf-8")
print("pagina",SLUG,len(pagina),"fonte",fonte)
(STAGE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((STAGE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
print("volume",[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
ha[SLUG]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(STAGE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[SLUG],"catalogo",len(dados))
assert fonte not in fl["links"]
fl["links"][fonte]={"criado":"2026-12-31","materia":SLUG,"titulo":titulo_fonte,"url":"https://www.cmva.sc.gov.br/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte registrada",fonte,len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,31,9,26,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"
if u in sm:
    sm=re.sub(r"(<loc>"+re.escape(u)+r"</loc>\s*<lastmod>)[^<]+",r"\g<1>2026-12-31",sm)
else:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-31</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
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
