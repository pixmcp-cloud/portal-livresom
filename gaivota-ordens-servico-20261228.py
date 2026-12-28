#!/usr/bin/env python3
"""28/12 14:06 Maikon: Gaivota ordens de serviço R$ 1.607.499,96 (4 contratos)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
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
    if src.width/src.height>=W/Hh: fg=src.resize((W,int(W*src.height/src.width)))
    else: fg=src.resize((int(Hh*src.width/src.height),Hh))
    bg.paste(fg,((W-fg.width)//2,(Hh-fg.height)//2));return bg
def salva(src_rel,nome):
    im=Image.open(ML/src_rel).convert("RGB")
    timbra(inteiro_blur(im,1200,675)).save(BASE/"images"/nome,quality=84)
    og=nome.replace("-limpo.webp","-og-limpo.jpg")
    Image.open(BASE/"images"/nome).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
    print(nome,(BASE/"images"/nome).stat().st_size,og);return nome,og
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.18rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{margin:18px 0}.pl-galeria img{width:100%;border-radius:16px}.pl-galeria figcaption{font-size:.9rem;opacity:.8;margin-top:6px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+"".join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+"<br>".join(l)+'</span></div>' for t,l in lista)+'</div>'
def galeria(img,alt,leg):
    return f'<figure class="pl-galeria"><img src="/images/{img}" alt="{alt}" loading="lazy"><figcaption>{leg}</figcaption></figure>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:300]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz.split(":")[-1].split("_")[0] in x.stdout or voz in x.stdout,x.stdout[:300]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)

slug="balneario-gaivota-ordens-servico-16-milhao-pavimentacao-lagoinha-jardim-ultramar-village-dunas"
capa,og=salva("c8/c8510066f33c751c79fca789b51ba306321685b8a469b3a67aca4762f9549595.jpg",
              "balneario-gaivota-ordens-servico-grupo-gabinete-20261228-limpo.webp")
g1,_=salva("b0/b09f62c499f6b578f38d7338f65a99eda5908284ad32586f5ca38c3fdfb487e1.jpg",
           "balneario-gaivota-ordens-servico-prefeito-documento-20261228-limpo.webp")
g2,_=salva("70/7069345d5a44881ab5a0c5044ac316dbcd25044ae6f6229af2056d8a0c5ee585.jpg",
           "balneario-gaivota-ordens-servico-assinatura-20261228-limpo.webp")
g3,_=salva("b6/b630b3229081bfa3bd68a45289e732a0cd3b6be09700ba824b7a4a0d77e35b87.jpg",
           "balneario-gaivota-ordens-servico-grupo-documentos-20261228-limpo.webp")
g4,_=salva("f9/f966a762a8acdb5ad5fc6ec78f67b2f46a708b02e9b5cd7f031b0754a9df450d.jpg",
           "balneario-gaivota-ordens-servico-assinatura-gabinete-20261228-limpo.webp")

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
base=next(d for d in dados if d["slug"]=="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro")
art=dict(base)
art.update({"slug":slug,
 "titulo":"Balneário Gaivota assina ordens de serviço de R$ 1,6 milhão para pavimentar Lagoinha, Jardim Ultramar e Village Dunas",
 "subtitulo":"Quatro contratos somam R$ 1.607.499,96 e 1.994,6 metros de vias; cerimônia foi nesta segunda (28) no gabinete do prefeito Kekinha",
 "resumo":"Gaivota assina 4 ordens de serviço de pavimentação: R$ 1.607.499,96 em Lagoinha, Jardim Ultramar e Village Dunas, prazos de 3 a 8 meses",
 "data":"2026-12-28","hora":"14:06",
 "imagem":capa,"img_w":1200,"img_h":675,
 "imagem_credito":"Foto: Prefeitura de Balneário Gaivota/divulgação — cerimônia de assinatura das ordens de serviço no gabinete",
 "imagem_tipo":"foto",
 "img_alt":"Prefeito, vice-prefeito, vereadores, secretários e moradores reunidos no gabinete com as ordens de serviço assinadas",
 "fonte_nome":"Jorge Pimentel, com informações da Prefeitura de Balneário Gaivota, 28/12/2026",
 "autor":"Jorge Pimentel","autor_url":"/pimentel.html","autor_foto":"/jorge-pimentel-colunista-20261215-480.webp",
 "fontes":[{"titulo":"Prefeitura de Balneário Gaivota — ordens de serviço de pavimentação somam R$ 1.607.499,96, 28/12/2026","slug_curto":"GAIVOTA2026-06"}],
 "fonte_url":"","destaque":False,"secao":"grid",
 "ordem":max(d.get("ordem",0) for d in dados)+1,
 "label":"Cidades · Balneário Gaivota · 28/12, 14:06",
 "audio":slug+".mp3",
 "corpo":[
  "A Administração Municipal de Balneário Gaivota assinou e entregou, na manhã desta segunda-feira (28), quatro ordens de serviço de pavimentação urbana que somam R$ 1.607.499,96 em investimentos diretos em mobilidade e urbanização, informou a Prefeitura. As obras contemplam os bairros Lagoinha e Jardim Ultramar e também o Village Dunas.",
  "A cerimônia, no gabinete, foi conduzida pelo prefeito Everaldo dos Santos, o Kekinha, com a presença do vice-prefeito Jonatã Coelho, do presidente da Câmara de Vereadores, Jaison Leal Pereira, dos vereadores Dinei da Farmácia e Leonardo Dornelles, de secretários municipais, do empresário Ramon Costamilan, de integrantes das associações de moradores AMUL e CCL, de Lagoinha, de representantes das empresas vencedoras das licitações e da imprensa local e regional.",
  "No Jardim Ultramar, o contrato nº 57/2026 prevê a pavimentação em lajota sextavada da Rua J, Raul João Batista, entre a 4ª e a 5ª Avenida, com extensão de 421 metros. A execução é da TSN Pré-Moldados Ltda, no valor de R$ 317.500,00, com vigência de seis meses.",
  "Na Lagoinha, são duas obras da Gaivasul Pisos Artefatos de Cimentos Ltda, ambas com base de brita e assentamento de meio-fio e vigência de três meses: a Rua Palmeira (contrato nº 59/2026), com 903,50 metros e R$ 218.999,98; e a Rua Pinto Gomes (contrato nº 60/2026), com 288 metros e R$ 77.999,98.",
  "No Village Dunas, o contrato nº 55/2026 autoriza a pavimentação em blocos de concreto sextavado da Avenida Emas, com 382,10 metros, executada pela TSN Pré-Moldados Ltda por R$ 993.000,00, com vigência de oito meses. Somados, os quatro contratos alcançam 1.994,6 metros de vias pavimentadas.",
  "No balanço apresentado na cerimônia, o prefeito Kekinha e o vice-prefeito Jonatã Coelho afirmaram que o município já alcançou 120 quilômetros de pavimentação em diversos bairros e no Centro, além de 48 quilômetros de drenagem, e projetaram novas obras para 2027. Em balanço de obras de 2026 divulgado também nesta segunda-feira (28) pela Prefeitura, a mobilidade e a drenagem aparecem com mais de 150 quilômetros de vias pavimentadas e drenadas — os dois números são da Administração Municipal, apresentados em materiais distintos.",
  "Por Jorge Pimentel — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]})
audio(art["audio"],
 "Balneário Gaivota assina ordens de serviço de um milhão e seiscentos mil reais para pavimentar Lagoinha, Jardim Ultramar e Village Dunas. "
 "São quatro contratos, que somam um milhão, seiscentos e sete mil, quatrocentos e noventa e nove reais e noventa e seis centavos, assinados nesta segunda-feira, dia vinte e oito, no gabinete do prefeito Kekinha, com o vice-prefeito Jonatã Coelho, vereadores, secretários e moradores. "
 "No Jardim Ultramar, a Rua J, Raul João Batista, entre a quarta e a quinta Avenida, terá quatrocentos e vinte e um metros de lajota sextavada, por trezentos e dezessete mil e quinhentos reais, em seis meses. "
 "Na Lagoinha, a Rua Palmeira, com novecentos e três metros e meio, e a Rua Pinto Gomes, com duzentos e oitenta e oito metros, somam quase duzentos e noventa e sete mil reais, com prazo de três meses. "
 "No Village Dunas, a Avenida Emas terá trezentos e oitenta e dois metros de blocos de concreto, por novecentos e noventa e três mil reais, em oito meses. "
 "No balanço da cerimônia, prefeito e vice afirmaram que a cidade já alcançou cento e vinte quilômetros de pavimentação e quarenta e oito quilômetros de drenagem, com novas obras projetadas para dois mil e vinte e sete. "
 "Por Jorge Pimentel, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")

bloco=cards("🛣️ As quatro obras em cards",[
 ("💰 Total autorizado",["R$ 1.607.499,96","1.994,6 metros de vias","Assinatura: segunda, 28/12, no gabinete"]),
 ("🏘️ Jardim Ultramar · Contrato 57/2026",["Rua J, Raul João Batista (4ª à 5ª Avenida)","421 metros · lajota sextavada","R$ 317.500,00 · TSN Pré-Moldados","Vigência: 6 meses"]),
 ("🌴 Lagoinha · Contrato 59/2026",["Rua Palmeira","903,50 metros · base de brita e meio-fio","R$ 218.999,98 · Gaivasul","Vigência: 3 meses"]),
 ("🌴 Lagoinha · Contrato 60/2026",["Rua Pinto Gomes","288 metros · base de brita e meio-fio","R$ 77.999,98 · Gaivasul","Vigência: 3 meses"]),
 ("🏖️ Village Dunas · Contrato 55/2026",["Avenida Emas","382,10 metros · blocos sextavados","R$ 993.000,00 · TSN Pré-Moldados","Vigência: 8 meses"]),
 ("📊 Balanço citado na cerimônia",["120 km de pavimentação e 48 km de drenagem, segundo prefeito e vice","Balanço de 2026 da Prefeitura cita +150 km pavimentados e drenados"]),
])+galeria(g1,"Prefeito de Balneário Gaivota lendo documento da ordem de serviço no gabinete",
           "Prefeito Kekinha apresenta as ordens de serviço no gabinete. Foto: Prefeitura de Balneário Gaivota/divulgação")\
 +galeria(g2,"Prefeito assinando ordem de serviço sobre a mesa do gabinete, acompanhado de autoridades",
           "Assinatura das ordens de serviço, nesta segunda-feira (28). Foto: Prefeitura de Balneário Gaivota/divulgação")\
 +galeria(g3,"Autoridades e moradores segurando as ordens de serviço assinadas no gabinete",
           "Autoridades, empresas e associações de moradores com os documentos assinados. Foto: Prefeitura de Balneário Gaivota/divulgação")\
 +galeria(g4,"Prefeito assinando documento no gabinete, com microfone de imprensa sobre a mesa",
           "Cerimônia contou com imprensa local e regional. Foto: Prefeitura de Balneário Gaivota/divulgação")

# página (catálogo ainda sem o registro: render com ele no topo da lista)
pagina=gp.render_artigo(art,[art]+dados)
ancora="<p>A Administração Municipal de Balneário Gaivota assinou"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "GAIVOTA2026-06" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
tmp=BASE/".tmp-gaivota-ordens-20261228";tmp.mkdir(exist_ok=True)
(tmp/"registro.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
print("registro pronto, ordem",art["ordem"])
