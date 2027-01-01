#!/usr/bin/env python3
"""Edição 06h 01/01/2027 — Bom Dia AMESC, desfechos da virada coletor 1087/1088
mesma URL, tempo/BR-101 1089 no Bom Dia, horóscopo sem áudio. Sem revarrer."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista,cor="#046a38"):
    css=CSS.replace("#046a38",cor)
    return css+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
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
def fonte(curta,titulo,url,slug):
    r=subprocess.run(["python3","tools/fonte_curta.py","registrar",curta,titulo,url,slug],
                     cwd=BASE,capture_output=True,text=True)
    print("fonte",curta,r.stdout.strip(),r.stderr.strip());assert r.returncode==0
def dur(mp3):
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],
                       capture_output=True,text=True)
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],
                       capture_output=True,text=True).stderr
    print(mp3.name,[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()),3)
VOZ="avocado_v2:vdc_5723_pt_br_2324b424"
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados)==669,len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)

# ---------- capa Bom Dia (programa premium, data grande) ----------
im=Image.open(BASE/"images/bom-dia-amesc-2026-12-31.webp").convert("RGB")
d=ImageDraw.Draw(im); d.rectangle([0,638,1200,800],fill=(4,18,38)); d.rectangle([0,638,1200,643],fill=(255,190,30))
fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",56)
fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",32)
t1="SEXTA  •  01/01/2027  •  06:00"; t2="2027 chegou: virada lotada na orla, manhã de praia e temporal à tarde"
for t,f,y,c in [(t1,fb,662,(255,210,63)),(t2,fs,738,(255,255,255))]:
    w=d.textlength(t,font=f); d.text(((1200-w)/2,y),t,font=f,fill=c)
capa_b="bom-dia-amesc-2027-01-01.webp"; og_b="bom-dia-amesc-2027-01-01-og.jpg"
im.save(BASE/"images"/capa_b,quality=72)
im.crop((0,170,1200,800)).save(BASE/"images"/og_b,quality=85)
print(capa_b,(BASE/"images"/capa_b).stat().st_size)

slug_b="bom-dia-amesc-2027-01-01"
corpo_b=[
 "⏳ Validade deste serviço: sexta-feira, 01/01/2027. O quadro do tempo segue os boletins da Defesa Civil de Santa Catarina nº 365/2026 e a atualização nº 233/2026, ambos de quinta-feira (31), e o aviso amarelo de tempestade do INMET para esta sexta-feira (1º). Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC, e feliz 2027. Este é o serviço da manhã do Portal LivreSom para esta sexta-feira, 1º de janeiro de 2027, feriado de Ano-Novo, com prioridade para Sombrio e Balneário Gaivota.",
 "A virada na orla: em Balneário Gaivota, a multidão tomou a Terceira Avenida e a Avenida Beira-Mar na chegada de 2027, mesmo com chuva, segundo os registros da Gaiva TV e do colunista Jorge Pimentel, que anunciou a festa com o prefeito Kekinha e o vice-prefeito Jonatã Coelho presentes. A estimativa oficial de público ainda não foi divulgada pela Prefeitura — o número que circula em veículo local não tem confirmação oficial, e o Portal LivreSom atualiza a matéria do Réveillon assim que sair o balanço. Em Balneário Arroio do Silva, a Prefeitura informou que a Festa da Virada movimentou a praça central e a orla mesmo com chuva. Em Torres, o perfil oficial de turismo registrou a chegada de 2027 com espetáculo de luzes à beira-mar da Praia Grande. Sem intercorrência relatada nos três municípios até o início desta manhã.",
 "Tempo hoje: a sexta-feira (1º) começa com manhã de tempo firme em boa parte de Santa Catarina, boa para a praia nas primeiras horas, e os temporais voltam a partir do início da tarde, com risco moderado e pontualmente alto, segundo a Defesa Civil de Santa Catarina. O INMET mantém aviso amarelo de tempestade para hoje. Quem for para a areia deve ficar de olho no céu a partir do meio-dia e sair da água ao primeiro sinal de trovão. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
 "Praia: o relatório nº 5 de balneabilidade do Instituto do Meio Ambiente de Santa Catarina, o IMA, com coletas de segunda-feira (28), mantém Balneário Gaivota com seis dos sete pontos próprios para banho; o único impróprio é o Ponto 02, em frente à Rua Espírito Santo. Como choveu na virada, vale a recomendação do IMA de evitar banho de mar nas 24 a 48 horas após chuva intensa, principalmente perto de saídas de canais e galerias.",
 "Estrada: hoje é um dos dias de pico de movimento na BR-101 Sul. A concessionária Motiva Costeira estima mais de 1 milhão de passagens entre Paulo Lopes e Passo de Torres de quarta-feira (30) a segunda-feira (4), com picos em quinta-feira (31), nesta sexta-feira (1º) e no domingo (3). A Operação Ano Novo da Polícia Rodoviária Federal, a PRF, segue até domingo (3), com fiscalização reforçada. Até o início desta manhã, não havia registro de acidente, fila ou interdição novos no trecho da AMESC. O atendimento da Motiva Costeira funciona 24 horas pelo telefone gratuito 0800 255 5550; emergência na rodovia federal é com a PRF pelo 191.",
 "Sombrio e Gaivota hoje: feriado de Ano-Novo, com serviços públicos em regime de feriado. Em Sombrio, o cinema segue fechado nesta sexta-feira (1º) e reabre no sábado (2). Em Balneário Gaivota, quem tem imóvel na cidade já pode se programar: o IPTU 2027 tem desconto na cota única até 29 de janeiro, e a Taxa de Coleta de Lixo 2027 do SAMAE começa a ser cobrada a partir de segunda-feira (4), conforme divulgado pela Prefeitura. Em Torres, os bloqueios de trânsito da orla valem até as 8h de hoje e a ponte pênsil entre Torres e Passo de Torres reabre às 7h.",
 "Energia: no último boletim da Celesc divulgado na noite de quinta-feira (31), às 19h54, a Regional Criciúma registrava 576 unidades sem energia, sendo 313 em Balneário Gaivota, em plena noite de Réveillon. Até o início desta manhã não havia boletim novo localizado; quem segue sem luz deve registrar a ocorrência nos canais oficiais da Celesc. A matéria completa está no Portal LivreSom e será atualizada com o próximo boletim.",
 "Horóscopo: as previsões de Madame Astra para esta sexta-feira (1º), primeiro dia de 2027, com os 12 signos, já estão na página do horóscopo do Portal LivreSom, junto com as de amanhã, sábado (2).",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET, da Motiva Costeira, da PRF, do IMA, da Celesc e das prefeituras da região. Narração: repórter do Portal LivreSom."]
art_b={"slug":slug_b,"data":"2027-01-01","hora":"06:00","imagem":capa_b,"img_w":1200,"img_h":800,
 "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Serviço · Sombrio · 01/01, 06:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug_b+".mp3",
 "titulo":"Bom dia, AMESC: sexta (1º) de Ano-Novo com virada lotada na orla, manhã de praia e temporal à tarde em Sombrio e Gaivota — 01/01",
 "subtitulo":"Gaivota, Arroio do Silva e Torres receberam 2027 com multidão mesmo com chuva; Defesa Civil prevê manhã firme e temporais a partir do início da tarde, e a BR-101 Sul tem pico de movimento hoje",
 "resumo":"Sexta (1º), Ano-Novo, em Sombrio e Balneário Gaivota: virada lotada na orla, manhã de praia, temporais à tarde, pico na BR-101 Sul, IPTU da Gaivota e horóscopo de Madame Astra",
 "cidade":"Sombrio","cidade_key":"sombrio","cidades_keys":["sombrio","gaivota"],"categoria":"Serviço","categoria_key":"servico",
 "imagem_credito":"Arte do programa Bom dia AMESC — Portal LivreSom",
 "img_alt":"Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de sexta-feira, 1º de janeiro de 2027, às 6h",
 "fonte_nome":"Defesa Civil de Santa Catarina, INMET, Motiva Costeira, PRF, IMA, Celesc e prefeituras da região",
 "fontes":[{"titulo":"Defesa Civil de Santa Catarina — previsão nº 365/2026 e atualização nº 233/2026, de 31/12/2026","slug_curto":"TEMPO2026-53"},
  {"titulo":"Motiva Costeira — operação de Natal sem vítimas fatais e orientações para o Ano Novo na BR-101 Sul","slug_curto":"BR1012026-05"},
  {"titulo":"Gaiva TV — virada de 2026 para 2027 com multidão na Terceira Avenida, em Balneário Gaivota, 01/01/2027","slug_curto":"GAIVOTA2026-18"}],
 "corpo":corpo_b}
audio(art_b["audio"],
 "Bom dia, AMESC, e feliz dois mil e vinte e sete. Sexta-feira, primeiro de janeiro, feriado de Ano-Novo, serviço da manhã do Portal LivreSom, com prioridade para Sombrio e Balneário Gaivota. "
 "A virada na orla: em Balneário Gaivota, a multidão tomou a Terceira Avenida e a Avenida Beira-Mar na chegada de dois mil e vinte e sete, mesmo com chuva, segundo a Gaiva TV e o colunista Jorge Pimentel. A estimativa oficial de público ainda não foi divulgada pela Prefeitura. No Arroio do Silva, a festa movimentou a praça central e a orla, e em Torres houve espetáculo de luzes à beira-mar da Praia Grande, segundo os perfis oficiais. "
 "Tempo hoje: manhã de tempo firme, boa para a praia nas primeiras horas, e temporais voltando a partir do início da tarde, com risco moderado e pontualmente alto, segundo a Defesa Civil de Santa Catarina. Fique de olho no céu a partir do meio-dia. Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Estrada: hoje é dia de pico na B R cento e um Sul, e a Operação Ano Novo da Polícia Rodoviária Federal segue até domingo. Até o início desta manhã, sem acidente ou interdição novos no trecho da AMESC. "
 "Em Sombrio, o cinema segue fechado hoje e reabre no sábado. Na Gaivota, o I P T U dois mil e vinte e sete tem desconto na cota única até vinte e nove de janeiro. "
 "As previsões de Madame Astra para o primeiro dia de dois mil e vinte e sete, com os doze signos, já estão na página do horóscopo do Portal LivreSom. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",VOZ)
bloco_b=cards("🌅 Bom dia, AMESC — sexta-feira, 01/01/2027, às 06:00",[
 ("🎆 Virada lotada",["Gaivota: multidão na Terceira Avenida mesmo com chuva","Arroio e Torres também lotaram a orla"]),
 ("⛈️ Tempo hoje",["Manhã firme, temporais a partir do início da tarde","Risco moderado e pontualmente alto (Defesa Civil)"]),
 ("🏖️ Praia na Gaivota",["6 de 7 pontos próprios (IMA, coletas de 28/12)","Evite banho 24–48h após chuva intensa"]),
 ("🚗 BR-101 Sul",["Pico de movimento hoje, operação PRF até domingo (3)","Sem interdição nova no trecho da AMESC"]),
 ("🏛️ Feriado hoje",["Sombrio: cinema fechado, reabre sábado (2)","Gaivota: IPTU 2027 com desconto até 29/01"]),
 ("🌉 Torres–Passo",["Bloqueios da orla até as 8h de hoje","Ponte pênsil reabre às 7h"]),
 ("💡 Energia",["Celesc às 19h54 de ontem: 313 unidades sem luz na Gaivota","Aguardando boletim novo da concessionária"]),
 ("🔮 Horóscopo",["Madame Astra: os 12 signos de hoje e de amanhã","Na página do horóscopo do Portal LivreSom"])])

assert slug_b not in {d["slug"] for d in dados}
dados.insert(1,art_b)
pagina=gp.render_artigo(art_b,dados)
ancora="<p>"+art_b["corpo"][0][:40]; assert ancora in pagina,ancora
pagina=pagina.replace(ancora,bloco_b+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{art_b['imagem']}",f"https://portal.livresom.com/images/{og_b}")
pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
(BASE/"noticias"/f"{slug_b}.html").write_text(pagina,encoding="utf-8")
print("pagina",slug_b,len(pagina))

# ---------- atualizações mesma URL (desfechos da virada) ----------
def atualizar(slug,paras,label,resumo,audio_nome,audio_texto,bloco,fonte_nova):
    d=next(e for e in dados if e["slug"]==slug)
    if not d["corpo"][0].startswith(paras[0][:40]): d["corpo"]=paras+d["corpo"]
    d["label"]=label; d["audio"]=audio_nome; d["resumo"]=resumo
    if fonte_nova and not any(f.get("slug_curto")==fonte_nova["slug_curto"] for f in d.get("fontes",[])):
        d.setdefault("fontes",[]).append(fonte_nova)
    audio(audio_nome,audio_texto,VOZ)
    p=BASE/"noticias"/f"{slug}.html"; h=p.read_text(encoding="utf-8")
    h=re.sub(r'content="/audios/[^"]+\.mp3"',f'content="/audios/{audio_nome}"',h,count=1)
    h=re.sub(r'("dateModified": ")[^"]+(")',r'\g<1>2027-01-01T06:00:00-03:00\g<2>',h)
    if paras[0][:40] not in h:
        marca='<div class="artigo-corpo">'; assert marca in h
        h=h.replace(marca,marca+"\n        "+bloco+"".join(f"<p>{t}</p>\n        " for t in paras),1)
    if fonte_nova and fonte_nova["slug_curto"] not in h:
        li=(f'<li><span class="pl-fonte-titulo">{H.escape(fonte_nova["titulo"])}</span><br>'
            f'<a href="https://fonte.livresom.com/{fonte_nova["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_nova["slug_curto"]}</a></li>')
        if "</ul></section>" in h:
            h=h.replace("</ul></section>",li+"</ul></section>",1)
        else:
            sec=('<section class="pl-fontes"><h2>Fontes</h2><ul>'+li+'</ul></section>')
            h=h.replace("</article>",sec+"</article>",1) if "</article>" in h else h
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
        assert marca not in h,marca
    assert h.count('name="portal:audio"')==1
    p.write_text(h,encoding="utf-8"); print("atualizado",slug,len(h))

slug_g="reveillon-gaivota-tres-dias"
atualizar(slug_g,[
 "Atualização — 01/01/2027 hr06:00: Balneário Gaivota recebeu 2027 com multidão na Terceira Avenida e na Avenida Beira-Mar, mesmo com chuva. A Gaiva TV registrou a virada com shows, fogos vistos do alto e do solo e mensagens do prefeito Kekinha, do vice-prefeito Jonatã Coelho e do vereador Leonardo Dornelles. O colunista Jorge Pimentel, que anunciou a festa, publicou registros da multidão na Avenida Beira-Mar com o prefeito e o vice presentes. A programação seguiu a divulgada pela Prefeitura: DJ Marlon Borges às 21h, Novos Garotos às 22h, fogos sem estampidos à meia-noite e Elton & Éverton a partir das 00h10.",
 "A estimativa oficial de público ainda não foi divulgada pela Prefeitura nem pela Polícia Militar até o início desta manhã — o número de mais de 150 mil pessoas que circula em veículo local não tem confirmação oficial, e esta matéria será atualizada com o balanço oficial de público e de ocorrências assim que for divulgado. O histórico desta matéria, com a programação e as divulgações anteriores, segue abaixo."],
 "Litoral · Balneário Gaivota · 10/12 · atualizado às 06:00 de 01/01",
 "Réveillon em Balneário Gaivota: multidão toma a Terceira Avenida e a beira-mar na virada para 2027 mesmo com chuva; estimativa oficial de público ainda não foi divulgada",
 slug_g+"-v3.mp3",
 "Atualização do Réveillon de Balneário Gaivota, sexta-feira, primeiro de janeiro de dois mil e vinte e sete, às seis horas. "
 "A cidade recebeu o ano novo com multidão na Terceira Avenida e na Avenida Beira-Mar, mesmo com chuva. A Gaiva TV registrou a virada com shows, fogos e mensagens do prefeito Kekinha e do vice-prefeito Jonatã Coelho. O colunista Jorge Pimentel também publicou registros da multidão na beira-mar. "
 "A estimativa oficial de público ainda não foi divulgada pela Prefeitura nem pela Polícia Militar. O número que circula em veículo local não tem confirmação oficial, e esta matéria será atualizada com o balanço oficial assim que sair. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 cards("🎆 Réveillon em Balneário Gaivota — a virada para 2027",[
  ("👥 Multidão na orla",["Terceira Avenida e Avenida Beira-Mar lotadas","Mesmo com chuva, segundo Gaiva TV e Jorge Pimentel"]),
  ("🎶 Como foi",["Novos Garotos às 22h, fogos sem estampidos à meia-noite","Elton & Éverton a partir das 00h10"]),
  ("⏳ Balanço oficial",["Estimativa de público ainda não divulgada","Atualização nesta matéria quando sair"])],cor="#7c2d12"),
 {"titulo":"Gaiva TV — virada de 2026 para 2027 com multidão na Terceira Avenida, em Balneário Gaivota, 01/01/2027","slug_curto":"GAIVOTA2026-18"})

slug_a="arroio-silva-reveillon-jonas-thiago"
atualizar(slug_a,[
 "Atualização — 01/01/2027 hr06:00: Balneário Arroio do Silva recebeu 2027 em clima de festa. Segundo a Prefeitura, mesmo com chuva, moradores, turistas e visitantes marcaram presença na Festa da Virada, que movimentou a praça central e a orla, com os shows da programação já publicada nesta matéria — Jonas & Thiago a partir das 21h30, fogos às 23h59 e Banda Matusa a partir das 00h20. Sem intercorrência relatada até o início desta manhã.",
 "A estimativa oficial de público e o balanço de ocorrências ainda não foram divulgados; esta matéria será atualizada se a Prefeitura divulgar os números. O histórico desta matéria, com a programação completa, segue abaixo."],
 "Eventos · Balneário Arroio do Silva · 30/12, 10:43 · atualizado às 06:00 de 01/01",
 "Réveillon no Arroio do Silva: festa da virada movimenta praça central e orla mesmo com chuva, segundo a Prefeitura; balanço oficial de público ainda não saiu",
 slug_a+"-v4.mp3",
 "Atualização do Réveillon de Balneário Arroio do Silva, sexta-feira, primeiro de janeiro de dois mil e vinte e sete, às seis horas. "
 "Segundo a Prefeitura, mesmo com chuva, moradores, turistas e visitantes marcaram presença na Festa da Virada, que movimentou a praça central e a orla, com Jonas e Thiago, fogos às onze e cinquenta e nove da noite e Banda Matusa depois da meia-noite. "
 "A estimativa oficial de público ainda não foi divulgada. Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 cards("🎆 Réveillon no Arroio do Silva — a virada para 2027",[
  ("👥 Praça e orla cheias",["Moradores, turistas e visitantes mesmo com chuva","Segundo a Prefeitura do Arroio do Silva"]),
  ("🎶 Como foi",["Jonas & Thiago às 21h30, fogos às 23h59","Banda Matusa a partir das 00h20"]),
  ("⏳ Balanço oficial",["Público e ocorrências ainda não divulgados","Atualização nesta matéria quando sair"])],cor="#7c2d12"),
 {"titulo":"Prefeitura de Balneário Arroio do Silva — município recebe 2027 com festa na praça central e na orla mesmo com chuva, 01/01/2027","slug_curto":"ARROIOREVEILLON2026-04"})

slug_t="reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
atualizar(slug_t,[
 "Atualização — 01/01/2027 hr06:00: Torres recebeu 2027 com festa, alegria e espetáculo de luzes à beira-mar da Praia Grande, segundo o perfil oficial de turismo do município, em registro da madrugada desta sexta-feira (1º). A programação seguiu a já publicada nesta matéria, com fogos sem estampido à meia-noite e Os Paralamas do Sucesso a partir das 00h15, com acesso livre e gratuito à orla. Sem intercorrência relatada até o início desta manhã.",
 "Os bloqueios de trânsito na orla e no Centro valem até as 8h de hoje, e a ponte pênsil entre Torres e Passo de Torres reabre às 7h. A estimativa oficial de público ainda não foi divulgada; esta matéria será atualizada com o balanço oficial, se sair. O histórico desta matéria, com a programação completa, segue abaixo."],
 "Eventos · Torres · 11/12, 18:00 · atualizado às 06:00 de 01/01",
 "Réveillon de Torres: Praia Grande recebe 2027 com espetáculo de luzes à beira-mar, segundo o turismo oficial; bloqueios até as 8h e ponte pênsil reabre às 7h",
 slug_t+"-v11.mp3",
 "Atualização do Réveillon de Torres, sexta-feira, primeiro de janeiro de dois mil e vinte e sete, às seis horas. "
 "Segundo o perfil oficial de turismo do município, Torres recebeu o ano novo com festa e espetáculo de luzes à beira-mar da Praia Grande, com fogos sem estampido à meia-noite e Os Paralamas do Sucesso depois da meia-noite. "
 "Os bloqueios de trânsito na orla e no Centro valem até as oito horas de hoje, e a ponte pênsil entre Torres e Passo de Torres reabre às sete. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 cards("🎆 Réveillon em Torres — a virada para 2027",[
  ("✨ Espetáculo de luzes",["Praia Grande cheia na virada","Segundo o turismo oficial de Torres"]),
  ("🎸 Como foi",["Fogos sem estampido à meia-noite","Os Paralamas do Sucesso às 00h15"]),
  ("🚧 Hoje de manhã",["Bloqueios da orla até as 8h","Ponte pênsil Torres–Passo reabre às 7h"])],cor="#7c2d12"),
 {"titulo":"Turismo oficial de Torres — cidade recebe 2027 com festa e espetáculo de luzes à beira-mar da Praia Grande, 01/01/2027","slug_curto":"REVEILLON2026-14"})

(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"alpha1",dados[0]["slug"],"bomdia2",dados[1]["slug"])
fonte("GAIVOTA2026-18","Gaiva TV — virada de 2026 para 2027 com multidão na Terceira Avenida, em Balneário Gaivota, 01/01/2027",
 "https://www.instagram.com/reel/Dho7SyOjQEH/",slug_g)
fonte("ARROIOREVEILLON2026-04","Prefeitura de Balneário Arroio do Silva — município recebe 2027 com festa na praça central e na orla mesmo com chuva, 01/01/2027",
 "https://www.instagram.com/p/DhpIHz1HYPF/",slug_a)
fonte("REVEILLON2026-14","Turismo oficial de Torres — cidade recebe 2027 com festa e espetáculo de luzes à beira-mar da Praia Grande, 01/01/2027",
 "https://www.instagram.com/reel/Dho3wJiRdwK/",slug_t)

ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for s in [slug_b,slug_g,slug_a,slug_t]:
    nome=next(e["audio"] for e in dados if e["slug"]==s)
    ha[s]={"seconds":dur(BASE/"audios"/nome),"src":f"/audios/{nome}"}
    print("home-audio",s,ha[s])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# ---------- horóscopo sem áudio ----------
amanha=json.loads((BASE/"horoscopo-amanha.json").read_text(encoding="utf-8"))
assert amanha["data"]=="2027-01-01",amanha["data"]
(BASE/"horoscopo.json").write_text(json.dumps(amanha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
r=subprocess.run(["python3","scripts/buscar-horoscopo.py","--data","2027-01-02","--out","horoscopo-amanha.json"],
                 cwd=BASE,capture_output=True,text=True,timeout=300)
print("buscar-horoscopo 02/01",r.stdout[-300:],r.stderr[-300:]); assert r.returncode==0
r=subprocess.run(["python3","scripts/gerar-horoscopo-html.py","--json","horoscopo.json","--amanha","horoscopo-amanha.json","--index","horoscopo.html"],
                 cwd=BASE,capture_output=True,text=True,timeout=300)
print("gerar-horoscopo-html",r.stdout[-300:],r.stderr[-300:]); assert r.returncode==0
hp=BASE/"horoscopo.html"; h=hp.read_text(encoding="utf-8")
if "pl-horoscopo-sem-audio" not in h:
    h=h.replace("</head>",'<style id="pl-horoscopo-sem-audio">.horo-audio-slot,.horo-audio{display:none!important}</style></head>',1)
hp.write_text(h,encoding="utf-8")
assert "01/01/2027" in h and "Madame Astra" in h
print("horoscopo ok",len(h))

# ---------- sitemaps ----------
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug_b}.html"
if u not in sm:
    sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-01</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2027-01-01T06:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art_b['titulo'])}</news:title>\n"
 f"      <news:keywords>{art_b['cidade']}, {art_b['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>"); assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
for s in (slug_g,slug_a,slug_t):
    sm=re.sub(r'('+re.escape(s)+r'\.html</loc>\s*<lastmod>)[^<]*(</lastmod>)',r'\g<1>2027-01-01\g<2>',sm)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
print("OK edicao 06h 01/01/2027")
