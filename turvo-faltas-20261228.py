#!/usr/bin/env python3
"""28/12 16:15 Maikon: Turvo 10.457 faltas — atualização mesma URL das 10h (8.124)."""
import html as H, importlib.util, json, re, subprocess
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
    if src.width/src.height>=W/Hh: fg=src.resize((W,int(W*src.height/src.width)))
    else: fg=src.resize((int(Hh*src.width/src.height),Hh))
    bg.paste(fg,((W-fg.width)//2,(Hh-fg.height)//2));return bg
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards\">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:300]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)

slug="turvo-8124-faltas-consultas-saude-2026-como-desmarcar"
capa="turvo-cemiss-secretaria-saude-faltas-consultas-20261228-limpo.webp"
og="turvo-cemiss-secretaria-saude-faltas-consultas-20261228-og-limpo.jpg"
im=Image.open(ML/"27/27b449d25559da4f71bab525f41f5142343c5741e84392a35a0f56825ebc72f2.jpg").convert("RGB")
timbra(inteiro_blur(im,1200,675)).save(BASE/"images"/capa,quality=84)
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
print(capa,(BASE/"images"/capa).stat().st_size,og)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
art=next(d for d in dados if d["slug"]==slug)
art.update({
 "titulo":"Turvo registra mais de 10 mil faltas em consultas na rede municipal de saúde em 2026",
 "subtitulo":"Foram 10.457 ausências no ano — 5.441 com clínico geral, 2.683 odontológicas e 2.333 com especialistas; Secretaria pede que quem não puder ir avise a unidade",
 "resumo":"Turvo teve 10.457 faltas em consultas em 2026; Secretaria de Saúde orienta comparecer ou avisar por telefone para liberar a vaga a outro paciente",
 "imagem":capa,"img_w":1200,"img_h":675,
 "imagem_credito":"CEMISS — Centro Municipal Integrado de Saúde e Social Frei José Milanez, onde fica a Secretaria de Saúde de Turvo. Foto: Prefeitura de Turvo/divulgação",
 "imagem_tipo":"foto",
 "img_alt":"Fachada do CEMISS Frei José Milanez, sede da Secretaria de Saúde de Turvo, vista da rua com árvore de Natal decorativa",
 "fonte_nome":"Prefeitura de Turvo e Secretaria Municipal de Saúde de Turvo, 28/12/2026",
 "fontes":art["fontes"]+[{"titulo":"Prefeitura de Turvo — 10.457 faltas em consultas na rede municipal de saúde em 2026 e orientação para 2027","slug_curto":"TURVO2026-06"}],
 "audio":slug+"-v2.mp3",
 "corpo":[
  "Atualização — 28/12/2026, às 16h15: a Secretaria Municipal de Saúde de Turvo fechou o levantamento de 2026 com 10.457 faltas em consultas médicas, odontológicas e com especialistas. O total soma as 5.441 faltas com clínico geral e as 2.683 odontológicas já divulgadas pela Prefeitura às 10h desta segunda-feira (28), mais 2.333 faltas em consultas com médicos especialistas.",
  "Comparecer a uma consulta agendada ou avisar com antecedência quando não for possível estar presente é uma atitude simples, mas que faz diferença para toda a rede de saúde, reforça a Secretaria. Por trás de cada ausência existe uma vaga que poderia ter sido aproveitada por outra pessoa que também aguarda atendimento: quando o paciente não comparece e não comunica previamente a unidade, a equipe perde a oportunidade de reorganizar a agenda e disponibilizar aquele horário a quem precisa.",
  "Diante desse cenário, a orientação é entrar em contato por telefone com a unidade de saúde onde a consulta foi marcada, avisando com antecedência caso surja algum imprevisto, para que a vaga possa ser disponibilizada a outra pessoa. A conscientização sobre as faltas é também uma forma de promover o respeito ao próximo e contribuir para o melhor aproveitamento dos serviços públicos de saúde, destaca a Secretaria.",
  "O número chama atenção porque Turvo fechou 2026 com uma rede de Atenção Primária movimentada: no balanço de 12 meses divulgado pela Secretaria Municipal de Saúde, foram 55.814 consultas médicas com clínico geral e 5.923 consultas odontológicas nas Unidades Básicas de Saúde, além de 74.837 exames laboratoriais e 480 consultas de telemedicina desde 1º de setembro. As faltas acontecem numa rede que atende muito — e cada vaga perdida pesa na fila de quem aguarda.",
  "Para 2027, o recado da Secretaria é direto: agendou, compareça. Se não puder ir, avise a unidade de saúde por telefone. Sua falta faz falta para alguém. O atendimento nas unidades é gratuito pelo SUS.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Turvo e da Secretaria Municipal de Saúde de Turvo. Narração: repórter do Portal LivreSom."]})
audio(art["audio"],
 "Turvo registra mais de dez mil faltas em consultas na rede municipal de saúde em dois mil e vinte e seis. "
 "Atualização desta segunda-feira, dia vinte e oito: a Secretaria Municipal de Saúde fechou o levantamento do ano com dez mil, quatrocentas e cinquenta e sete faltas. "
 "Foram cinco mil, quatrocentas e quarenta e uma faltas em consultas com clínico geral, duas mil, seiscentas e oitenta e três em atendimentos odontológicos e duas mil, trezentas e trinta e três em consultas com médicos especialistas. "
 "Por trás de cada ausência existe uma vaga que poderia ter sido aproveitada por outra pessoa que também aguarda atendimento. "
 "A orientação da Secretaria é simples: se não puder comparecer, avise por telefone a unidade de saúde onde a consulta foi marcada, com antecedência, para que o horário seja liberado a quem precisa. "
 "Para dois mil e vinte e sete, o recado é direto: agendou, compareça. Se não puder ir, avise. Sua falta faz falta para alguém. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Turvo e da Secretaria Municipal de Saúde. Narração: repórter do Portal LivreSom.",
 "avocado_v2:qvd_03311")

bloco=cards("🏥 As faltas de 2026 em cards",[
 ("10.457 faltas",["Total de ausências em consultas em 2026","Levantamento da Secretaria Municipal de Saúde"]),
 ("5.441",["Faltas em consultas com clínico geral","Nas unidades de saúde do município"]),
 ("2.683",["Faltas em atendimentos odontológicos"]),
 ("2.333",["Faltas em consultas com médicos especialistas"]),
 ("☎️ Não pode ir? Avise",["Ligue para a unidade onde a consulta foi marcada","Avise com antecedência e libere a vaga a outro paciente"]),
 ("📅 Recado para 2027",["Agendou, compareça!","Sua falta faz falta para alguém"]),
])
pagina=gp.render_artigo(art,dados)
ancora="<p>Atualização — 28/12/2026"
assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
pagina=re.sub(r'"dateModified": "[^"]+"','"dateModified": "2026-12-28T16:15:00-03:00"',pagina,count=1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "TURVO2026-06" in pagina and "10.457" in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug,len(pagina))
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
mp3=BASE/"audios"/art["audio"]
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug],"catalogo",len(dados))
