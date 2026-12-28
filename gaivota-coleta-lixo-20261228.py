#!/usr/bin/env python3
"""28/12 20:14 Maikon: Gaivota coleta lixo reforçada, autoria Jorge Pimentel."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
ML=BASE.parent/"user/media_library/image"
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w,h=im.size;lw=int(w*0.30);lh=int(logo.height*lw/logo.width)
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
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{margin:18px 0}.pl-galeria img{width:100%;border-radius:16px}.pl-galeria figcaption{font-size:.9rem;opacity:.8;margin-top:6px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def galeria(img,alt,leg):
    return f'<figure class="pl-galeria"><img src="/images/{img}" alt="{alt}" loading="lazy"><figcaption>{leg}</figcaption></figure>'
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

slug="balneario-gaivota-coleta-lixo-reforcada-fim-ano-tres-caminhoes-40-toneladas-dia"
capa="gaivota-coleta-lixo-caminhao-fim-ano-20261228-limpo.webp"
og="gaivota-coleta-lixo-caminhao-fim-ano-20261228-og-limpo.jpg"
g1="gaivota-coleta-lixo-equipe-rua-fim-ano-20261228-limpo.webp"
im=Image.open(ML/"1f/1f85be4b9b711fe9caf5a32a947e4f2fade8357fde02d84d2f649a9e38bae030.jpg").convert("RGB")
timbra(inteiro_blur(im,1200,675)).save(BASE/"images"/capa,quality=84)
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
im2=Image.open(ML/"80/802aa59aac96ea68663645732ba63182d53a3eca9c5c78197c7a254b980ed91c.jpg").convert("RGB")
timbra(inteiro_blur(im2,1200,800)).save(BASE/"images"/g1,quality=84)
print(capa,g1)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "O serviço de coleta de lixo em Balneário Gaivota está reforçado neste final de ano, durante a temporada de festas. Segundo o diretor-presidente do Serviço Autônomo Municipal de Água e Esgoto (SAMAE), responsável pela administração do setor no município, Josias Padilha, a empresa contratada está atuando com três caminhões para atender à demanda de moradores, veranistas, restaurantes, hotéis e pousadas.",
 "Além dos três dias normais de atendimento em cada rota, foi adicionado um terceiro caminhão, que faz um terceiro turno. O serviço não para: mantém o funcionamento normal mesmo em dias de chuva ou feriados.",
 "De acordo com o SAMAE, o volume de resíduos cresce consideravelmente nesta época do ano e atinge uma média de 40 toneladas de lixo coletadas por dia. Por conta da alta demanda, atrasos pontuais podem ocorrer nos horários habituais, mas o órgão reforça que o caminhão não deixa de passar.",
 "Em caso de dúvidas ou para mais informações, a população pode entrar em contato diretamente com o plantão do SAMAE pelo telefone (48) 7602-8154.",
 "Jorge Pimentel, com informações do SAMAE de Balneário Gaivota. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-28","hora":"20:14",
 "imagem":capa,"img_w":1200,"img_h":675,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Serviço · Balneário Gaivota · 28/12, 20:14","data_cat":"","data_city":"",
 "autor":"Jorge Pimentel","autor_url":"/pimentel.html","autor_foto":"/jorge-pimentel-colunista-20261215-480.webp",
 "audio":slug+".mp3",
 "titulo":"Balneário Gaivota reforça coleta de lixo no fim de ano: três caminhões e 40 toneladas por dia",
 "subtitulo":"SAMAE adicionou terceiro caminhão em terceiro turno, além dos três dias normais de cada rota; serviço segue mesmo com chuva ou feriado e plantão atende pelo (48) 7602-8154",
 "resumo":"Coleta de lixo reforçada em Balneário Gaivota no fim de ano: três caminhões, terceiro turno, média de 40 toneladas por dia e plantão do SAMAE pelo (48) 7602-8154",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
 "categoria":"Serviço","categoria_key":"servico",
 "imagem_credito":"Caminhão da coleta de lixo em rua de Balneário Gaivota. Foto: arquivo SAMAE",
 "img_alt":"Caminhão branco de coleta de lixo em cruzamento de Balneário Gaivota, com coletor caminhando ao lado e prédios ao fundo",
 "fonte_nome":"SAMAE de Balneário Gaivota, 28/12/2026",
 "fontes":[{"titulo":"Prefeitura de Balneário Gaivota — coleta de lixo reforçada no fim de ano, SAMAE, 28/12/2026","slug_curto":"GAIVOTA2026-07"}],
 "corpo":corpo}
audio(art["audio"],
 "Balneário Gaivota reforça a coleta de lixo no fim de ano: três caminhões e quarenta toneladas por dia. "
 "Segundo o diretor-presidente do SAMAE, Josias Padilha, a empresa contratada está atuando com três caminhões para atender moradores, veranistas, restaurantes, hotéis e pousadas. "
 "Além dos três dias normais de atendimento em cada rota, foi adicionado um terceiro caminhão, que faz um terceiro turno. O serviço não para, mesmo em dias de chuva ou feriados. "
 "O volume de resíduos atinge uma média de quarenta toneladas coletadas por dia nesta época. Atrasos pontuais podem ocorrer nos horários habituais, mas o SAMAE reforça que o caminhão não deixa de passar. "
 "Dúvidas e informações pelo plantão do SAMAE: quarenta e oito, sete seis zero dois, oito um cinco quatro. "
 "Jorge Pimentel, com informações do SAMAE de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
bloco=cards("🗑️ Coleta de lixo reforçada — Balneário Gaivota",[
 ("🚛 3 caminhões",["Terceiro caminhão em terceiro turno","Além dos 3 dias normais de cada rota"]),
 ("🌧️ Não para",["Funcionamento normal mesmo com chuva ou feriado","Atrasos pontuais podem ocorrer, mas o caminhão passa"]),
 ("⚖️ 40 toneladas/dia",["Média de lixo coletado nesta época do ano","Moradores, veranistas, restaurantes, hotéis e pousadas"]),
 ("☎️ Plantão SAMAE",["(48) 7602-8154","Dúvidas e informações"]),
])+galeria(g1,"Equipe de coleta colocando sacos de lixo na traseira do caminhão em rua de Balneário Gaivota",
 "Equipe da coleta durante o recolhimento em Balneário Gaivota. Foto: arquivo SAMAE")
pagina=gp.render_artigo(art,dados)
ancora="<p>O serviço de coleta"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "GAIVOTA2026-07" in pagina and "(48) 7602-8154" in pagina and "40 toneladas" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
r=subprocess.run(["python3","tools/fonte_curta.py","registrar","GAIVOTA2026-07",
 "Prefeitura de Balneário Gaivota — coleta de lixo reforçada no fim de ano, SAMAE, 28/12/2026",
 "https://balneariogaivota.sc.gov.br",slug],cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout,r.stderr);assert r.returncode==0

agora=datetime(2026,12,28,20,14,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T20:14:00-03:00</news:publication_date>\n"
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
(BASE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap-news manter",len(manter),"removidos",len(removidos))
