#!/usr/bin/env python3
"""29/12 14:00 Maikon: CERSUL Internet sorteio Natal de Boas Conexoes."""
import base64, html as H, importlib.util, json, re, subprocess, sys, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
STAGE=Path("/tmp/cersul-staging"); STAGE.mkdir(exist_ok=True)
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
slug="cersul-internet-sorteio-natal-boas-conexoes-20-premios-4-janeiro"
capa="cersul-internet-fachada-sorteio-20261229-limpo.webp"
og="cersul-internet-fachada-sorteio-20261229-og-limpo.jpg"
gal1="cersul-internet-atendimento-sorteio-20261229-limpo.webp"
gal2="cersul-internet-recepcao-sorteio-20261229-limpo.webp"
fachada=Image.open(ML/"96/96968e180015349be7cbf691688f131cfcf2eff64223e6d56c0222be3887d31e.jpg").convert("RGB")
atend=Image.open(ML/"1b/1bb4978f13830c8a8692d76fe67756640c07caa2e70a559bd08e887a5f119780.jpg").convert("RGB")
recep=Image.open(ML/"e4/e4f7bf0eae27442d1a4b094c75d402f72dd448d59c376b3eb999a121b93c3eca.jpg").convert("RGB")
print("fotos",fachada.size,atend.size,recep.size)
timbra(inteiro_blur(fachada,1200,800)).save(BASE/"images"/capa,quality=86)
timbra(inteiro_blur(fachada,1200,630)).save(BASE/"images"/og,quality=88)
timbra(inteiro_blur(atend,1200,800)).save(BASE/"images"/gal1,quality=86)
timbra(inteiro_blur(recep,1200,800)).save(BASE/"images"/gal2,quality=86)
print("imagens ok")
dados=json.loads((STAGE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("Boas Conexões" in json.dumps(d,ensure_ascii=False) for d in dados),"duplicidade"
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "A CERSUL Internet lançou a campanha Natal de Boas Conexões, que vai presentear clientes com 20 prêmios: dez celulares, cinco cadeiras de praia e cinco coolers.",
 "Para participar, é necessário ser cliente da CERSUL Internet e estar com as faturas em dia em 2026. A campanha celebra as conexões construídas ao longo do ano e agradece a confiança e a parceria de quem esteve conectado com a empresa durante o período.",
 "O sorteio será realizado no dia 4 de janeiro, ao vivo, em transmissão pelo Instagram oficial da CERSUL Internet, o @cersul.internet.",
 "Segundo o gerente Vanio Piescth, a campanha é uma forma de retribuir a confiança depositada na empresa e reconhecer a parceria dos clientes que fazem parte dessa trajetória. “Mais do que oferecer internet, a CERSUL Internet busca fortalecer relacionamentos e estar presente no dia a dia das pessoas, conectando famílias, oportunidades e momentos”, afirma.",
 "Também está vigente a ação Conexão de Boas-vindas, voltada a novos clientes, com sorteio de dez celulares neste mês de dezembro.",
 "Redação do Portal LivreSom, com informações da CERSUL Internet. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-29","hora":"14:00",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Economia · Região · 29/12, 14:00","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"CERSUL Internet sorteia 20 prêmios para clientes com faturas em dia no dia 4 de janeiro",
 "subtitulo":"Campanha Natal de Boas Conexões vai sortear dez celulares, cinco cadeiras de praia e cinco coolers, ao vivo pelo Instagram @cersul.internet",
 "resumo":"CERSUL Internet sorteia 20 prêmios na campanha Natal de Boas Conexões: dez celulares, cinco cadeiras de praia e cinco coolers para clientes com faturas em dia em 2026, ao vivo no Instagram dia 4 de janeiro",
 "cidade":"Região","cidade_key":"regiao","cidades_keys":["sombrio","gaivota","ararangua","arroio-do-silva","criciuma","ermo","jacinto-machado","maracaja","meleiro","morro-grande","passo-de-torres","praia-grande","santa-rosa-do-sul","sao-joao-do-sul","timbe-do-sul","torres","turvo"],
 "categoria":"Economia","categoria_key":"economia",
 "imagem_credito":"Fachada da CERSUL Internet. Foto: CERSUL Internet/divulgação",
 "img_alt":"Fachada da recepção da CERSUL Internet, com a marca da empresa em verde e amarelo",
 "fonte_nome":"CERSUL Internet, 29/12/2026",
 "fontes":[{"titulo":"CERSUL Internet — Campanha Natal de Boas Conexões: sorteio de 20 prêmios (dez celulares, cinco cadeiras de praia e cinco coolers) para clientes com faturas em dia em 2026, dia 4 de janeiro ao vivo no Instagram @cersul.internet","slug_curto":"CERSUL2026-02"}],
 "corpo":corpo}
audio(art["audio"],
 "CERSUL Internet sorteia vinte prêmios para clientes com faturas em dia, no dia quatro de janeiro. "
 "A campanha Natal de Boas Conexões vai presentear clientes com dez celulares, cinco cadeiras de praia e cinco coolers. "
 "Para participar, é necessário ser cliente da CERSUL Internet e estar com as faturas em dia em dois mil e vinte e seis. "
 "O sorteio será no dia quatro de janeiro, ao vivo, pelo Instagram oficial da empresa. "
 "Segundo o gerente Vanio Piescth, a campanha retribui a confiança dos clientes e reconhece a parceria de quem faz parte dessa trajetória. "
 "Também está vigente a ação Conexão de Boas-vindas, para novos clientes, com sorteio de dez celulares neste mês de dezembro. "
 "Redação do Portal LivreSom, com informações da CERSUL Internet. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🎁 Natal de Boas Conexões — CERSUL Internet",[
 ("🏆 20 prêmios",["10 celulares","5 cadeiras de praia","5 coolers"]),
 ("✅ Quem participa",["Clientes da CERSUL Internet","Com as faturas em dia em 2026"]),
 ("📅 4 de janeiro, ao vivo",["Transmissão pelo Instagram","@cersul.internet"]),
])
galeria=(f'<figure class="pl-galeria"><img src="/images/{gal1}" alt="Atendimento da CERSUL Internet" loading="lazy">'
 '<figcaption>Atendimento da CERSUL Internet. Foto: CERSUL Internet/divulgação</figcaption></figure>'
 f'<figure class="pl-galeria"><img src="/images/{gal2}" alt="Recepção da CERSUL Internet" loading="lazy">'
 '<figcaption>Recepção da CERSUL Internet. Foto: CERSUL Internet/divulgação</figcaption></figure>')
pagina=gp.render_artigo(art,dados)
ancora="<p>A CERSUL Internet lançou"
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
assert "CERSUL2026-02" in pagina and "Vanio Piescth" in pagina and "4 de janeiro" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(STAGE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((STAGE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(STAGE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
# fontes-links staging: replica tools/fonte_curta registrar sobre o arquivo remoto
fl=json.loads((STAGE/"fontes-links.json").read_text(encoding="utf-8"))
assert "CERSUL2026-02" not in fl["links"]
fl["links"]["CERSUL2026-02"]={"criado":"2026-12-29","materia":slug,
 "titulo":art["fontes"][0]["titulo"],"url":"https://www.instagram.com/cersul.internet/"}
(STAGE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("fonte CERSUL2026-02 registrada",len(fl["links"]))
(STAGE/"art.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
agora=datetime(2026,12,29,14,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(STAGE/"sitemap.xml").read_text(encoding="utf-8");sn=(STAGE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-29T14:00:00-03:00</news:publication_date>\n"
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
