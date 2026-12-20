#!/usr/bin/env python3
"""Atualiza matéria Verão Balneário Gaivota (mesma URL) + Shows/Agenda, 20/12/2026."""
import html as H, importlib.util, json, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
SLUG = "verao-balneario-gaivota-2026-2027-programacao-completa-reveillon-carnagaiva"
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong, padrão
CAPA_BRUTA = BASE / "instagram/media-generation-foto-jornal-stica-realista-hor-0-28bd8439-e13e-444e-ac27-30871b827259.webp"
POSTERS = [Path.home()/"workspace/user/files/1002000867_33_ys4r.png",
           Path.home()/"workspace/user/files/1002000868_34_oq2v.png",
           Path.home()/"workspace/user/files/1002000869_35_03mx.png"]

# Shows/Agenda partem da main sincronizada (shows local estava atrasado)
shutil.copy("/tmp/shows-main.html", BASE/"shows.html")

def salvar_webp(img, dst, maximo=120_000):
    for q in (84,78,72,66,60,54,48):
        img.save(dst,"WEBP",quality=q,method=6)
        if dst.stat().st_size<=maximo: break
    print(dst.name, dst.stat().st_size)

capa_nome = "verao-balneario-gaivota-programacao-shows-praia-fogos-20261220.webp"
salvar_webp(Image.open(CAPA_BRUTA).convert("RGB").resize((1200,800)), BASE/"images"/capa_nome)
og_nome = "verao-balneario-gaivota-programacao-og-20261220.jpg"
og = Image.open(CAPA_BRUTA).convert("RGB"); og.thumbnail((1200,1200))
canvas = Image.new("RGB",(1200,630)); canvas.paste(og.crop((0,(og.height-630)//2,1200,(og.height+630)//2)) if og.height>=630 else og,(0,0))
canvas.save(BASE/"images"/og_nome,"JPEG",quality=82)
print(og_nome,(BASE/"images"/og_nome).stat().st_size)

CORPO = [
 "Atualização — 20/12, às 15h45: a Prefeitura de Balneário Gaivota divulgou os cartazes oficiais com a programação completa do Verão Balneário Gaivota 2026/2027, de dezembro a fevereiro. Esta matéria foi atualizada com todas as datas, horários e locais confirmados nos cartazes das Secretarias de Turismo e de Esportes.",
 "Serviço — onde: Balneário Gaivota, em pontos como o Estádio Domingos da Silva, a 3ª Avenida, a Quadra Coberta Turimar, as Areias Claras, a Arena Manaus, a Arena GWP e a Avenida Beira Mar, conforme cada atração. Quando: de 20 de dezembro de 2026 a 21 de fevereiro de 2027. Como participar: é só chegar nos dias e horários da programação abaixo; a Prefeitura não divulgou venda de ingressos nos cartazes oficiais.",
 "DEZEMBRO — 20/12: Hard Roía Motocross, no Estádio Domingos da Silva. 29/12: às 19h30, cerimonial de aniversário de emancipação com homenagens e corte do bolo de 31 metros; às 20h30, show com a Banda GDO. 30/12: Escolha da Garota Verão, da Rádio 93 FM, e às 21h show com a Banda Plano B. 31/12, Réveillon: às 22h, show com a banda Novos Garotos; à meia-noite, a tradicional queima de fogos; e às 00h10, show com a dupla Elton e Everton.",
 "JANEIRO, shows às 21h — 01/01: Primeira Dama e Hugo Oliveira. 02/01: Banda Vaneira. 03/01: Grupo Vaneirah. 07/01: Estação Fandangueira e DJ Cardoso. 14/01: Furacão da Vaneira e DJ Manim Borges. 21/01: Grupo Fuzarka e DJ Daniel's. 28/01: Banda Brilha Som.",
 "JANEIRO, esporte e Arena Verão — 04/01: início da Arena Verão com muay thai na 3ª Avenida, toda segunda-feira. 05/01: Arena Verão com surf, futevôlei e vôlei de praia, às terças e quintas. 06/01: Praiano de Futsal, na Quadra Coberta Turimar. 09/01: aula de zumba na 3ª Avenida, todas as sextas, e Praiano de Futebol de Areia, na Passarela da 3ª Avenida. 16/01: 1ª Etapa do Circuito GWP de Vôlei de Praia e Matric Beach Bike. 17/01: Retrô Car Show às 10h, 1ª Etapa do Circuito GWP de Vôlei de Praia e 47º AGS Open de Surf. 23 e 24/01: Arrancada de Motos de Balneário Gaivota, nas Areias Claras. 24/01: Missa Jesus na minha Praia às 10h, Corrida Rústica São Sebastião e Basquete Street. 30/01: Mar de Respeito, Onda Orgulho, às 9h, e Futevôlei Taça E. Luchina, na Arena Manaus.",
 "FEVEREIRO — 02/02: Procissão de Iemanjá às 18h, com saída da 3ª Avenida. CARNAGAIVA, shows às 21h: 05/02, Banda Bizz e DJ Martinelo; 06/02, Plano B e DJ Daniel's; 07/02, Jeito Louco e DJ Cardoso, com desfile dos blocos e escolas de samba; 08/02, Lucio Zilli e DJ Marlon Borges; 09/02, Pagode Fissura e DJ Cardoso. 13/02: Gaivota Night Run. 14/02: Street Car Fest, encontro de carros rebaixados na Avenida Beira Mar, às 10h, e 2ª Etapa do Circuito GWP de Vôlei de Praia. 20/02: 1º Encontro Cultural e de Inclusão de Balneário Gaivota, na Quadra da Turimar, às 14h, e Etapa Final do Circuito GWP de Vôlei de Praia, na Arena GWP. 21/02: 1º Encontro Cultural e de Inclusão, na Quadra da Turimar, às 14h, e Obstacle Race.",
 "Guarde as datas, monte a agenda da família e acompanhe as atualizações aqui no Portal LivreSom: se a Prefeitura mudar algum horário ou local, esta mesma matéria será atualizada.",
 "Por Jorge Pimentel, com edição de Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota, Secretarias de Turismo e de Esportes. Narração: repórter do Portal LivreSom.",
]

def audio(titulo):
    mp3 = BASE/"audios"/(SLUG+"-atualizacao-20261220.mp3")
    if mp3.exists(): print("audio existe"); return mp3.name
    bruto = mp3.with_name(".bruto-"+mp3.name)
    texto = (titulo+". "+" ".join(CORPO)).replace("DJ Daniel's","DJ Daniels")
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin",
                        "--language","pt_BR","--voice",VOZ],
                       input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:300]); assert x.returncode==0 and bruto.exists(), x.stderr[:400]
    assert VOZ in x.stdout
    y = subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
    assert y.returncode==0, y.stderr[:400]; bruto.unlink()
    print("audio",mp3.name,mp3.stat().st_size); return mp3.name

