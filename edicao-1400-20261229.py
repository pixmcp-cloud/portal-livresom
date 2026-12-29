#!/usr/bin/env python3
"""29/12 14h edicao executa coletor: itens 972, 973 e 974; 975 apurar."""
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
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max=max(d.get("ordem",0) for d in dados)
IMG=Path.home()/"workspace/imagine_media"
ARTS=[
 dict(
  slug="sombrio-pm-recupera-moto-ciclomotor-furtados-lavoura-milho-januaria",
  raw="media-generation-foto-jornal-stica-realista-3-2-0-337657b0-c703-41f5-a1fb-42175fa1e522.webp",
  capa="sombrio-moto-ciclomotor-recuperados-januaria-20261229-limpo.webp",
  og="sombrio-moto-ciclomotor-recuperados-januaria-20261229-og-limpo.jpg",
  titulo="Sombrio: PM recupera moto e ciclomotor furtados em lavoura de milho na Januária",
  subtitulo="Veículos furtados de um pátio de veículos foram localizados na manhã desta terça-feira (29) e restituídos ao responsável pelo pátio",
  resumo="Sombrio: Polícia Militar recuperou na manhã desta terça (29) uma motocicleta e um ciclomotor furtados de um pátio de veículos, achados em lavoura de milho na Januária e restituídos ao responsável",
  cidade="Sombrio", cidade_key="sombrio", categoria="Segurança", categoria_key="seguranca",
  label="Segurança · Sombrio · 29/12, 14:00",
  credito="Imagem ilustrativa de motocicleta e ciclomotor na borda de lavoura de milho. A imagem não é dos veículos recuperados na Januária",
  alt="Motocicleta e ciclomotor encostados na borda de lavoura de milho verde, com policial ao fundo, em imagem ilustrativa",
  fonte_nome="Polícia Militar e 2Linhas, 29/12/2026",
  fontes=[{"titulo":"2Linhas — Polícia Militar recupera motocicleta e ciclomotor furtados de pátio de veículos em Sombrio, localizados em lavoura de milho na Januária na manhã de 29/12/2026 e restituídos ao responsável pelo pátio","slug_curto":"SOMBRIO2026-04"}],
  fonte_url="https://www.instagram.com/p/DhicCvws9CN/",
  voz="avocado_v2:vdc_5723_pt_br_2324b424",
  corpo=[
   "A Polícia Militar recuperou, na manhã desta terça-feira (29), uma motocicleta e um ciclomotor que haviam sido furtados de um pátio de veículos em Sombrio. Os dois veículos foram localizados em uma lavoura de milho na Januária, segundo a Polícia Militar e o 2Linhas.",
   "Após a recuperação, a motocicleta e o ciclomotor foram restituídos ao responsável pelo pátio. O Portal LivreSom atualizará esta matéria assim que houver confirmação oficial sobre suspeitos do furto e sobre o andamento da investigação.",
   "Quem souber de veículo furtado ou abandonado pode avisar a Polícia Militar pelo telefone 190, sem mexer no veículo — a preservação do local ajuda na identificação e na investigação.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar e do 2Linhas. Narração: repórter do Portal LivreSom."],
  tts=("Sombrio: Polícia Militar recupera moto e ciclomotor furtados em lavoura de milho na Januária. "
   "Os dois veículos haviam sido furtados de um pátio de veículos e foram localizados na manhã desta terça-feira, dia vinte e nove, segundo a Polícia Militar e o Dois Linhas. "
   "Após a recuperação, a motocicleta e o ciclomotor foram restituídos ao responsável pelo pátio. O Portal LivreSom atualizará a matéria assim que houver confirmação oficial sobre suspeitos do furto. "
   "Quem souber de veículo furtado ou abandonado pode avisar a Polícia Militar pelo telefone cento e noventa. "
   "Por Máikon Cristian, Portal LivreSom, com informações da Polícia Militar e do Dois Linhas. Narração: repórter do Portal LivreSom."),
  cards_titulo="🏍️ Veículos recuperados na Januária — o que se sabe",
  cards=[("📍 Onde e quando",["Lavoura de milho na Januária, Sombrio","Manhã desta terça-feira (29)"]),
         ("🏍️ O que foi recuperado",["Uma motocicleta","Um ciclomotor","Furtados de um pátio de veículos"]),
         ("✅ Desfecho",["Veículos restituídos ao responsável pelo pátio"]),
         ("📞 Como ajudar",["Polícia Militar: 190","Não mexa em veículo abandonado"])]),
 dict(
  slug="balneario-gaivota-prefeitura-interdita-estabelecimento-incidente-eletrico-laudo-art",
  raw="media-generation-foto-jornal-stica-realista-3-2-0-11db4fab-1870-4d1d-8b41-36401bc9aaf4.webp",
  capa="balneario-gaivota-estabelecimento-interditado-incidente-eletrico-20261229-limpo.webp",
  og="balneario-gaivota-estabelecimento-interditado-incidente-eletrico-20261229-og-limpo.jpg",
  titulo="Balneário Gaivota: Prefeitura interdita estabelecimento após incidente elétrico; reabertura exige laudo",
  subtitulo="Nota oficial desta terça-feira (29) diz que o local tinha alvarás, que a manutenção interna cabe ao proprietário ou permissionário e que a retomada depende de Laudo Técnico Elétrico com ART",
  resumo="Balneário Gaivota: Prefeitura interditou estabelecimento onde ocorreu incidente elétrico relatado no domingo (27); reabertura exige revisão completa e Laudo Técnico Elétrico com ART, segundo nota oficial",
  cidade="Balneário Gaivota", cidade_key="gaivota", categoria="Cidade", categoria_key="cidade",
  label="Cidade · Balneário Gaivota · 29/12, 14:00",
  credito="Imagem ilustrativa de quiosque de praia fechado e isolado na orla. A imagem não é do estabelecimento interditado em Balneário Gaivota",
  alt="Quiosque de praia fechado com fita de isolamento amarela no calçadão da orla, em imagem ilustrativa",
  fonte_nome="Prefeitura de Balneário Gaivota, 29/12/2026",
  fontes=[{"titulo":"Prefeitura de Balneário Gaivota — nota de esclarecimento de 29/12/2026 sobre a interdição imediata de estabelecimento licenciado após incidente elétrico, com retomada condicionada a revisão completa e Laudo Técnico Elétrico com ART","slug_curto":"GAIVOTA2026-12"}],
  fonte_url="https://www.instagram.com/p/DhicD2dvSqY/",
  voz="avocado_v2:vdc_5723_pt_br_2324b424",
  corpo=[
   "A Prefeitura de Balneário Gaivota determinou a interdição imediata do estabelecimento licenciado onde ocorreu o incidente elétrico relatado no domingo (27), quando um casal relatou ter levado um choque ao encostar em um trailer de quiosque na praia. A medida foi anunciada nesta terça-feira (29) em nota de esclarecimento dos setores de Fiscalização e Vigilância Sanitária.",
   "Segundo a nota oficial, durante o licenciamento e as vistorias de rotina o estabelecimento apresentou a documentação exigida, incluindo os alvarás de funcionamento e sanitário. A Prefeitura ressalta que cabe ao proprietário ou permissionário assegurar a manutenção periódica e a conservação das instalações elétricas e estruturais internas.",
   "O estabelecimento permanece interditado. A retomada das atividades está condicionada à revisão completa das instalações por profissional habilitado e à apresentação de Laudo Técnico Elétrico, acompanhado da respectiva Anotação de Responsabilidade Técnica, a ART, comprovando as condições de segurança do local, de acordo com a nota.",
   "O Portal LivreSom atualizará esta matéria assim que houver confirmação oficial sobre o estado de saúde do casal, a causa da descarga e a manifestação do proprietário do estabelecimento. Em emergência na praia, o Corpo de Bombeiros atende pelo telefone 193 e a Polícia Militar, pelo 190.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."],
  tts=("Balneário Gaivota: Prefeitura interdita estabelecimento após incidente elétrico; reabertura exige laudo. "
   "A interdição imediata foi anunciada nesta terça-feira, dia vinte e nove, em nota dos setores de Fiscalização e Vigilância Sanitária, depois do incidente relatado no domingo, dia vinte e sete, quando um casal relatou ter levado um choque ao encostar em um trailer de quiosque na praia. "
   "Segundo a nota oficial, o estabelecimento tinha os alvarás de funcionamento e sanitário, e a manutenção das instalações internas cabe ao proprietário ou permissionário. "
   "O local permanece interditado, e a retomada depende de revisão completa por profissional habilitado e de Laudo Técnico Elétrico com A R T. "
   "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."),
  cards_titulo="⚡ Estabelecimento interditado na Gaivota — o que se sabe",
  cards=[("📍 O caso",["Incidente elétrico relatado no domingo (27)","Casal relatou choque ao encostar em trailer de quiosque na praia"]),
         ("🚫 Medida oficial",["Interdição imediata anunciada nesta terça-feira (29)","Fiscalização e Vigilância Sanitária da Prefeitura"]),
         ("📄 Para reabrir",["Revisão completa por profissional habilitado","Laudo Técnico Elétrico com ART"]),
         ("📞 Emergência",["Bombeiros: 193","Polícia Militar: 190"])]),
 dict(
  slug="torres-motociclista-46-anos-morre-br-101-veiculo-fugiu-km-9",
  raw="media-generation-foto-jornal-stica-realista-3-2-0-d2004c3c-027b-4f2c-8195-6ba57b7989a4.webp",
  capa="torres-br-101-motociclista-km-9-20261229-limpo.webp",
  og="torres-br-101-motociclista-km-9-20261229-og-limpo.jpg",
  titulo="Torres: motociclista de 46 anos morre na BR-101 após ser atingido por veículo que fugiu",
  subtitulo="Acidente foi no início da madrugada desta terça-feira (29), no km 9; uma pista do sentido sul ficou bloqueada para o levantamento da perícia e foi liberada por volta das 6h15",
  resumo="Torres: motociclista de 46 anos, natural da cidade, morreu no início da madrugada desta terça (29) no km 9 da BR-101 após colisão com veículo não identificado que fugiu; pista foi liberada por volta das 6h15",
  cidade="Torres", cidade_key="torres", categoria="Trânsito", categoria_key="transito",
  label="Trânsito · Torres · 29/12, 14:00",
  credito="Imagem ilustrativa de rodovia federal sinalizada com cones e viatura ao amanhecer. A imagem não é do acidente no km 9 da BR-101, em Torres",
  alt="Rodovia federal ao amanhecer com cones de sinalização, viatura e motocicleta caída ao longe, em imagem ilustrativa",
  fonte_nome="Polícia Rodoviária Federal e Torres Eu Amo Eu Cuido, 29/12/2026",
  fontes=[{"titulo":"Torres Eu Amo Eu Cuido, com informações da Polícia Rodoviária Federal — motociclista de 46 anos morre no km 9 da BR-101 em Torres no início da madrugada de 29/12/2026, após colisão com veículo não identificado que fugiu; pista liberada por volta das 6h15","slug_curto":"TORRES2026-11"}],
  fonte_url="https://www.instagram.com/reel/DhibtcKNI1C/",
  voz="avocado_v2:melody",
  corpo=[
   "Um motociclista de 46 anos, natural de Torres, morreu em um acidente no início da madrugada desta terça-feira (29), no km 9 da BR-101, em Torres, no Litoral Norte gaúcho. Segundo a Polícia Rodoviária Federal, a PRF, a ocorrência começou com uma colisão entre a motocicleta e um veículo ainda não identificado, cujo condutor deixou o local sem prestar socorro.",
   "Com o impacto, o motociclista caiu na pista e morreu no local. Na sequência, um caminhão que passava pelo trecho atingiu a motocicleta que havia ficado sobre a rodovia; de acordo com a PRF, o caminhão não atingiu a vítima, apenas a moto. A identidade do motociclista não havia sido divulgada até a manhã desta terça-feira.",
   "Para o trabalho de levantamento do Instituto-Geral de Perícias, o IGP, uma das pistas no sentido sul ficou bloqueada durante a madrugada. O trecho foi liberado por volta das 6h15, e o trânsito na BR-101 em Torres segue sem interdição pelo acidente. A PRF apura a dinâmica da colisão e trabalha para identificar o veículo que fugiu.",
   "Em emergência nas rodovias federais, a PRF atende pelo telefone 191. Quem tiver informações sobre o veículo envolvido pode procurar a polícia — a identificação do condutor que deixou o local é parte central da apuração.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Rodoviária Federal. Narração: repórter do Portal LivreSom."],
  tts=("Torres: motociclista de quarenta e seis anos morre na BR cento e um após ser atingido por veículo que fugiu. "
   "O acidente foi no início da madrugada desta terça-feira, dia vinte e nove, no quilômetro nove da rodovia, em Torres. Segundo a Polícia Rodoviária Federal, a colisão foi com um veículo ainda não identificado, cujo condutor deixou o local sem prestar socorro. "
   "Um caminhão atingiu depois apenas a motocicleta caída na pista, sem atingir a vítima. Uma pista do sentido sul ficou bloqueada para o levantamento da perícia e foi liberada por volta das seis horas e quinze minutos. "
   "A PRF apura a dinâmica do acidente e trabalha para identificar o veículo que fugiu. Em emergência nas rodovias federais, a PRF atende pelo telefone cento e noventa e um. "
   "Por Máikon Cristian, Portal LivreSom, com informações da Polícia Rodoviária Federal. Narração: repórter do Portal LivreSom."),
  cards_titulo="🛣️ Acidente fatal na BR-101 em Torres — o que se sabe",
  cards=[("📍 Onde e quando",["Km 9 da BR-101, em Torres","Início da madrugada desta terça-feira (29)"]),
         ("🏍️ A vítima",["Motociclista de 46 anos, natural de Torres","Identidade não divulgada até a manhã de terça"]),
         ("🚗 O outro veículo",["Colisão com veículo não identificado","Condutor fugiu sem prestar socorro","Caminhão atingiu só a moto caída, segundo a PRF"]),
         ("✅ Trânsito",["Pista do sentido sul bloqueada para a perícia","Liberada por volta das 6h15","PRF: 191"])]),
]

