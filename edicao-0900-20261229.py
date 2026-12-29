#!/usr/bin/env python3
"""29/12 09h edicao executa coletor: itens 950 (Palio Januaria) e 955/957 (onibus BR-101)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE=Path(__file__).resolve().parent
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
'.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#b91c1c);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(127,29,29,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#fde68a;margin-bottom:6px}'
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
def capa_og(src_path,capa,og):
    im=Image.open(src_path).convert("RGB")
    for q in (82,74,66,58,50):
        timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=q)
        if (BASE/"images"/capa).stat().st_size<=120000: break
    print(capa,(BASE/"images"/capa).stat().st_size)
    timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=82)
    print(og,(BASE/"images"/og).stat().st_size)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
ordem_max=max(d.get("ordem",0) for d in dados)

# ---------- 1. Sombrio Palio (item 950) ----------
slug1="sombrio-fiat-palio-vermelho-furtado-januaria-madrugada-terca-29-dezembro"
capa1="sombrio-palio-vermelho-januaria-20261229-limpo.webp"
og1="sombrio-palio-vermelho-januaria-20261229-og-limpo.jpg"
capa_og(Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-realista-3-2-0-891959ba-3cd8-4dfe-93f6-835436f28be7.webp",capa1,og1)
corpo1=[
 "Um Fiat Palio vermelho, de placas IJY0G59, foi furtado na madrugada desta terça-feira (29) na Januária, em Sombrio, segundo o Portal C1. O registro divulgado pelo veículo aponta o furto por volta das 00h14, e o paradeiro do carro seguia desconhecido até a publicação da informação.",
 "Até a manhã desta terça-feira, o Portal LivreSom não localizou confirmação oficial da Polícia Militar ou da Polícia Civil de Sombrio sobre a ocorrência. Por isso, os dados acima são os divulgados pelo Portal C1, e a matéria será atualizada nesta mesma página se houver confirmação oficial, localização do veículo ou novas informações da família.",
 "Quem tiver visto o Palio vermelho de placas IJY0G59, ou souber onde ele está, deve avisar a Polícia Militar pelo telefone 190. A orientação é não abordar o veículo nem tentar recuperá-lo por conta própria: anote o local, o horário e a direção em que o carro foi visto e repasse à polícia, que pode manter o sigilo de quem informa.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Portal C1. Narração: repórter do Portal LivreSom."]
art1={
 "slug":slug1,"data":"2026-12-29","hora":"09:00",
 "imagem":capa1,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+2,
 "label":"Segurança · Sombrio · 29/12, 09:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/","autor_foto":"",
 "audio":slug1+".mp3",
 "titulo":"Sombrio: Fiat Palio vermelho é furtado na Januária na madrugada desta terça (29)",
 "subtitulo":"Carro de placas IJY0G59 foi levado por volta das 00h14, segundo o Portal C1; quem souber do paradeiro deve ligar para a Polícia Militar no 190",
 "resumo":"Sombrio: Fiat Palio vermelho de placas IJY0G59 foi furtado na Januária na madrugada desta terça (29), por volta das 00h14, segundo o Portal C1; paradeiro desconhecido e informações pelo 190",
 "cidade":"Sombrio","cidade_key":"sombrio","cidades_keys":["sombrio"],
 "categoria":"Segurança","categoria_key":"seguranca",
 "imagem_credito":"Imagem ilustrativa de um Fiat Palio vermelho em rua residencial à noite. O carro da imagem não é o veículo furtado",
 "img_alt":"Fiat Palio hatch vermelho estacionado em rua residencial à noite, sob luz de poste, em imagem ilustrativa",
 "fonte_nome":"Portal C1, 29/12/2026",
 "fontes":[{"titulo":"Portal C1 — Fiat Palio vermelho de placas IJY0G59 furtado na Januária, em Sombrio, na madrugada de terça-feira (29/12/2026), por volta das 00h14","slug_curto":"SOMBRIO2026-01"}],
 "corpo":corpo1}
audio(art1["audio"],
 "Sombrio: Fiat Palio vermelho é furtado na Januária na madrugada desta terça-feira, dia vinte e nove. "
 "Segundo o Portal C1, o carro, de placas I J Y zero G cinco nove, foi levado por volta das zero hora e quatorze minutos, e o paradeiro seguia desconhecido até a publicação da informação. "
 "Até a manhã desta terça-feira, o Portal LivreSom não localizou confirmação oficial da Polícia Militar ou da Polícia Civil de Sombrio sobre a ocorrência, e a matéria será atualizada se o veículo for localizado. "
 "Quem tiver visto o Palio vermelho ou souber onde ele está deve avisar a Polícia Militar pelo telefone cento e noventa, sem abordar o veículo. "
 "Por Máikon Cristian, Portal LivreSom, com informações do Portal C1. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
bloco1=cards("🚗 Palio furtado na Januária — o que se sabe",[
 ("🔴 O veículo",["Fiat Palio vermelho","Placas IJY0G59"]),
 ("📍 Onde e quando",["Januária, Sombrio","Madrugada desta terça (29), por volta das 00h14","Segundo o Portal C1"]),
 ("📞 Como ajudar",["Polícia Militar: 190","Não aborde o veículo","Informe local, horário e direção em que foi visto"]),
])

# ---------- 2. Ararangua onibus (itens 955/957) ----------
slug2="ararangua-onibus-lise-turismo-pega-fogo-br-101-33-ocupantes-ilesos"
capa2="ararangua-onibus-incendio-br-101-sanga-toca-20261229-limpo.webp"
og2="ararangua-onibus-incendio-br-101-sanga-toca-20261229-og-limpo.jpg"
capa_og(Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-realista-3-2-0-719e72f5-647f-4ffa-8e6e-42c03d507bfa.webp",capa2,og2)
corpo2=[
 "Um ônibus de turismo pegou fogo na noite de segunda-feira (28) na marginal da BR-101, no bairro Sanga da Toca, em Araranguá, perto da unidade da Polícia Rodoviária Federal (PRF). Segundo o 2Linhas, o veículo era da empresa Lise Turismo, levava 33 ocupantes e todos conseguiram desembarcar a tempo, sem feridos. O ônibus seguia para Rivera, no Uruguai, segundo o Diário do Transporte e o Vitrine do Sul.",
 "O horário divulgado varia entre as fontes: os veículos que noticiaram ainda na noite de segunda-feira falam em ocorrência por volta das 20h, enquanto o 2Linhas registra 20h29. Segundo o 2Linhas, quando o Corpo de Bombeiros chegou o ônibus já estava tomado pelas chamas, e foram usados cerca de 10 mil litros de água e três galões de líquido gerador de espuma no combate. Bombeiros, PRF e a concessionária da rodovia atenderam a ocorrência.",
 "Uma passageira relatou ao 2Linhas cheiro forte de óleo e fumaça na traseira antes do alerta, e passageiros perderam bagagens, documentos e pertences no incêndio. Uma possível falha no sistema de freios foi citada como hipótese preliminar pelos veículos que cobriram o caso, mas a causa do incêndio ainda não foi confirmada oficialmente.",
 "Até a manhã desta terça-feira (29), o Portal LivreSom não localizou nota oficial do Corpo de Bombeiros, da PRF ou da empresa com o balanço da ocorrência, a situação da via e a assistência aos passageiros. A matéria será atualizada nesta mesma página quando houver confirmação oficial. Em emergência na rodovia, os telefones são Bombeiros 193 e PRF 191.",
 "Por Maikon Cristian — Portal LivreSom, com informações do 2Linhas, do Diário do Transporte e do Vitrine do Sul. Narração: repórter do Portal LivreSom."]
art2={
 "slug":slug2,"data":"2026-12-29","hora":"09:00",
 "imagem":capa2,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
 "destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Trânsito · Araranguá · 29/12, 09:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/","autor_foto":"",
 "audio":slug2+".mp3",
 "titulo":"Araranguá: ônibus da Lise Turismo pega fogo na BR-101 e 33 ocupantes escapam ilesos",
 "subtitulo":"Incêndio na noite de segunda-feira (28), na marginal da BR-101 na Sanga da Toca, destruiu o ônibus que seguia para Rivera, no Uruguai; causa ainda não foi confirmada oficialmente",
 "resumo":"Araranguá: ônibus da Lise Turismo com 33 ocupantes pegou fogo na noite de segunda (28) na marginal da BR-101, na Sanga da Toca; todos saíram ilesos, segundo o 2Linhas, e a causa segue sem confirmação oficial",
 "cidade":"Araranguá","cidade_key":"ararangua","cidades_keys":["ararangua"],
 "categoria":"Trânsito","categoria_key":"transito",
 "imagem_credito":"Imagem ilustrativa de ônibus de turismo em chamas em rodovia à noite, com bombeiros combatendo o fogo. A imagem não é do incêndio de Araranguá",
 "img_alt":"Ônibus de turismo branco em chamas no acostamento de rodovia à noite, com bombeiros combatendo o fogo com mangueiras, em imagem ilustrativa",
 "fonte_nome":"2Linhas, Diário do Transporte e Vitrine do Sul, 28 e 29/12/2026",
 "fontes":[
  {"titulo":"2Linhas — ônibus da Lise Turismo destruído por incêndio na marginal da BR-101, na Sanga da Toca, em Araranguá, na noite de 28/12/2026, com 33 ocupantes ilesos","slug_curto":"ARARANGUA2026-04"},
  {"titulo":"Diário do Transporte — ônibus com destino a Rivera, no Uruguai, pega fogo na BR-101 em Araranguá na noite de segunda-feira (28/12/2026), sem registro de feridos","slug_curto":"ARARANGUA2026-05"}],
 "corpo":corpo2}
audio(art2["audio"],
 "Araranguá: ônibus da Lise Turismo pega fogo na BR cento e um e trinta e três ocupantes escapam ilesos. "
 "O incêndio foi na noite de segunda-feira, dia vinte e oito, na marginal da BR cento e um, no bairro Sanga da Toca, perto da unidade da Polícia Rodoviária Federal. Segundo o Dois Linhas, todos os trinta e três ocupantes conseguiram desembarcar a tempo, sem feridos, e o ônibus, que seguia para Rivera, no Uruguai, ficou destruído. "
 "Quando o Corpo de Bombeiros chegou, o veículo já estava tomado pelas chamas, e foram usados cerca de dez mil litros de água no combate. Passageiros perderam bagagens, documentos e pertences. "
 "Uma possível falha nos freios foi citada como hipótese preliminar, mas a causa ainda não foi confirmada oficialmente. Até a manhã desta terça-feira, não havia nota oficial dos Bombeiros, da PRF ou da empresa. "
 "Por Máikon Cristian, Portal LivreSom, com informações do Dois Linhas, do Diário do Transporte e do Vitrine do Sul. Narração: repórter do Portal LivreSom.",
 "avocado_v2:melody")
bloco2=cards("🚌 Ônibus incendiado na BR-101 — o que se sabe",[
 ("📍 Onde e quando",["Marginal da BR-101, Sanga da Toca, Araranguá","Noite de segunda-feira (28), por volta das 20h — 20h29 segundo o 2Linhas"]),
 ("🧑‍🤝‍🧑 Ocupantes",["33 pessoas, todas ilesas segundo o 2Linhas","Bagagens, documentos e pertences foram perdidos"]),
 ("🔥 Combate e causa",["Cerca de 10 mil litros de água, segundo o 2Linhas","Causa sem confirmação oficial; falha nos freios é só hipótese preliminar"]),
 ("📞 Emergência",["Bombeiros: 193","PRF: 191"]),
])

for art in (art1,art2):
    assert art["slug"] not in {d["slug"] for d in dados}, art["slug"]
dados.insert(1,art1); dados.insert(2,art2)
for art,bloco,og in ((art1,bloco1,og1),(art2,bloco2,og2)):
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+art["corpo"][0][:40]
    assert ancora in pagina, ancora
    pagina=pagina.replace(ancora,bloco+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{og}")
    pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    for f in art["fontes"]: assert f["slug_curto"] in pagina
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for art in (art1,art2):
    mp3=BASE/"audios"/art["audio"]
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
    ha[art["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
    print("home-audio",art["slug"],ha[art["slug"]])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados))
fontes_reg=[
 ("SOMBRIO2026-01",art1["fontes"][0]["titulo"],"https://www.instagram.com/reel/DhhNrPaO_gi/",slug1),
 ("ARARANGUA2026-04",art2["fontes"][0]["titulo"],"https://www.instagram.com/p/DhhF3FnpUxu/",slug2),
 ("ARARANGUA2026-05",art2["fontes"][1]["titulo"],"https://diariodotransporte.com.br/2026/12/28/onibus-com-destino-ao-uruguai-pega-fogo-na-br-101-em-ararangua-sc-na-noite-desta-segunda-feira-28/",slug2),
]
for curto,titulo,url,slug in fontes_reg:
    r=subprocess.run(["python3","tools/fonte_curta.py","registrar",curto,titulo,url,slug],cwd=BASE,capture_output=True,text=True)
    print("fonte",curto,r.stdout,r.stderr);assert r.returncode==0
agora=datetime(2026,12,29,9,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art in (art2,art1):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-29T09:00:00-03:00</news:publication_date>\n"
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
