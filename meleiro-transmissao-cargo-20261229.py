#!/usr/bin/env python3
"""29/12 12:43 Maikon: Meleiro transmissao de cargo Nino -> Jonas."""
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
'.pl-servico-card{background:linear-gradient(145deg,#1e3a8a,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(30,58,138,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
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
slug="meleiro-transmissao-cargo-prefeito-nino-vice-jonas-30-dias-4-janeiro"
capa="meleiro-transmissao-cargo-convite-20261229-limpo.webp"
og="meleiro-transmissao-cargo-convite-20261229-og-limpo.jpg"
src=ML/"f2/f2094984643386453a37289c18c7d8203733cf811f329df206eea50667fe7bc8.jpg"
im=Image.open(src).convert("RGB");print("convite",im.size)
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=86);print(capa)
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88);print(og)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
assert not any("Ostetto" in json.dumps(d,ensure_ascii=False) for d in dados)
ordem_max=max(d.get("ordem",0) for d in dados)
corpo=[
 "O prefeito de Meleiro, Anderson Scarduelli, o Nino, do PL, transmite temporariamente o cargo ao vice-prefeito Jonas Costa Ostetto, do Progressistas, que ficará à frente da Prefeitura pelos próximos 30 dias.",
 "A solenidade de transmissão de cargo será na segunda-feira, 4 de janeiro de 2027, às 10h, no Gabinete do Prefeito, na Prefeitura de Meleiro. O ato é aberto à comunidade, e a Prefeitura convida autoridades, lideranças e moradores para acompanhar a cerimônia.",
 "Com a transmissão, Jonas Costa Ostetto assume temporariamente o comando do Executivo municipal durante o período de 30 dias.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Meleiro. Narração: repórter do Portal LivreSom."]
art={
 "slug":slug,"data":"2026-12-29","hora":"12:43",
 "imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Política · Meleiro · 29/12, 12:43","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"",
 "audio":slug+".mp3",
 "titulo":"Meleiro: prefeito Nino transmite o cargo ao vice Jonas por 30 dias na segunda, 4 de janeiro",
 "subtitulo":"Solenidade aberta à comunidade será às 10h, no Gabinete do Prefeito; Anderson Scarduelli (PL) passa temporariamente o comando do Executivo a Jonas Costa Ostetto (Progressistas)",
 "resumo":"Transmissão de cargo em Meleiro: prefeito Anderson Scarduelli, o Nino (PL), passa temporariamente o comando ao vice Jonas Costa Ostetto (Progressistas) por 30 dias, em solenidade aberta segunda, 4 de janeiro de 2027, às 10h, no Gabinete do Prefeito",
 "cidade":"Meleiro","cidade_key":"meleiro","cidades_keys":["meleiro"],
 "categoria":"Política","categoria_key":"politica",
 "imagem_credito":"Convite oficial da solenidade de transmissão de cargo em Meleiro. Imagem: Prefeitura de Meleiro/divulgação",
 "img_alt":"Convite oficial da Prefeitura de Meleiro para a solenidade de transmissão temporária do cargo de prefeito, dia 4 de janeiro de 2027, às 10h, no Gabinete do Prefeito",
 "fonte_nome":"Prefeitura de Meleiro, 29/12/2026",
 "fontes":[{"titulo":"Prefeitura de Meleiro — Convite: transmissão temporária do cargo de prefeito de Anderson Scarduelli (Nino) ao vice Jonas Costa Ostetto por 30 dias, segunda 04/01/2027 às 10h no Gabinete do Prefeito","slug_curto":"MELEIRO2026-02"}],
 "corpo":corpo}
audio(art["audio"],
 "Meleiro: prefeito Nino transmite o cargo ao vice Jonas por trinta dias, na segunda, quatro de janeiro. "
 "O prefeito Anderson Scarduelli, o Nino, do P L, transmite temporariamente o cargo ao vice-prefeito Jonas Costa Ostetto, do Progressistas, que ficará à frente da Prefeitura pelos próximos trinta dias. "
 "A solenidade será na segunda-feira, quatro de janeiro de dois mil e vinte e sete, às dez horas da manhã, no Gabinete do Prefeito, na Prefeitura de Meleiro. "
 "O ato é aberto à comunidade, e a Prefeitura convida autoridades, lideranças e moradores para acompanhar a cerimônia. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Meleiro. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k")
dados.insert(1,art)
bloco=cards("🏛️ Transmissão de cargo em Meleiro",[
 ("📅 Segunda, 04/01/2027",["Às 10h","Solenidade aberta à comunidade"]),
 ("📍 Gabinete do Prefeito",["Prefeitura de Meleiro","Autoridades, lideranças e moradores convidados"]),
 ("🔁 30 dias",["Nino (PL) transmite temporariamente","Vice Jonas Costa Ostetto (Progressistas) assume o Executivo"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>O prefeito de Meleiro"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "MELEIRO2026-02" in pagina and "Ostetto" in pagina and "04/01/2027" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
r=subprocess.run(["python3","tools/fonte_curta.py","registrar","MELEIRO2026-02",
 "Prefeitura de Meleiro — Convite: transmissão temporária do cargo de prefeito de Anderson Scarduelli (Nino) ao vice Jonas Costa Ostetto por 30 dias, segunda 04/01/2027 às 10h no Gabinete do Prefeito",
 "https://www.meleiro.sc.gov.br/",slug],cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout,r.stderr);assert r.returncode==0
agora=datetime(2026,12,29,12,43,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-29T12:43:00-03:00</news:publication_date>\n"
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