dados = json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art = next(d for d in dados if d["slug"]==SLUG)
art.update({
 "titulo":"Verão Balneário Gaivota 2026/2027: programação completa com shows, Réveillon, Arena Verão e Carnagaiva",
 "subtitulo":"Cartazes oficiais da Prefeitura trazem todas as datas de dezembro a fevereiro: bolo de 31 metros, fogos à meia-noite, shows às 21h em janeiro e cinco noites de Carnagaiva",
 "resumo":"Programação completa do Verão Balneário Gaivota 2026/2027, de 20 de dezembro a 21 de fevereiro: aniversário da cidade, Réveillon com fogos, shows, Arena Verão, Arrancada de Motos e Carnagaiva",
 "imagem":capa_nome,"img_w":1200,"img_h":800,"imagem_credito":"Imagem ilustrativa","imagem_tipo":"ilustrativa",
 "img_alt":"Famílias na areia assistindo a show em palco na beira-mar e fogos de artifício sobre o mar em noite de verão",
 "fonte_nome":"Prefeitura de Balneário Gaivota, Secretarias de Turismo e de Esportes",
 "ordem":320,"label":"Cidades · Balneário Gaivota · 15/12, 18:44 · atualizado 20/12, 15h45",
 "audio":audio("Verão Balneário Gaivota 2026/2027: programação completa com shows, Réveillon, Arena Verão e Carnagaiva"),
 "corpo":CORPO,
})
dados = [dados[0],art]+[d for d in dados[1:] if d["slug"]!=SLUG]
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("noticias.json",len(dados),[d["slug"] for d in dados[:3]])
pagina = gp.render_artigo(art,dados)
assert pagina.count('name="portal:audio"')==1
# OG 1200x630 dedicado
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa_nome}",
                        f"https://portal.livresom.com/images/{og_nome}",1)
pagina = pagina.replace('og:image:width" content="1200"','og:image:width" content="1200"')
import re
pagina = re.sub(r'(og:image:height" content=")\d+(")',r'\g<1>630\2',pagina,count=1)
(BASE/"noticias"/f"{SLUG}.html").write_text(pagina,encoding="utf-8")
print("pagina ok", len(pagina))

