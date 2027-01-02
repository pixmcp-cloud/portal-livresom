#!/usr/bin/env python3
"""Edicao 14h 02/01/2027: item 1144 do coletor (servico praia Gaivota).
Itens 1143/1145/1148 seguem apurar sem confirmacao primaria. Sem revarrer."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
REM=Path("/tmp/remote1400"); STAGE=Path("/tmp/stage1400"); STAGE.mkdir(exist_ok=True)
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
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#0a4d8c);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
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
    print("tts",nome,x.stdout[:300]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout,"voz divergente "+x.stdout[:300]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
def travas(pagina):
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert len(dados) in (676,677) and dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and dados[0].get("fixado")
slug="balneario-gaivota-cinco-perigos-praia-verao-como-se-proteger"
assert slug not in {d["slug"] for d in dados}
fontes=[
 ("GAIVOTA2027-01","Corpo de Bombeiros Militar de SC (CBMSC) — alta temporada da Operação Estação Verão 2026/2027: guarda-vidas, aplicativo CBMSC Cidadão, pulseiras de identificação e emergência 193",
  "https://www.cbm.sc.gov.br/index.php/area-noticias-geral/noticias-institucionais/cbmsc-comeca-alta-temporada-da-operacao-estacao-verao-com-reforco-de-guarda-vidas-do-litoral-ao-interior-nesta-semana"),
 ("GAIVOTA2027-02","Ministério da Saúde — insolação: prevenção, primeiros socorros e SAMU 192",
  "https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/i/insolacao"),
 ("GAIVOTA2027-03","Gaiva TV — cinco situações de perigo na praia em Balneário Gaivota neste verão, 02/01/2027",
  "https://www.instagram.com/p/DhsiqGojAtT/")]
corpo=[
 "Quem vai à praia em Balneário Gaivota neste verão precisa ficar atento a cinco situações de perigo: afogamentos, águas-vivas, temporais, crianças desaparecidas e insolação. O alerta foi reunido neste sábado (2) pela Gaiva TV, e o Portal LivreSom conferiu as orientações nas fontes oficiais do Corpo de Bombeiros Militar de Santa Catarina (CBMSC) e do Ministério da Saúde. O serviço é gratuito: em emergência na praia, acione o guarda-vidas mais próximo ou ligue para o Corpo de Bombeiros pelo 193; em emergência de saúde, o SAMU atende pelo 192.",
 "Contra afogamento, a orientação do CBMSC é escolher praia com guarda-vidas e entrar na água sempre em frente aos postos, no horário de atuação das equipes, respeitando as bandeiras e a sinalização. Antes de sair de casa, o banhista pode consultar no aplicativo CBMSC Cidadão, gratuito para Android e iOS, as condições do mar, as bandeiras e os postos ativos mais próximos. A alta temporada da Operação Estação Verão 2026/2027 segue até 14 de fevereiro, com postos a cada 400 metros nas praias protegidas.",
 "Se houver águas-vivas, saia da água e procure o posto de guarda-vidas, que faz o primeiro atendimento e orienta os próximos passos; não volte ao mar no mesmo ponto enquanto houver animais na água. Com temporal se aproximando, com raios ou ventania, saia do mar e da faixa de areia e aguarde em local abrigado até o tempo firmar — neste sábado (2) e no domingo (3) vale aviso amarelo de tempestade do INMET para a região até as 23h59, como já publicado nesta página do Portal.",
 "Para as crianças, todos os postos de guarda-vidas distribuem gratuitamente pulseiras de identificação, que ajudam no reencontro com os responsáveis em caso de criança perdida: basta procurar o posto ativo mais próximo ao chegar à praia. Contra a insolação, o Ministério da Saúde orienta evitar o sol entre as 10h e as 16h, beber muitos líquidos, usar protetor solar com FPS 30 ou mais, roupas leves e procurar sombra nos horários mais quentes. Em caso de mal-estar pelo calor, leve a pessoa para local fresco e à sombra e, em situação grave, acione o SAMU pelo 192.",
 "Redação do Portal LivreSom, com informações do CBMSC, do Ministério da Saúde e da Gaiva TV."]
ordem_max=max(d.get("ordem",0) for d in dados)
art={"slug":slug,"data":"2027-01-02","hora":"14:00",
 "imagem":"balneario-gaivota-cinco-perigos-praia-verao-20270102-limpo.webp","img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Serviço · Balneário Gaivota · 02/01, 14:00","data_cat":"","data_city":"",
 "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug+".mp3",
 "titulo":"Balneário Gaivota: cinco perigos na praia neste verão e o que fazer para se proteger",
 "subtitulo":"Afogamentos, águas-vivas, temporais, crianças desaparecidas e insolação: orientações do CBMSC e do Ministério da Saúde para quem vai à orla",
 "resumo":"Praia em Balneário Gaivota neste verão: cinco perigos exigem atenção — afogamentos, águas-vivas, temporais, crianças desaparecidas e insolação. Veja as orientações do CBMSC e do Ministério da Saúde e os telefones 193 e 192.",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
 "categoria":"Serviço","categoria_key":"servico","imagem_credito":"Imagem ilustrativa",
 "img_alt":"Posto de guarda-vidas de madeira com bandeira vermelha e amarela em praia larga de verão, com guarda-vidas observando o mar e famílias na areia",
 "fonte_nome":"CBMSC, Ministério da Saúde e Gaiva TV, 02/01/2027",
 "fontes":[{"titulo":t,"slug_curto":c} for c,t,u in fontes],"corpo":corpo}
src=BASE/"instagram/edicao-1400-20270102/media-generation-foto-jornal-stica-foto-realist-0-63035aa2-d6d3-4348-a738-e594bd985e2d.webp"
im=Image.open(src).convert("RGB");print("foto",im.size)
timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/art["imagem"],quality=76)
og="balneario-gaivota-cinco-perigos-praia-verao-20270102-og-limpo.jpg"
timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=86)
print("capa bytes",(BASE/"images"/art["imagem"]).stat().st_size,"og",(BASE/"images"/og).stat().st_size)
audio(art["audio"],
 "Balneário Gaivota: cinco perigos na praia neste verão e o que fazer para se proteger. "
 "Quem vai à orla precisa ficar atento a afogamentos, águas-vivas, temporais, crianças desaparecidas e insolação. "
 "Contra afogamento, o Corpo de Bombeiros Militar de Santa Catarina orienta entrar na água sempre em frente aos postos de guarda-vidas, respeitando as bandeiras. No aplicativo CBMSC Cidadão dá para consultar as condições do mar e os postos ativos mais próximos. "
 "Se houver águas-vivas, saia da água e procure o posto de guarda-vidas. Com temporal se aproximando, saia do mar e da faixa de areia. "
 "Para as crianças, os postos distribuem gratuitamente pulseiras de identificação. Contra a insolação, o Ministério da Saúde orienta evitar o sol entre as dez da manhã e as quatro da tarde, beber muitos líquidos e procurar sombra. "
 "Em emergência na praia, ligue para o Corpo de Bombeiros pelo um nove três. Em emergência de saúde, o SAMU atende pelo um nove dois. "
 "Redação do Portal LivreSom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(2 if len(dados)>1 and dados[1].get("hora")=="14:00" and dados[1].get("data")=="2027-01-02" else 1,art)
pagina=gp.render_artigo(art,dados)
ancora="<p>"+corpo[0][:40];assert ancora in pagina
bloco=cards("🏖️ Cinco perigos na praia da Gaivota — como se proteger",[
 ("🌊 Afogamentos",["Entre na água em frente ao posto de guarda-vidas","Respeite bandeiras e sinalização (CBMSC)"]),
 ("🪼 Águas-vivas",["Saia da água e procure o posto","Não volte ao mar no mesmo ponto"]),
 ("⛈️ Temporais",["Saia do mar e da areia com raios/ventania","Aviso amarelo do INMET sábado e domingo até 23h59"]),
 ("🧒 Crianças desaparecidas",["Pulseira de identificação gratuita nos postos","Procure o posto ativo mais próximo"]),
 ("☀️ Insolação",["Evite o sol das 10h às 16h","Água, sombra e protetor FPS 30+ (Ministério da Saúde)"]),
 ("📞 Emergência",["Corpo de Bombeiros: 193","SAMU: 192"])])
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
travas(pagina)
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# fontes-links local + stage a partir do remoto (sem Brasil e Mundo nao publicado)
for alvo,base_fl in [(BASE/"fontes-links.json",json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8"))),
                     (STAGE/"fontes-links.json",json.loads((BASE/"fontes-links.json").read_text(encoding="utf-8")))]:
    for c,t,u in fontes:
        assert base_fl["links"].get(c,{}).get("materia",slug)==slug,c
        if c in base_fl["links"]: continue
        base_fl["links"][c]={"criado":"2027-01-02","materia":slug,"titulo":t,"url":u}
    alvo.write_text(json.dumps(base_fl,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# home-audio
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True).stdout.strip())
vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
print(art["audio"],round(dur,1),[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
ha[slug]={"seconds":round(dur,3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# sitemap stage a partir do remoto
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
sm=sm if u in sm else sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-02</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
(STAGE/"sitemap.xml").write_text(sm,encoding="utf-8")
# sitemap local (mantem Brasil e Mundo local)
sml=(BASE/"sitemap.xml").read_text(encoding="utf-8")
if u not in sml:
    sml=sml.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-02</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    (BASE/"sitemap.xml").write_text(sml,encoding="utf-8")
# sitemap-news (local = remoto): entrada 14:00 + poda 48h
agora=datetime(2027,1,2,14,0,tzinfo=timezone(timedelta(hours=-3)))
sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2027-01-02T14:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>");sn=sn if u in sn else sn[:idx]+entrada+sn[idx:]
limite=agora-timedelta(hours=48);blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S)
vistos,manter,removidos=set(),[],[]
for b in blocos:
    loc=re.search(r"<loc>([^<]+)</loc>",b).group(1)
    dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
    if loc in vistos or dt<limite or dt>agora+timedelta(minutes=10): removidos.append(loc);continue
    vistos.add(loc);manter.append(b)
cab=sn[:sn.find("  <url>")]
(BASE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
print("sitemap-news manter",len(manter),"removidos",len(removidos),"catalogo",len(dados))
print("OK edicao 1400",slug)
