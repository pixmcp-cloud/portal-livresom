#!/usr/bin/env python3
"""29/12 12h edicao executa coletor: itens 968, 967 e 965."""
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
  slug="passo-torres-carro-quebra-dois-postes-bellatorres-ceprag-restabelece-energia",
  raw="media-generation-foto-jornal-stica-realista-3-2-0-a276c59c-039e-4103-817b-70af9053f1d7.webp",
  capa="passo-torres-postes-bellatorres-ceprag-20261229-limpo.webp",
  og="passo-torres-postes-bellatorres-ceprag-20261229-og-limpo.jpg",
  titulo="Passo de Torres: carro quebra dois postes na chegada da BellaTorres e Ceprag restabelece a energia",
  subtitulo="Colisão na madrugada desta terça-feira (29), entre 0h30 e 1h, derrubou dois postes; cooperativa diz que trocou as estruturas e concluiu o serviço ainda pela manhã",
  resumo="Passo de Torres: carro colidiu na chegada da BellaTorres na madrugada desta terça (29), entre 0h30 e 1h, e quebrou dois postes; segundo a Ceprag, a energia foi restabelecida e os postes já foram substituídos",
  cidade="Passo de Torres", cidade_key="passo-de-torres", categoria="Cidade", categoria_key="cidade",
  label="Cidade · Passo de Torres · 29/12, 12:00",
  credito="Imagem ilustrativa de equipe de energia trocando poste quebrado em rua de praia ao amanhecer. A imagem não é do serviço na BellaTorres",
  alt="Equipe com caminhão cesto aéreo trocando poste de concreto em rua de praia ao amanhecer, com poste quebrado no chão, em imagem ilustrativa",
  fonte_nome="Ceprag, 29/12/2026",
  fontes=[{"titulo":"Ceprag — nota de esclarecimento sobre a colisão na chegada da BellaTorres, em Passo de Torres, na madrugada de 29/12/2026, com dois postes quebrados, energia restabelecida e postes substituídos","slug_curto":"CEPRAG2026-02"}],
  fonte_url="https://www.instagram.com/stories/ceprag/4062873283798363922",
  voz="avocado_v2:vdc_5723_pt_br_2324b424",
  corpo=[
   "Um carro colidiu na chegada da BellaTorres, em Passo de Torres, na madrugada desta terça-feira (29), entre 0h30 e 1h, e quebrou dois postes da rede de energia, segundo nota de esclarecimento da Ceprag, a cooperativa que atende a região. O fornecimento de energia na área foi restabelecido e, de acordo com a cooperativa, os dois postes danificados já foram substituídos, com o serviço concluído ainda na manhã desta terça-feira.",
   "A nota da Ceprag não informa se houve feridos na colisão, quantas unidades ficaram sem energia nem o horário exato em que o fornecimento voltou. O Portal LivreSom segue apurando esses dados com a cooperativa e com os órgãos de segurança e atualiza esta mesma página se houver confirmação oficial.",
   "Para quem está na BellaTorres e nas praias de Passo de Torres, a orientação segue a de sempre em caso de poste ou fio caído: manter distância, não tocar em cabos no chão e avisar a cooperativa ou o Corpo de Bombeiros pelo telefone 193. Em emergência de trânsito ou risco na via, a Polícia Militar atende pelo 190.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Ceprag. Narração: repórter do Portal LivreSom."],
  tts=("Passo de Torres: carro quebra dois postes na chegada da BellaTorres e a Ceprag restabelece a energia. "
   "A colisão foi na madrugada desta terça-feira, dia vinte e nove, entre zero hora e trinta e uma hora, segundo nota de esclarecimento da Ceprag, a cooperativa que atende a região. "
   "O fornecimento de energia na área foi restabelecido e, de acordo com a cooperativa, os dois postes danificados já foram substituídos, com o serviço concluído ainda na manhã desta terça-feira. "
   "A nota não informa se houve feridos nem o horário exato em que a energia voltou. O Portal LivreSom segue apurando e atualiza a matéria se houver confirmação oficial. "
   "Por Máikon Cristian, Portal LivreSom, com informações da Ceprag. Narração: repórter do Portal LivreSom."),
  cards_titulo="⚡ Postes quebrados na BellaTorres — o que se sabe",
  cards=[("📍 Onde e quando",["Chegada da BellaTorres, Passo de Torres","Madrugada desta terça-feira (29), entre 0h30 e 1h"]),
         ("🔌 Energia",["Dois postes quebrados na colisão","Energia restabelecida, segundo a Ceprag","Postes já substituídos e serviço concluído pela manhã"]),
         ("❓ A confirmar",["Feridos na colisão","Horário exato do restabelecimento","Número de unidades afetadas"]),
         ("📞 Emergência",["Bombeiros: 193","Polícia Militar: 190","Não toque em fios ou postes caídos"])]),
 dict(
  slug="ararangua-pm-recupera-honda-biz-furtada-abandonada-sem-placas-barranca",
  raw="media-generation-foto-jornal-stica-realista-3-2-0-bfc559e7-524b-4daa-a8e9-d5f0bab0a8c5.webp",
  capa="ararangua-honda-biz-recuperada-barranca-20261229-limpo.webp",
  og="ararangua-honda-biz-recuperada-barranca-20261229-og-limpo.jpg",
  titulo="Araranguá: PM recupera Honda Biz furtada abandonada sem placas no bairro Barranca",
  subtitulo="Motocicleta com registro de furto desde 10 de dezembro foi achada na noite de segunda-feira (28), danificada, em área de mata às margens do rio; identificação foi pela numeração do motor",
  resumo="Araranguá: PM recuperou na noite de segunda (28), por volta das 22h, uma Honda Biz 100 ES furtada desde 10 de dezembro, abandonada sem placas e danificada na Barranca; moto foi levada à Central de Plantão Policial",
  cidade="Araranguá", cidade_key="ararangua", categoria="Segurança", categoria_key="seguranca",
  label="Segurança · Araranguá · 29/12, 12:00",
  credito="Imagem ilustrativa de motocicleta pequena danificada em área de mata à noite, com policial ao fundo. A imagem não é da Honda Biz recuperada em Araranguá",
  alt="Motocicleta pequena danificada em trilha de mata à margem de rio à noite, com policial com lanterna ao fundo, em imagem ilustrativa",
  fonte_nome="Polícia Militar, 19º Batalhão, e 2Linhas, 29/12/2026",
  fontes=[{"titulo":"2Linhas — Honda Biz furtada desde 10/12/2026 é recuperada pela Polícia Militar na Estrada Geral Volta do Silveira, na Barranca, em Araranguá, na noite de 28/12/2026","slug_curto":"ARARANGUA2026-06"}],
  fonte_url="https://www.instagram.com/reel/DhiQUNEMhla/",
  voz="avocado_v2:vdc_5723_pt_br_2324b424",
  corpo=[
   "A Polícia Militar recuperou, na noite de segunda-feira (28), por volta das 22h, uma Honda Biz 100 ES com registro de furto desde 10 de dezembro. A motocicleta foi localizada abandonada, bastante danificada e sem placas, em área de mata às margens do rio, na Estrada Geral Volta do Silveira, no bairro Barranca, em Araranguá, segundo o 19º Batalhão da Polícia Militar e o 2Linhas.",
   "Como a moto estava sem placas, a identificação foi feita pela numeração do motor, que confirmou o registro de furto. O veículo foi encaminhado à Central de Plantão Policial de Araranguá, onde fica à disposição para os procedimentos de devolução ao proprietário. Até a manhã desta terça-feira (29), não havia informação oficial sobre se o dono já foi localizado nem sobre suspeitos do furto.",
   "Quem tiver a moto ou o carro furtado deve registrar o boletim de ocorrência o quanto antes e, ao saber de um veículo abandonado, avisar a Polícia Militar pelo telefone 190, sem mexer no veículo — a preservação do local ajuda na identificação e na investigação.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar e do 2Linhas. Narração: repórter do Portal LivreSom."],
  tts=("Araranguá: Polícia Militar recupera Honda Biz furtada abandonada sem placas no bairro Barranca. "
   "A motocicleta, uma Honda Biz cem ES com registro de furto desde dez de dezembro, foi localizada na noite de segunda-feira, dia vinte e oito, por volta das vinte e duas horas, bastante danificada, em área de mata às margens do rio, na Estrada Geral Volta do Silveira, segundo o décimo nono Batalhão da Polícia Militar e o Dois Linhas. "
   "Sem placas, a moto foi identificada pela numeração do motor e encaminhada à Central de Plantão Policial de Araranguá. Até a manhã desta terça-feira, não havia informação oficial sobre a localização do proprietário. "
   "Por Máikon Cristian, Portal LivreSom, com informações da Polícia Militar e do Dois Linhas. Narração: repórter do Portal LivreSom."),
  cards_titulo="🏍️ Honda Biz recuperada na Barranca — o que se sabe",
  cards=[("🔴 O veículo",["Honda Biz 100 ES","Registro de furto desde 10 de dezembro","Sem placas e bastante danificada"]),
         ("📍 Onde e quando",["Estrada Geral Volta do Silveira, Barranca, Araranguá","Noite de segunda-feira (28), por volta das 22h","Identificação pela numeração do motor"]),
         ("🏛️ Para onde foi",["Central de Plantão Policial de Araranguá","Proprietário a localizar, segundo as informações até a manhã de terça (29)"]),
         ("📞 Como ajudar",["Polícia Militar: 190","Não mexa em veículo abandonado"])]),
 dict(
  slug="criciuma-prf-retem-onibus-porto-velho-abs-inoperante-licenciamento-vencido",
  raw="media-generation-foto-jornal-stica-realista-3-2-0-39d3bfc2-369c-421d-a4e3-045c7846886b.webp",
  capa="criciuma-onibus-prf-abs-br-101-20261229-limpo.webp",
  og="criciuma-onibus-prf-abs-br-101-20261229-og-limpo.jpg",
  titulo="Criciúma: PRF retém ônibus de Porto Velho que cruzou o país com freio ABS inoperante e licenciamento vencido",
  subtitulo="Veículo foi parado na segunda-feira (28) na BR-101, em Tubarão, a cerca de 53 quilômetros do destino; passageiros seguiram para Criciúma em carros por aplicativo e o ônibus foi removido ao pátio",
  resumo="Criciúma: PRF reteu na segunda (28), na BR-101 em Tubarão, ônibus que vinha de Porto Velho (RO) com ABS inoperante, licenciamento vencido desde 2024 e para-brisa trincado; passageiros seguiram por aplicativo e o veículo foi ao pátio",
  cidade="Criciúma", cidade_key="criciuma", categoria="Trânsito", categoria_key="transito",
  label="Trânsito · Criciúma · 29/12, 12:00",
  credito="Imagem ilustrativa de ônibus rodoviário fiscalizado por policial em rodovia federal. A imagem não é do ônibus retido em Tubarão",
  alt="Ônibus rodoviário branco parado em acostamento de rodovia federal durante fiscalização policial, em imagem ilustrativa",
  fonte_nome="Polícia Rodoviária Federal, 28/12/2026",
  fontes=[{"titulo":"Polícia Rodoviária Federal — ônibus Porto Velho–Criciúma retido na BR-101 em Tubarão em 28/12/2026, com ABS inoperante, licenciamento vencido desde 2024, cronotacógrafo sem aferição desde 2025 e para-brisa com seis danos","slug_curto":"PRF2026-03"}],
  fonte_url="https://www.gov.br/prf/pt-br/noticias/estaduais/santa-catarina/prf-tira-de-circulacao-onibus-que-cruzava-o-pais-sem-freios-abs-e-com-licenciamento-vencido-1",
  voz="avocado_v2:melody",
  corpo=[
   "A Polícia Rodoviária Federal (PRF) reteve, na segunda-feira (28), um ônibus de passageiros que fazia a viagem entre Porto Velho, em Rondônia, e Criciúma, no Sul catarinense. A fiscalização foi na BR-101, em Tubarão, já perto do fim do trajeto, e o veículo acabou removido para o pátio credenciado, segundo nota oficial da PRF divulgada na tarde de segunda-feira.",
   "De acordo com a PRF, o ônibus circulava com o sistema de freios ABS com defeito e inoperante, o cronotacógrafo — equipamento que registra a velocidade e o tempo de direção — sem aferição desde 2025 e o licenciamento atrasado desde 2024. Os policiais encontraram ainda problema no sistema de emissão de poluentes, indicado pela luz de alerta no computador de bordo, e o para-brisa com seis danos estruturais, incluindo duas trincas com mais de 30 centímetros cada uma.",
   "O mesmo ônibus já tinha sido autuado em outubro de 2026 e recebido prazo legal para corrigir as falhas, mas, segundo a PRF, a empresa não fez os reparos exigidos e manteve o veículo rodando pelas rodovias brasileiras. Para garantir a continuidade da viagem até Criciúma, a empresa responsável providenciou o deslocamento dos passageiros por transporte por aplicativo.",
   "O ônibus permanece apreendido no pátio e só poderá voltar a circular após a regularização completa da documentação pendente e a comprovação de todos os consertos mecânicos e de segurança exigidos pelo Código de Trânsito Brasileiro. Em emergência nas rodovias federais, a PRF atende pelo telefone 191.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Rodoviária Federal. Narração: repórter do Portal LivreSom."],
  tts=("Criciúma: Polícia Rodoviária Federal retém ônibus de Porto Velho que cruzou o país com freio A B S inoperante e licenciamento vencido. "
   "A fiscalização foi na segunda-feira, dia vinte e oito, na BR cento e um, em Tubarão, já perto do fim da viagem entre Porto Velho, em Rondônia, e Criciúma. "
   "Segundo a nota oficial da PRF, além do A B S com defeito, o ônibus estava com o cronotacógrafo sem aferição desde dois mil e vinte e cinco, o licenciamento atrasado desde dois mil e vinte e quatro, problema no sistema de emissão de poluentes e o para-brisa com seis danos estruturais, incluindo duas trincas com mais de trinta centímetros. "
   "O mesmo veículo já tinha sido autuado em outubro e recebido prazo para corrigir as falhas, sem que os reparos fossem feitos. Os passageiros seguiram para Criciúma em carros por aplicativo, e o ônibus foi removido ao pátio, de onde só sai após regularizar a documentação e comprovar os consertos. "
   "Por Máikon Cristian, Portal LivreSom, com informações da Polícia Rodoviária Federal. Narração: repórter do Portal LivreSom."),
  cards_titulo="🚌 Ônibus retido a caminho de Criciúma — o que a PRF encontrou",
  cards=[("📍 Onde e quando",["BR-101, em Tubarão","Segunda-feira (28), viagem Porto Velho (RO)–Criciúma","A cerca de 53 km do destino, segundo a cobertura da fiscalização"]),
         ("🛑 Irregularidades",["Freio ABS inoperante","Licenciamento vencido desde 2024","Cronotacógrafo sem aferição desde 2025","Para-brisa com 6 danos, 2 trincas acima de 30 cm"]),
         ("⚠️ Reincidência",["Mesmo ônibus autuado em outubro de 2026","Prazo para corrigir as falhas não foi cumprido, segundo a PRF"]),
         ("🧑‍🤝‍🧑 Passageiros e veículo",["Passageiros seguiram para Criciúma por aplicativo","Ônibus no pátio até regularizar documentos e consertos","PRF: 191"])]),
]

arts=[]
for i,a in enumerate(ARTS):
    capa_og(IMG/a["raw"],a["capa"],a["og"])
    art={
     "slug":a["slug"],"data":"2026-12-29","hora":"12:00",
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
agora=datetime(2026,12,29,12,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art,a in reversed(arts):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-29T12:00:00-03:00</news:publication_date>\n"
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