# ---------- SHOWS ----------
shows = (BASE/"shows.html").read_text(encoding="utf-8")
shows = shows.replace("Av. Beira-Mar, após cerimonial das 19h30 e bolo de 31 metros pelos 31 anos do município.",
                      "Cerimonial de aniversário de emancipação com homenagens às 19h30, corte do bolo de 31 metros e show às 20h30.")
shows = shows.replace("Orla da Av. Beira-Mar, após a Escolha da Garota Verão Rádio 93 FM.",
                      "Escolha da Garota Verão Rádio 93 FM e show às 21h.")
def card(dia,mes,titulo,desc):
    return (f'<article class="pl-show"><div class="pl-date"><b>{dia}</b><span>{mes}</span></div>'
            f'<div><span class="pl-tag">Balneário Gaivota</span><h3>{titulo}</h3><p>{desc}</p>'
            f'<p class="pl-paid">Entrada não confirmada</p>'
            f'<p class="pl-fonte">Fonte: Prefeitura de Balneário Gaivota, cartaz oficial do Verão Balneário Gaivota</p></div></article>\n')
jan = "".join([
 card("01","jan","Primeira Dama e Hugo Oliveira","Show às 21h, na programação do Verão Balneário Gaivota."),
 card("02","jan","Banda Vaneira","Show às 21h."),
 card("03","jan","Grupo Vaneirah","Show às 21h."),
 card("07","jan","Estação Fandangueira e DJ Cardoso","Show às 21h."),
 card("14","jan","Furacão da Vaneira e DJ Manim Borges","Show às 21h."),
 card("21","jan","Grupo Fuzarka e DJ Daniel's","Show às 21h."),
 card("28","jan","Banda Brilha Som","Show às 21h."),
])
ini = shows.find('<div class="pl-card"><div class="in"><span class="pl-tag gold">Balneário Gaivota · janeiro</span>')
assert ini>0
fim = shows.find("</div></div>",ini)+len("</div></div>")
shows = shows[:ini]+jan+shows[fim:]
carna = "".join([
 card("05","fev","Carnagaiva — Banda Bizz e DJ Martinelo","Show às 21h, abertura do Carnagaiva."),
 card("06","fev","Carnagaiva — Plano B e DJ Daniel's","Show às 21h."),
 card("07","fev","Carnagaiva — Jeito Louco e DJ Cardoso","Show e desfile dos blocos e escolas de samba, às 21h."),
 card("08","fev","Carnagaiva — Lucio Zilli e DJ Marlon Borges","Show às 21h."),
 card("09","fev","Carnagaiva — Pagode Fissura e DJ Cardoso","Show às 21h, encerramento do Carnagaiva."),
])
ini = shows.find('<article class="pl-show"><div class="pl-date"><b>05</b><span>a 09 fev</span></div>')
assert ini>0
fim = shows.find("</article>",ini)+len("</article>")
shows = shows[:ini]+carna+shows[fim:]
shows = shows.replace("Grade conferida pela redação em 19/12/2026",
                      "Grade conferida pela redação em 20/12/2026, com a programação oficial completa do Verão Balneário Gaivota")
(BASE/"shows.html").write_text(shows,encoding="utf-8")
print("shows ok", shows.count("Balneário Gaivota"))

# ---------- AGENDA ----------
agenda = (BASE/"agenda.html").read_text(encoding="utf-8")
agenda = agenda.replace("29/12, 19h30: cerimonial, bolo de 31 metros e Banda GDO. 30/12: Escolha da Garota Verão e Banda Plano B. 31/12, 22h: Novos Garotos, fogos à meia-noite e Elton &amp; Everton às 00h10. Programação gratuita.",
 "29/12, 19h30: cerimonial de aniversário de emancipação com homenagens, bolo de 31 metros e Banda GDO às 20h30. 30/12: Escolha da Garota Verão Rádio 93 FM e Banda Plano B às 21h. 31/12, 22h: Novos Garotos, fogos à meia-noite e Elton &amp; Everton às 00h10.")
