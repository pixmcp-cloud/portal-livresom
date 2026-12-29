#!/usr/bin/env python3
"""29/12 09:11 Maikon: 1 Bombeiros Nova Veneza, 2 Sombrio 73 anos (envio Potyra). Uso: arg 1|2"""
import html as H, importlib.util, json, re, subprocess, sys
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
'.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#b8860b);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(127,29,29,.25)}'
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
    print("tts",nome,x.stdout[:500]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout, ("voz divergente",x.stdout[:500])
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)

def publicar(art,bloco,ancora,og,fonte_url_audio):
    dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
    assert art["slug"] not in {d["slug"] for d in dados}
    art["ordem"]=max(d.get("ordem",0) for d in dados)+1
    audio(art["audio"],fonte_url_audio[1],fonte_url_audio[2])
    dados.insert(1,art)
    pagina=gp.render_artigo(art,dados)
    assert ancora in pagina
    pagina=pagina.replace(ancora,bloco+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{og}")
    pagina=pagina.replace('<meta property="og:image:height" content="800">','<meta property="og:image:height" content="630">')
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    assert art["fontes"][0]["slug_curto"] in pagina
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))
    (BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
    mp3=BASE/"audios"/art["audio"]
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
    ha[art["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
    (BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("home-audio",ha[art["slug"]],"catalogo",len(dados))
    f=art["fontes"][0]
    r=subprocess.run(["python3","tools/fonte_curta.py","registrar",f["slug_curto"],f["titulo"],fonte_url_audio[0],art["slug"]],cwd=BASE,capture_output=True,text=True)
    print("fonte",r.stdout,r.stderr);assert r.returncode==0
    agora=datetime(2026,12,29,9,11,tzinfo=timezone(timedelta(hours=-3)))
    sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-29T09:11:00-03:00</news:publication_date>\n"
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

qual=sys.argv[1]
if qual=="1":
    slug="nova-veneza-bombeiros-limpeza-preventiva-margens-rio-mae-luzia-segunda-28-dezembro"
    capa="nova-veneza-bombeiros-rio-mae-luzia-limpeza-20261229-limpo.webp"
    og="nova-veneza-bombeiros-rio-mae-luzia-limpeza-20261229-og-limpo.jpg"
    fotos=[("1c/1c32da329e5f67e28349a997b09672bfce68f33b302ad19504f9e816479b0bbe.jpg","nova-veneza-bombeiros-barco-rio-mae-luzia-1-20261229-limpo.webp"),
           ("71/7195ff8baee7465c189da8ec54de2dd15ed6d4a6bab2902b2f0e4639e58a08e6.jpg","nova-veneza-bombeiros-barco-rio-mae-luzia-2-20261229-limpo.webp"),
           ("71/716d3e9e203200c5648d658d61e251390195213254f4091d18a4742819f46ff3.jpg","nova-veneza-bombeiros-barco-rio-mae-luzia-3-20261229-limpo.webp")]
    for src,nome in fotos:
        im=Image.open(ML/src).convert("RGB")
        timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/nome,quality=84);print(nome,im.size)
    im=Image.open(ML/fotos[0][0]).convert("RGB")
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=84)
    timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88)
    corpo=[
     "O Corpo de Bombeiros realizou, nesta segunda-feira (28), um trabalho de limpeza manual nas margens do Rio Mãe Luzia, em Nova Veneza, com a retirada de galhos, vegetação acumulada e outros materiais que poderiam dificultar o fluxo da água.",
     "A ação contribui para a prevenção de possíveis obstruções, especialmente em períodos de chuva intensa, reduzindo os riscos de acúmulo de água e auxiliando no escoamento natural do rio.",
     "Segundo a corporação, o trabalho reforça a importância das ações preventivas e do cuidado com os espaços naturais, contribuindo para a segurança da comunidade.",
     "Redação do Portal LivreSom, com informações do Corpo de Bombeiros. Narração: repórter do Portal LivreSom."]
    art={"slug":slug,"data":"2026-12-29","hora":"09:11","imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
     "destaque":False,"secao":"grid","label":"Segurança · Nova Veneza · 29/12, 09:11","data_cat":"","data_city":"",
     "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug+".mp3",
     "titulo":"Bombeiros fazem limpeza preventiva nas margens do Rio Mãe Luzia, em Nova Veneza",
     "subtitulo":"Trabalho manual nesta segunda-feira (28) retirou galhos, vegetação acumulada e materiais que poderiam dificultar o fluxo da água e obstruir o rio em períodos de chuva intensa",
     "resumo":"Nova Veneza: Corpo de Bombeiros fez limpeza manual nas margens do Rio Mãe Luzia nesta segunda (28), retirando galhos e vegetação para prevenir obstruções e auxiliar o escoamento em períodos de chuva intensa",
     "cidade":"Nova Veneza","cidade_key":"regiao","cidades_keys":["criciuma"],
     "categoria":"Segurança","categoria_key":"seguranca",
     "imagem_credito":"Bombeiros em barco durante a limpeza das margens do Rio Mãe Luzia, em Nova Veneza. Foto: Corpo de Bombeiros/divulgação",
     "img_alt":"Dois bombeiros de uniforme vermelho em barco no Rio Mãe Luzia, em Nova Veneza, junto a galhos e vegetação acumulados na margem, durante limpeza preventiva",
     "fonte_nome":"Corpo de Bombeiros, 29/12/2026",
     "fontes":[{"titulo":"Corpo de Bombeiros — limpeza preventiva nas margens do Rio Mãe Luzia, em Nova Veneza, nesta segunda-feira (28): retirada de galhos, vegetação e materiais","slug_curto":"BOMBEIROS2026-03"}],
     "corpo":corpo}
    bloco=cards("🚒 Limpeza preventiva — Rio Mãe Luzia",[
     ("📅 Segunda-feira (28)",["Limpeza manual nas margens do rio","Nova Veneza/SC"]),
     ("🌿 O que foi retirado",["Galhos","Vegetação acumulada","Outros materiais que dificultavam o fluxo da água"]),
     ("🌧️ Prevenção",["Evitar obstruções em chuva intensa","Reduzir risco de acúmulo de água","Auxiliar o escoamento natural do rio"]),
    ])+galeria(fotos[1][1],"Bombeiros em barco junto ao pilar de ponte no Rio Mãe Luzia, em Nova Veneza, durante limpeza preventiva","Bombeiros trabalham de barco na limpeza das margens do Rio Mãe Luzia, em Nova Veneza. Foto: Corpo de Bombeiros/divulgação") \
     +galeria(fotos[2][1],"Bombeiros remando barco no Rio Mãe Luzia, em Nova Veneza, junto a galhos acumulados na margem","Retirada de galhos e vegetação acumulada para prevenir obstruções do rio. Foto: Corpo de Bombeiros/divulgação")
    publicar(art,bloco,"<p>O Corpo de Bombeiros realizou",og,
     ("https://www.cbm.sc.gov.br",
      "Bombeiros fazem limpeza preventiva nas margens do Rio Mãe Luzia, em Nova Veneza. "
      "O Corpo de Bombeiros realizou, nesta segunda-feira, dia vinte e oito, um trabalho de limpeza manual nas margens do rio, com a retirada de galhos, vegetação acumulada e outros materiais que poderiam dificultar o fluxo da água. "
      "A ação contribui para a prevenção de possíveis obstruções, especialmente em períodos de chuva intensa, reduzindo os riscos de acúmulo de água e auxiliando no escoamento natural do rio. "
      "O trabalho reforça a importância das ações preventivas e do cuidado com os espaços naturais, contribuindo para a segurança da comunidade. "
      "Redação do Portal LivreSom, com informações do Corpo de Bombeiros. Narração: repórter do Portal LivreSom.",
      "avocado_v2:vdc_5723_pt_br_2324b424"))
else:
    slug="sombrio-73-anos-emancipacao-quarta-30-dezembro-historia-geracoes"
    capa="sombrio-73-anos-emancipacao-arte-oficial-20261229-limpo.webp"
    og="sombrio-73-anos-emancipacao-arte-oficial-20261229-og-limpo.jpg"
    im=Image.open(ML/"d8/d8af0211e029b36dc998a7121f9eb732f84e74a2ddd634e1867cf484892b774f.jpg").convert("RGB")
    timbra(inteiro_blur(im,1200,800)).save(BASE/"images"/capa,quality=86);print(capa,im.size)
    timbra(inteiro_blur(im,1200,630)).save(BASE/"images"/og,quality=88);print(og)
    corpo=[
     "Sombrio completa, nesta quarta-feira (30), seus 73 anos de emancipação político-administrativa. Criado pela Lei Estadual nº 133, de 30 de dezembro de 1953, o município conquistou sua autonomia ao se desmembrar de Araranguá, sendo oficialmente instalado em 4 de abril de 1954.",
     "A história sombriense, entretanto, começa muito antes da emancipação. O território, originalmente habitado por povos indígenas, tornou-se passagem de tropeiros que percorriam o litoral entre Santa Catarina e o Rio Grande do Sul. As sombras das grandes figueiras, utilizadas como local de descanso pelos viajantes, estão associadas à origem do nome do município.",
     "A formação da população recebeu forte influência luso-açoriana, somada à contribuição de famílias de diferentes origens que se estabeleceram na região ao longo dos séculos XIX e XX.",
     "Durante décadas, a agricultura, a pecuária e os engenhos de farinha de mandioca e de produção de cachaça sustentaram a economia local. O desenvolvimento das atividades comerciais e o surgimento das primeiras indústrias modificaram gradativamente o perfil econômico do município.",
     "A localização às margens da BR-101 também contribuiu para a expansão urbana e econômica de Sombrio, que se consolidou como referência regional no comércio, na indústria de confecções e em diferentes segmentos de prestação de serviços, mantendo a importância da produção agrícola e das comunidades rurais.",
     "Com uma população estimada em mais de 32 mil habitantes, Sombrio reúne hoje diferentes realidades, gerações e trajetórias. Sua identidade está presente nas manifestações religiosas e culturais, nas festas comunitárias, no esporte, na arquitetura, nas memórias de seus moradores e em elementos naturais como as Furnas e a Lagoa de Sombrio.",
     "Celebrar a emancipação é também reconhecer a contribuição dos agricultores, trabalhadores da indústria e do comércio, empreendedores, educadores e tantos outros profissionais que participaram das transformações do município.",
     "“São 73 anos de emancipação, mas uma história muito mais antiga, construída por pessoas que fizeram de Sombrio o seu lugar. Neste aniversário, nossa homenagem é a todos que contribuíram para o desenvolvimento do município e àqueles que, diariamente, continuam trabalhando e construindo suas vidas aqui, na melhor cidade de Santa Catarina”, destaca a prefeita Gislaine Cunha.",
     "Parabéns, Sombrio! Parabéns a todos os sombrienses!",
     "Redação do Portal LivreSom, com informações da Prefeitura de Sombrio, enviadas pela assessoria Potyra. Narração: repórter do Portal LivreSom."]
    art={"slug":slug,"data":"2026-12-29","hora":"09:11","imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto","fonte_url":"",
     "destaque":False,"secao":"grid","label":"Cidades · Sombrio · 29/12, 09:11","data_cat":"","data_city":"",
     "autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug+".mp3",
     "titulo":"Sombrio completa 73 anos de emancipação nesta quarta-feira (30)",
     "subtitulo":"Criado pela Lei Estadual nº 133, de 30 de dezembro de 1953, e instalado em 4 de abril de 1954, município de mais de 32 mil habitantes celebra uma história que atravessa gerações",
     "resumo":"Sombrio completa 73 anos de emancipação nesta quarta (30): Lei Estadual nº 133/1953, instalação em 4/4/1954, história de tropeiros e figueiras, mais de 32 mil habitantes, Furnas e Lagoa de Sombrio",
     "cidade":"Sombrio","cidade_key":"sombrio","cidades_keys":["sombrio"],
     "categoria":"Cidades","categoria_key":"cidades",
     "imagem_credito":"Arte oficial dos 73 anos de emancipação de Sombrio, com a igreja matriz, o monumento aos tropeiros, as Furnas e a Lagoa de Sombrio. Arte: Prefeitura de Sombrio/divulgação, enviada pela assessoria Potyra",
     "img_alt":"Arte oficial Sombrio 73 anos de emancipação político-administrativa, 30 de dezembro de 1953 a 2026, com igreja matriz, monumento aos tropeiros, Furnas e Lagoa de Sombrio",
     "fonte_nome":"Prefeitura de Sombrio, via assessoria Potyra, 29/12/2026",
     "fontes":[{"titulo":"Prefeitura de Sombrio (envio da assessoria Potyra) — Sombrio, 73 anos de emancipação e uma história que atravessa gerações: Lei Estadual nº 133/1953, instalação em 4/4/1954 e fala da prefeita Gislaine Cunha","slug_curto":"SOMBRIO2026-02"}],
     "corpo":corpo}
    bloco=cards("🎂 Sombrio — 73 anos de emancipação",[
     ("📅 Quarta-feira (30)",["73 anos de emancipação político-administrativa","Lei Estadual nº 133, de 30/12/1953"]),
     ("🏛️ Autonomia",["Desmembrado de Araranguá","Instalado oficialmente em 4 de abril de 1954"]),
     ("👥 Hoje",["Mais de 32 mil habitantes","Referência regional em comércio, confecções e serviços","Agricultura e comunidades rurais seguem fortes"]),
    ])+cards("🌳 Uma história que atravessa gerações",[
     ("🐎 Tropeiros e figueiras",["Passagem entre Santa Catarina e Rio Grande do Sul","Sombras das figueiras ligadas à origem do nome"]),
     ("🌾 Raízes",["Território de povos indígenas","Forte influência luso-açoriana","Agricultura, pecuária e engenhos de farinha e cachaça"]),
     ("📍 Identidade",["Furnas e Lagoa de Sombrio","Festas comunitárias, esporte e arquitetura","Às margens da BR-101"]),
    ])
    publicar(art,bloco,"<p>Sombrio completa",og,
     ("https://www.sombrio.sc.gov.br",
      "Sombrio completa setenta e três anos de emancipação nesta quarta-feira, dia trinta. "
      "Criado pela Lei Estadual número cento e trinta e três, de trinta de dezembro de mil novecentos e cinquenta e três, o município conquistou sua autonomia ao se desmembrar de Araranguá, sendo oficialmente instalado em quatro de abril de mil novecentos e cinquenta e quatro. "
      "A história sombriense começa muito antes: território originalmente habitado por povos indígenas, passagem de tropeiros entre Santa Catarina e o Rio Grande do Sul, com as sombras das grandes figueiras associadas à origem do nome. "
      "A população recebeu forte influência luso-açoriana, e durante décadas a agricultura, a pecuária e os engenhos de farinha de mandioca e de cachaça sustentaram a economia local. Às margens da BR cento e um, Sombrio se consolidou como referência regional no comércio, na indústria de confecções e nos serviços, mantendo a importância da produção agrícola. "
      "Com mais de trinta e dois mil habitantes, a identidade sombriense está nas festas comunitárias, no esporte, na arquitetura, nas Furnas e na Lagoa de Sombrio. "
      "A prefeita Gislaine Cunha destaca: são setenta e três anos de emancipação, mas uma história muito mais antiga, construída por pessoas que fizeram de Sombrio o seu lugar. "
      "Redação do Portal LivreSom, com informações da Prefeitura de Sombrio, enviadas pela assessoria Potyra. Narração: repórter do Portal LivreSom.",
      "avocado_v2:vdc_5723_pt_br_2324b424"))