arts=[]
for i,a in enumerate(ARTS):
    capa_og(IMG/a["raw"],a["capa"],a["og"])
    art={
     "slug":a["slug"],"data":"2026-12-29","hora":"14:00",
     "imagem":a["capa"],"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
     "destaque":False,"secao":"grid","ordem":ordem_max+3-i,
     "label":a["label"],"data_cat":"","data_city":"",
     "autor":"Maikon Cristian","autor_url":"/","autor_foto":"",
     "audio":a["slug"]+".mp3",
     "titulo":a["titulo"],"subtitulo":a["subtitulo"],"resumo":a["resumo"],
     "cidade":a["cidade"],"cidade_key":a["cidade_key"],"cidades_keys":[a["cidade_key"]],
     "categoria":a["categoria"],"categoria_key":a["categoria_key"],
     "imagem_credito":a["credito"],"img_alt":a["alt"],
     "fonte_nome":a["fonte_nome"],"fontes":a["fontes"],"corpo":a["corpo"]}
    assert art["slug"] not in {d["slug"] for d in dados}, art["slug"]
    audio(art["audio"],a["tts"],a["voz"])
    arts.append((art,a))

for i,(art,a) in enumerate(arts):
    dados.insert(1+i,art)
for art,a in arts:
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+art["corpo"][0][:40]
    assert ancora in pagina, ancora
    pagina=pagina.replace(ancora,cards(a["cards_titulo"],a["cards"])+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{a['og']}")
    pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    for f in art["fontes"]: assert f["slug_curto"] in pagina
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for art,a in arts:
    mp3=BASE/"audios"/art["audio"]
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
    ha[art["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    print("home-audio",art["slug"],ha[art["slug"]],[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),dados[0]["slug"])
for art,a in arts:
    for f in art["fontes"]:
        r=subprocess.run(["python3","tools/fonte_curta.py","registrar",f["slug_curto"],f["titulo"],a["fonte_url"],art["slug"]],cwd=BASE,capture_output=True,text=True)
        print("fonte",f["slug_curto"],r.stdout,r.stderr);assert r.returncode==0
agora=datetime(2026,12,29,14,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art,a in reversed(arts):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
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
(BASE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap-news manter",len(manter),"removidos",len(removidos))
