#!/usr/bin/env python3
"""30/12 16:14 Maikon: Saude Timbe do Sul balanco dezembro, retorno 04/01/2027."""
import base64, html as H, importlib.util, json, re, shutil, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
STAGE=Path("/tmp/timbe-saude-staging"); STAGE.mkdir(exist_ok=True)
FOTO_SRC=BASE/"instagram/timbe-saude-balanco-20261230/fonte-oficial-prefeitura.jpg"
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
slug="timbe-do-sul-saude-balanco-dezembro-encerra-30-retorna-4-janeiro"
capa="timbe-do-sul-saude-secretaria-equipe-20261230-limpo.webp"
og="timbe-do-sul-saude-secretaria-equipe-20261230-og-limpo.jpg"
im=Image.open(FOTO_SRC).convert("RGB");print("foto oficial",im.size)
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=86)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("balanco" in d["slug"] and "timbe" in d["slug"] and "saude" in d["slug"] for d in dados),"duplicidade"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "A Secretaria Municipal de Saúde de Timbé do Sul encerrou nesta quarta-feira, 30 de dezembro, as atividades de 2026 e apresentou o balanço dos serviços prestados à população durante o mês de dezembro. As atividades serão retomadas na segunda-feira, 4 de janeiro de 2027, informou a Assessoria de Comunicação da Prefeitura Municipal de Timbé do Sul.",
 "Mesmo com as festividades de final de ano, as equipes mantiveram o atendimento aos timbeenses. Em dezembro, foram 454 pacientes e acompanhantes transportados em 88 viagens, 88 atendimentos odontológicos, 21 atendimentos pediátricos, 344 atendimentos de fisioterapia, 29 atendimentos nutricionais e 102 atendimentos psicológicos.",
 "O balanço também registra 237 doses de vacinas aplicadas. Na Farmácia Municipal, foram 1.342 pacientes atendidos, contabilizando 2.150 receitas. Outros 426 exames e consultas foram agendados por meio do CISAMREC, o consórcio intermunicipal de saúde da região.",
 "O levantamento aponta ainda 178 faltas aos serviços agendados. Diante disso, a Secretaria Municipal de Saúde reforça a importância do comparecimento aos atendimentos e da comunicação antecipada em caso de impossibilidade, para que outras pessoas possam ser beneficiadas com as vagas disponibilizadas.",
 "Com o retorno na segunda-feira, 4 de janeiro de 2027, a Saúde de Timbé do Sul inicia mais um ano de trabalho voltado à promoção da saúde, à prevenção de doenças e à qualidade de vida da população.",
 "Redação do Portal LivreSom, com informações da Assessoria de Comunicação da Prefeitura Municipal de Timbé do Sul. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-30","hora":"16:14",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Saúde · Timbé do Sul · 30/12, 16:14","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Saúde de Timbé do Sul encerra dezembro com balanço de atendimentos e retorna em 4 de janeiro",
 "subtitulo":"Atividades de 2026 foram encerradas nesta quarta-feira (30); em dezembro foram 454 pacientes e acompanhantes transportados, 237 doses de vacinas e 1.342 pacientes atendidos na Farmácia Municipal",
 "resumo":"Saúde de Timbé do Sul encerrou as atividades de 2026 nesta quarta-feira (30), apresentou o balanço de dezembro e retorna na segunda-feira, 4 de janeiro de 2027",
 "cidade":"Timbé do Sul","cidade_key":"timbe-do-sul","cidades_keys":["timbe-do-sul"],
 "categoria":"Saúde","categoria_key":"saude",
 "imagem_credito":"Equipe em frente à Secretaria Municipal de Saúde de Timbé do Sul, em foto de arquivo. Foto: Prefeitura de Timbé do Sul/divulgação",
 "img_alt":"Equipe reunida em frente ao prédio da Secretaria Municipal de Saúde de Timbé do Sul",
 "fonte_nome":"Assessoria de Comunicação da Prefeitura Municipal de Timbé do Sul, 30/12/2026",
 "fontes":[{"titulo":"Prefeitura de Timbé do Sul — Saúde encerra dezembro com balanço de atendimentos e retorna em 4 de janeiro de 2027","slug_curto":"TIMBE2026-03"}],
 "corpo":corpo}
audio(art["audio"],
 "Saúde de Timbé do Sul encerra dezembro com balanço de atendimentos e retorna em quatro de janeiro. "
 "A Secretaria Municipal de Saúde encerrou nesta quarta-feira, trinta de dezembro, as atividades de dois mil e vinte e seis. O retorno será na segunda-feira, quatro de janeiro de dois mil e vinte e sete. "
 "Em dezembro, foram quatrocentos e cinquenta e quatro pacientes e acompanhantes transportados em oitenta e oito viagens. Também foram oitenta e oito atendimentos odontológicos, vinte e um pediátricos, trezentos e quarenta e quatro de fisioterapia, vinte e nove nutricionais e cento e dois psicológicos. "
 "Foram aplicadas duzentas e trinta e sete doses de vacinas. Na Farmácia Municipal, mil trezentos e quarenta e dois pacientes foram atendidos, com duas mil cento e cinquenta receitas. Outros quatrocentos e vinte e seis exames e consultas foram agendados por meio do C I S A M R E C. "
 "O levantamento registra ainda cento e setenta e oito faltas. A Secretaria pede que quem não puder comparecer avise com antecedência, para que a vaga possa atender outra pessoa. "
 "Redação do Portal LivreSom, com informações da Assessoria de Comunicação da Prefeitura Municipal de Timbé do Sul. Narração: repórter do Portal LivreSom.",
 "avocado_v2:qvd_03311")
dados.insert(1,art)
bloco=cards("🏥 Saúde de Timbé do Sul — balanço de dezembro",[
 ("📅 Quarta-feira, 30/12",["Atividades de 2026 encerradas"]),
 ("✅ Segunda-feira, 04/01/2027",["Retorno das atividades"]),
 ("🚐 Transporte",["454 pacientes e acompanhantes","88 viagens"]),
 ("🦷 Odontologia e pediatria",["88 atendimentos odontológicos","21 atendimentos pediátricos"]),
 ("💪 Fisioterapia e nutrição",["344 atendimentos de fisioterapia","29 atendimentos nutricionais"]),
 ("🧠 Psicologia e vacinas",["102 atendimentos psicológicos","237 doses de vacinas aplicadas"]),
 ("💊 Farmácia Municipal",["1.342 pacientes atendidos","2.150 receitas"]),
 ("📋 CISAMREC",["426 exames e consultas agendados"]),
 ("⚠️ Faltas",["178 faltas aos serviços agendados","Avise com antecedência se não puder ir"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>A Secretaria Municipal de Saúde de Timbé do Sul"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "TIMBE2026-03" in pagina and "1.342" in pagina and "178 faltas" in pagina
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
assert "TIMBE2026-03" not in fl["links"], list(fl["links"])[-5:]
fl["links"]["TIMBE2026-03"]={"criado":"2026-12-30","materia":slug,
 "titulo":art["fontes"][0]["titulo"],
 "url":"https://www.instagram.com/prefeituratimbedosul/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte TIMBE2026-03 registrada",len(fl["links"]))
agora=datetime(2026,12,30,16,14,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T16:14:00-03:00</news:publication_date>\n"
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
for f in ["noticias.json","fontes-links.json","home-audio.json","sitemap.xml","sitemap-news.xml"]:
    shutil.copy(STAGE/f,BASE/f)
print("staging copiado para base local")