velho = '<article class="pl-show"><div class="pl-date"><b>04</b><span>jan a 21 fev</span></div><div><span class="pl-tag">Balneário Gaivota</span><h3>Verão Balneário Gaivota 2027</h3><p>Arena Verão com muay thai, surf, futevôlei e zumba, shows às 21h, Arrancada de Motos em 23 e 24/01, Procissão de Iemanjá em 02/02 e Carnagaiva de 05 a 09/02.</p><p class="pl-fonte">Fonte: Prefeitura de Balneário Gaivota</p></div></article>'
assert velho in agenda
novo = "".join([
 card("01","jan","Verão Balneário Gaivota — shows de janeiro às 21h","01/01 Primeira Dama e Hugo Oliveira · 02/01 Banda Vaneira · 03/01 Grupo Vaneirah · 07/01 Estação Fandangueira e DJ Cardoso · 14/01 Furacão da Vaneira e DJ Manim Borges · 21/01 Grupo Fuzarka e DJ Daniel's · 28/01 Banda Brilha Som."),
 card("04","jan","Arena Verão e esporte em janeiro","04/01 muay thai na 3ª Avenida (toda segunda) · 05/01 surf, futevôlei e vôlei de praia (terças e quintas) · 06/01 Praiano de Futsal na Quadra Coberta Turimar · 09/01 zumba na 3ª Avenida (todas as sextas) e Praiano de Futebol de Areia na Passarela da 3ª Avenida · 16/01 Circuito GWP de Vôlei de Praia e Matric Beach Bike · 17/01 Retrô Car Show às 10h, Circuito GWP e 47º AGS Open de Surf · 23 e 24/01 Arrancada de Motos nas Areias Claras · 24/01 Missa Jesus na minha Praia às 10h, Corrida Rústica São Sebastião e Basquete Street · 30/01 Mar de Respeito, Onda Orgulho, às 9h, e Futevôlei Taça E. Luchina na Arena Manaus."),
 card("02","fev","Verão Balneário Gaivota — fevereiro","02/02 Procissão de Iemanjá às 18h, saída da 3ª Avenida · 05 a 09/02 Carnagaiva, shows às 21h · 13/02 Gaivota Night Run · 14/02 Street Car Fest na Av. Beira Mar às 10h e 2ª Etapa do Circuito GWP de Vôlei de Praia · 20 e 21/02 1º Encontro Cultural e de Inclusão na Quadra da Turimar às 14h, Etapa Final do Circuito GWP na Arena GWP (20/02) e Obstacle Race (21/02)."),
])
agenda = agenda.replace(velho,novo)
(BASE/"agenda.html").write_text(agenda,encoding="utf-8")
print("agenda ok")

# ---------- INSTAGRAM (pronto, sem disparar cartão) ----------
ig = BASE/"instagram"; ig.mkdir(exist_ok=True)
def fonte(tam,bold=True):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try: return ImageFont.truetype(p,tam)
        except Exception: pass
    return ImageFont.load_default()
def slide(img, dst, W=1080, Hh=1350):
    img = img.convert("RGB"); escala = max(W/img.width, Hh/img.height)
    img = img.resize((round(img.width*escala),round(img.height*escala)),Image.LANCZOS)
    x=(img.width-W)//2; y=(img.height-Hh)//2
    img.crop((x,y,x+W,y+Hh)).save(dst,"JPEG",quality=88)
    print(dst.name, dst.stat().st_size)
slide(Image.open(CAPA_BRUTA), ig/"verao-gaivota-carrossel-1-20261220-limpo.jpg")
for i,p in enumerate(POSTERS,2):
    slide(Image.open(p), ig/f"verao-gaivota-carrossel-{i}-20261220-limpo.jpg")
story = Image.open(CAPA_BRUTA).convert("RGB")
escala=max(1080/story.width,1920/story.height)
story=story.resize((round(story.width*escala),round(story.height*escala)),Image.LANCZOS)
x=(story.width-1080)//2; story=story.crop((x,0,x+1080,1920))
d=ImageDraw.Draw(story,"RGBA"); d.rectangle([0,1330,1080,1920],fill=(8,20,60,215))
d.multiline_text((60,1390),"VERÃO BALNEÁRIO\nGAIVOTA 2026/2027",font=fonte(84),fill="white",spacing=8)
d.multiline_text((60,1600),"Programação completa:\nshows, Réveillon e Carnagaiva\nMatéria completa no site — link na bio",font=fonte(46,False),fill=(255,220,120),spacing=10)
story.save(ig/"verao-gaivota-story-20261220-limpo.jpg","JPEG",quality=88)
print("story ok")
(ig/"legenda-verao-gaivota-20261220.txt").write_text(
"☀️ Verão Balneário Gaivota 2026/2027: a programação completa saiu!\n\n"
"De 20 de dezembro a 21 de fevereiro tem aniversário da cidade com bolo de 31 metros, Réveillon com fogos à meia-noite, shows em janeiro, Arena Verão, Arrancada de Motos e cinco noites de Carnagaiva.\n\n"
"👉 Todas as datas, horários e locais na matéria completa — link na bio.\n\n"
"Fonte: @prefeiturabalneariogaivota\n\n"
"#BalnearioGaivota #Verao2027 #Carnagaiva #Reveillon #AMESC #PortalLivreSom\n",encoding="utf-8")
print("legenda ok")
