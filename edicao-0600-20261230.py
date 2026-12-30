#!/usr/bin/env python3
"""Edição 06h 30/12/2026 — Bom Dia AMESC, itens 1000/1001/1007 novos,
atualizações 1002/1004/1005/1006 mesma URL, horóscopo sem áudio.
1003 já atualizado às 00:08. Sem revarrer: só coletor 23:21 + 05:21."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w,h=im.size;lw=int(w*0.30);lh=int(logo.height*lw/logo.width)
    lg=logo.resize((lw,lh));pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150))
    d=ImageDraw.Draw(pill);d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150))
    im.paste(pill,(16,16),pill);im.paste(lg,(30,26),lg);return im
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
    return round(float(out.stdout.strip()),3)
VOZ="avocado_v2:vdc_5723_pt_br_2324b424"; VOZ_CLIMA="avocado_v2:vdc_5723"
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
print("catalogo antes",len(dados))
ordem_max=max(d.get("ordem",0) for d in dados)

# ---------- capas ----------
im=Image.open(BASE/"images/bom-dia-amesc-2026-12-29.webp").convert("RGB")
d=ImageDraw.Draw(im); d.rectangle([0,688,1200,800],fill=(4,18,38)); d.rectangle([0,688,1200,693],fill=(255,190,30))
fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",52)
fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",30)
t1="QUARTA  •  30/12/2026  •  06:00"; t2="Calor perto de 38°C, temporais à tarde e Sombrio faz 73 anos"
for t,f,y,c in [(t1,fb,700,(255,210,63)),(t2,fs,758,(255,255,255))]:
    w=d.textlength(t,font=f); d.text(((1200-w)/2,y),t,font=f,fill=c)
capa_b="bom-dia-amesc-2026-12-30.webp"; og_b="bom-dia-amesc-2026-12-30-og.jpg"
im.save(BASE/"images"/capa_b,quality=82)
im.crop((0,85,1200,715)).save(BASE/"images"/og_b,quality=88)
print(capa_b,(BASE/"images"/capa_b).stat().st_size)

def capa_nova(src,nome,crop=None):
    im=Image.open(src).convert("RGB")
    if crop: im=im.crop(crop)
    im=im.resize((1200,675))
    timbra(im).save(BASE/"images"/nome,quality=80)
    og=nome.replace(".webp","-og-limpo.jpg")
    Image.open(BASE/"images"/nome).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
    print(nome,(BASE/"images"/nome).stat().st_size,og)
    return nome,og
capa_a,og_a=capa_nova("/tmp/ed06-20261230/media-generation-foto-jornal-stica-realista-16-0-c53f2e7f-3313-44b3-a4bc-d3a75002d911.webp",
  "sombrio-pm-arma-calibre-22-sao-jose-20261230-limpo.webp",crop=(0,80,1150,727))
capa_f,og_f=capa_nova("/tmp/ed06-20261230/media-generation-foto-jornal-stica-realista-16-0-ca1d8b2e-4562-4aca-a15c-6d12975e445c.webp",
  "sombrio-pm-mercadorias-furtadas-recuperadas-20261230-limpo.webp")
capa_m,og_m=capa_nova("/tmp/ed06-20261230/media-generation-foto-jornal-stica-realista-16-0-4d56c24a-70c7-4721-ad3f-be1040cd91b3.webp",
  "morro-grande-colisao-sc-447-20261230-limpo.webp")

def art_base(slug,ordem,capa,titulo,sub,resumo,cidade,ckey,cks,cat,catk,label,alt,fonte_nome,fontes,corpo):
    return {"slug":slug,"data":"2026-12-30","hora":"06:00","imagem":capa,"img_w":1200,"img_h":675 if capa!=capa_b else 800,
     "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem,
     "label":label,"data_cat":"","data_city":"",
     "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
     "audio":slug+".mp3","titulo":titulo,"subtitulo":sub,"resumo":resumo,
     "cidade":cidade,"cidade_key":ckey,"cidades_keys":cks,"categoria":cat,"categoria_key":catk,
     "imagem_credito":"Imagem ilustrativa" if capa!=capa_b else "Arte do programa Bom dia AMESC — Portal LivreSom",
     "img_alt":alt,"fonte_nome":fonte_nome,"fontes":fontes,"corpo":corpo}

# ---------- Bom Dia ----------
slug_b="bom-dia-amesc-2026-12-30"
corpo_b=[
 "⏳ Validade deste serviço: quarta-feira, 30/12/2026. A previsão da Defesa Civil de Santa Catarina nº 364/2026, das 5h de hoje, vale para hoje e os próximos dias, incluindo a virada do ano. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta quarta-feira, 30 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
 "Tempo: segundo a Defesa Civil de Santa Catarina, na previsão nº 364/2026 elaborada às 5h de hoje pelo meteorologista Eduardo Cho-Luck, a quarta-feira tem vento norte moderado com rajadas de 50 a 70 quilômetros por hora e máxima se aproximando de 38°C no Litoral Sul. O calor, combinado à umidade, provoca temporais isolados a partir da tarde, e à noite a instabilidade aumenta com a chegada da frente fria às áreas de divisa com o Rio Grande do Sul. O risco é moderado a pontualmente alto para alagamentos e enxurradas pontuais, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
 "Na quinta-feira (31), ainda segundo a Defesa Civil, a frente fria avança por Santa Catarina com chuva e temporais em todas as regiões, atingindo a divisa com o Rio Grande do Sul já na madrugada. A princípio, a chuva cessa até a metade da noite, o Litoral segue com muitas nuvens e as máximas não passam de 30°C — é o panorama da virada do ano para quem vai passar o Réveillon na praia em Balneário Gaivota, Passo de Torres e Torres.",
 "Praia: o relatório nº 5 de balneabilidade do Instituto do Meio Ambiente de Santa Catarina, o IMA, datado de terça-feira (29) com coletas de segunda-feira (28), mantém Balneário Gaivota com seis dos sete pontos próprios para banho. O único impróprio é o Ponto 02, em frente à Rua Espírito Santo, lado esquerdo do córrego. Com os temporais previstos para hoje, vale a recomendação do IMA de evitar banho de mar nas 24 a 48 horas após chuva intensa, principalmente perto de saídas de canais e galerias. A lista completa dos pontos está na matéria de balneabilidade do Portal LivreSom.",
 "Agenda de hoje: Sombrio completa 73 anos de emancipação nesta quarta-feira (30) — a história do município está na matéria especial do Portal LivreSom. Em Balneário Gaivota, a programação de verão segue hoje com a escolha da Garota Verão e show da Banda Plano B, segundo o calendário oficial da Prefeitura; o horário exato a organização confirma ao longo do dia, e o Portal LivreSom atualiza a matéria da agenda. Em Araranguá, a CDL realiza hoje, às 16h, o sorteio da campanha Natal Premiado, com transmissão ao vivo.",
 "Manchetes da noite de terça-feira: em Sombrio, a Polícia Militar apreendeu uma arma de fogo calibre .22 durante rondas na São José e conduziu os envolvidos à Delegacia; também em Sombrio, em ação integrada com a Brigada Militar do Rio Grande do Sul, a PM recuperou mercadorias furtadas de um comércio e conduziu quatro suspeitos. As duas matérias completas saem nesta edição. E Balneário Gaivota e Balneário Arroio do Silva fecharam os 31 anos com festa na noite de terça-feira: na Gaivota, o bolo de 31 metros, produzido pelo Serviço de Convivência e Fortalecimento de Vínculos, foi distribuído ao público na Terceira Avenida.",
 "Horóscopo: as previsões de Madame Astra para esta quarta-feira, com os 12 signos, já estão na página do horóscopo do Portal LivreSom, junto com as de amanhã, quinta-feira (31).",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do IMA e da Polícia Militar. Narração: repórter do Portal LivreSom."]
art_b=art_base(slug_b,ordem_max+4,capa_b,
 "Bom dia, AMESC: quarta (30) com calor perto de 38°C e temporais à tarde em Sombrio e Balneário Gaivota — 30/12",
 "Defesa Civil prevê rajadas de 50 a 70 km/h, temporais isolados a partir da tarde e frente fria à noite; Sombrio faz 73 anos, Gaivota tem Garota Verão e Plano B e a balneabilidade mantém 6 de 7 pontos próprios",
 "Quarta (30) em Sombrio e Balneário Gaivota: calor perto de 38°C, temporais à tarde, Sombrio 73 anos, Garota Verão na Gaivota, sorteio da CDL de Araranguá às 16h e horóscopo de Madame Astra",
 "Sombrio","sombrio",["sombrio","gaivota"],"Serviço","servico","Serviço · Sombrio · 30/12, 06:00",
 "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de quarta-feira, 30 de dezembro de 2026, às 6h",
 "Defesa Civil de Santa Catarina, IMA e Polícia Militar",
 [{"titulo":"Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 364/2026, 30/12/2026 às 5h","slug_curto":"TEMPO2026-42"},
  {"titulo":"IMA/SC — relatório nº 5 de balneabilidade, 29/12/2026 (coletas de 28/12/2026)","slug_curto":"BALNEABILIDADE2026-01"}],corpo_b)
audio(art_b["audio"],
 "Bom dia, AMESC. Quarta-feira, trinta de dezembro de dois mil e vinte e seis, serviço da manhã do Portal LivreSom, com prioridade para Sombrio e Balneário Gaivota. "
 "Tempo: segundo a Defesa Civil de Santa Catarina, na previsão número trezentos e sessenta e quatro, das cinco horas de hoje, a quarta-feira tem vento norte com rajadas de cinquenta a setenta quilômetros por hora e máxima se aproximando de trinta e oito graus no Litoral Sul. Temporais isolados a partir da tarde, e à noite a instabilidade aumenta com a chegada da frente fria. O risco é moderado a pontualmente alto para alagamentos, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos. Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Na quinta-feira, a frente fria avança com chuva e temporais, cessando até a metade da noite, com máximas de até trinta graus na virada do ano. "
 "Praia: o relatório número cinco de balneabilidade do IMA mantém Balneário Gaivota com seis dos sete pontos próprios para banho. O único impróprio é o Ponto zero dois, em frente à Rua Espírito Santo. "
 "Agenda de hoje: Sombrio completa setenta e três anos de emancipação. Em Balneário Gaivota, a programação de verão segue com a escolha da Garota Verão e show da Banda Plano B. Em Araranguá, a CDL realiza o sorteio do Natal Premiado às dezesseis horas, com transmissão ao vivo. "
 "Manchetes da noite de terça-feira: em Sombrio, a Polícia Militar apreendeu uma arma calibre ponto vinte e dois na São José e, em ação integrada com a Brigada Militar do Rio Grande do Sul, recuperou mercadorias furtadas de um comércio, conduzindo quatro suspeitos. "
 "As previsões de Madame Astra para hoje, com os doze signos, já estão na página do horóscopo do Portal LivreSom. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",VOZ)
bloco_b=cards("🌅 Bom dia, AMESC — quarta-feira, 30/12/2026, às 06:00",[
 ("🌡️ Calor hoje",["Máxima perto de 38°C no Litoral Sul","Rajadas de 50 a 70 km/h (Defesa Civil nº 364/2026, 5h)"]),
 ("⛈️ Temporais à tarde",["Isolados a partir da tarde; frente fria à noite","Risco moderado a pontualmente alto"]),
 ("🎆 Quinta (31), virada",["Frente fria com chuva e temporais","Cessando até a metade da noite, máxima de 30°C"]),
 ("🏖️ Balneabilidade Gaivota",["6 de 7 pontos próprios (IMA, relatório nº 5)","Impróprio: Ponto 02, Rua Espírito Santo"]),
 ("🎂 Sombrio, 73 anos",["Aniversário de emancipação hoje","História do município na matéria especial"]),
 ("👑 Gaivota hoje",["Garota Verão e Banda Plano B","Horário confirmado ao longo do dia"]),
 ("🎁 Araranguá, 16h",["Sorteio Natal Premiado da CDL","Transmissão ao vivo"]),
 ("🔮 Horóscopo",["Madame Astra: os 12 signos de hoje e de amanhã","Na página do horóscopo do Portal LivreSom"])])

# ---------- 1000 Sombrio arma ----------
slug_a="sombrio-pm-apreende-arma-calibre-22-sao-jose-envolvidos-delegacia"
corpo_a=[
 "A Polícia Militar apreendeu uma arma de fogo calibre .22 durante rondas no bairro São José, em Sombrio, na noite de terça-feira (29). Segundo o perfil oficial da PM de Sombrio, os envolvidos foram conduzidos à Delegacia de Polícia Civil junto com o armamento apreendido.",
 "A corporação divulgou a ocorrência na noite de terça-feira e não informou o número de envolvidos nem as circunstâncias da abordagem. Os conduzidos têm direito à presunção de inocência até decisão definitiva da Justiça.",
 "O Portal LivreSom acompanha o desfecho na Delegacia de Polícia Civil e atualiza esta matéria quando houver novas informações oficiais.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar de Sombrio. Narração: repórter do Portal LivreSom."]
art_a=art_base(slug_a,ordem_max+3,capa_a,
 "Sombrio: PM apreende arma calibre .22 na São José e conduz envolvidos à Delegacia",
 "Apreensão foi durante rondas na noite de terça-feira (29), segundo a Polícia Militar de Sombrio; envolvidos e armamento foram levados à Delegacia de Polícia Civil",
 "PM apreende arma de fogo calibre .22 durante rondas na São José, em Sombrio, na noite de terça-feira (29); envolvidos foram conduzidos à Delegacia com o armamento",
 "Sombrio","sombrio",["sombrio"],"Segurança","seguranca","Segurança · Sombrio · 30/12, 06:00",
 "Revólver apreendido sobre mesa de delegacia à noite, com viatura da Polícia Militar ao fundo",
 "Polícia Militar de Sombrio, 29/12/2026",
 [{"titulo":"Polícia Militar de Sombrio — apreensão de arma calibre .22 na São José, 29/12/2026","slug_curto":"SOMBRIO2026-07"}],corpo_a)
audio(art_a["audio"],
 "Sombrio: Polícia Militar apreende arma calibre ponto vinte e dois na São José e conduz envolvidos à Delegacia. "
 "A apreensão foi durante rondas no bairro São José, na noite de terça-feira, dia vinte e nove. Segundo o perfil oficial da Polícia Militar de Sombrio, os envolvidos foram conduzidos à Delegacia de Polícia Civil junto com o armamento apreendido. "
 "A corporação não informou o número de envolvidos nem as circunstâncias da abordagem. Os conduzidos têm direito à presunção de inocência. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Polícia Militar de Sombrio. Narração: repórter do Portal LivreSom.",VOZ)
bloco_a=cards("🚔 Apreensão na São José, em Sombrio — noite de terça-feira (29)",[
 ("🔫 Arma calibre .22",["Apreendida durante rondas da PM","No bairro São José, em Sombrio"]),
 ("🏛️ Conduzidos à Delegacia",["Envolvidos levados com o armamento","À Delegacia de Polícia Civil"])],cor="#7c2d12")

# ---------- 1001 Sombrio furto ----------
slug_f="sombrio-pm-brigada-militar-recuperam-mercadorias-furtadas-quatro-suspeitos"
corpo_f=[
 "A Polícia Militar recuperou mercadorias furtadas de um estabelecimento comercial de Sombrio e conduziu quatro suspeitos, em ação integrada com a Brigada Militar do Rio Grande do Sul, na tarde de terça-feira (29). Segundo a PM de Sombrio, os quatro foram conduzidos às respectivas Delegacias de Polícia Civil.",
 "A corporação divulgou a ocorrência na noite de terça-feira e não informou qual é o comércio atingido, o tipo e o valor das mercadorias recuperadas nem onde os suspeitos foram localizados. Os conduzidos são suspeitos e têm direito à presunção de inocência até decisão definitiva da Justiça.",
 "O Portal LivreSom acompanha o desfecho nas delegacias e atualiza esta matéria quando houver novas informações oficiais.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar de Sombrio. Narração: repórter do Portal LivreSom."]
art_f=art_base(slug_f,ordem_max+2,capa_f,
 "Sombrio: PM e Brigada Militar recuperam mercadorias furtadas de comércio e conduzem quatro suspeitos",
 "Ação integrada com a Brigada Militar do Rio Grande do Sul foi na tarde de terça-feira (29), segundo a PM de Sombrio; os quatro foram levados às Delegacias de Polícia Civil",
 "PM de Sombrio e Brigada Militar do RS recuperam mercadorias furtadas de comércio e conduzem quatro suspeitos na tarde de terça-feira (29)",
 "Sombrio","sombrio",["sombrio"],"Segurança","seguranca","Segurança · Sombrio · 30/12, 06:00",
 "Mercadorias recuperadas em caixas e sacolas dentro de delegacia, com policiais militares ao fundo",
 "Polícia Militar de Sombrio, 29/12/2026",
 [{"titulo":"Polícia Militar de Sombrio — mercadorias furtadas recuperadas e quatro suspeitos conduzidos, 29/12/2026","slug_curto":"SOMBRIO2026-08"}],corpo_f)
audio(art_f["audio"],
 "Sombrio: Polícia Militar e Brigada Militar recuperam mercadorias furtadas de comércio e conduzem quatro suspeitos. "
 "A ação integrada com a Brigada Militar do Rio Grande do Sul foi na tarde de terça-feira, dia vinte e nove, depois de um furto em um estabelecimento comercial de Sombrio. Segundo a Polícia Militar, as mercadorias foram recuperadas e os quatro suspeitos foram conduzidos às respectivas Delegacias de Polícia Civil. "
 "A corporação não informou qual é o comércio, nem o tipo e o valor das mercadorias. Os conduzidos são suspeitos e têm direito à presunção de inocência. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Polícia Militar de Sombrio. Narração: repórter do Portal LivreSom.",VOZ)
bloco_f=cards("🚔 Furto em comércio de Sombrio — tarde de terça-feira (29)",[
 ("📦 Mercadorias recuperadas",["Furtadas de estabelecimento comercial","Ação integrada PM e Brigada Militar do RS"]),
 ("👥 Quatro suspeitos",["Conduzidos às Delegacias de Polícia Civil","Presunção de inocência garantida"])],cor="#7c2d12")

# ---------- 1007 Morro Grande ----------
slug_m="morro-grande-colisao-carro-caminhao-sc-447-motorista-gravemente-ferido"
corpo_m=[
 "Um motorista ficou gravemente ferido em uma colisão transversal entre um Fiat Punto e um caminhão na tarde de terça-feira (29), por volta das 16h30, no km 36,5 da SC-447, nas proximidades do acesso ao bairro Morro Chato, em Morro Grande. O condutor do carro foi socorrido pelo Serviço Aeropolicial, o SAER, e encaminhado ao Hospital São José, em Criciúma.",
 "De acordo com a Polícia Militar Rodoviária, a PMRv, nos levantamentos iniciais o automóvel teria acessado a rodovia a partir de uma via secundária, cortando a frente do caminhão, em condições de chuva e pista molhada. O condutor do caminhão, de 24 anos, fez teste do bafômetro com resultado negativo, e a PMRv informou que o motorista do automóvel estava com a Carteira Nacional de Habilitação vencida há mais de 30 dias.",
 "Não havia interdição vigente da SC-447 localizada na manhã desta quarta-feira (30). O estado de saúde atualizado do motorista não foi divulgado. Com chuva prevista para esta quarta-feira, a recomendação é redobrar a atenção nos acessos secundários das rodovias da região.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar Rodoviária. Narração: repórter do Portal LivreSom."]
art_m=art_base(slug_m,ordem_max+1,capa_m,
 "Morro Grande: motorista fica gravemente ferido em colisão entre carro e caminhão na SC-447",
 "Colisão transversal foi por volta das 16h30 de terça-feira (29), no km 36,5, perto do acesso ao Morro Chato, com chuva e pista molhada; motorista foi levado pelo SAER ao Hospital São José, em Criciúma",
 "Colisão entre Fiat Punto e caminhão na SC-447, em Morro Grande, deixa motorista gravemente ferido; ele foi levado pelo SAER ao Hospital São José, em Criciúma",
 "Morro Grande","morro-grande",["morro-grande"],"Trânsito","transito","Trânsito · Morro Grande · 30/12, 06:00",
 "Carro danificado na lateral de rodovia estadual em tarde de chuva, com caminhão baú e cones de sinalização",
 "Polícia Militar Rodoviária (PMRv), 29/12/2026",
 [{"titulo":"Revista Única, com dados da PMRv — idoso gravemente ferido em colisão na SC-447, Morro Grande, 29/12/2026","slug_curto":"MORRO2026-01"}],corpo_m)
audio(art_m["audio"],
 "Morro Grande: motorista fica gravemente ferido em colisão entre carro e caminhão na SC quatrocentos e quarenta e sete. "
 "A colisão transversal entre um Fiat Punto e um caminhão foi na tarde de terça-feira, dia vinte e nove, por volta das dezesseis horas e trinta minutos, no quilômetro trinta e seis vírgula cinco da rodovia, perto do acesso ao bairro Morro Chato. O condutor do carro foi socorrido pelo Serviço Aeropolicial e encaminhado ao Hospital São José, em Criciúma. "
 "Segundo a Polícia Militar Rodoviária, o automóvel teria acessado a rodovia a partir de uma via secundária, cortando a frente do caminhão, com chuva e pista molhada. O condutor do caminhão, de vinte e quatro anos, fez bafômetro com resultado negativo. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Polícia Militar Rodoviária. Narração: repórter do Portal LivreSom.",VOZ)
bloco_m=cards("🚗 Colisão na SC-447, em Morro Grande — terça-feira (29), 16h30",[
 ("📍 Km 36,5",["Perto do acesso ao bairro Morro Chato","Chuva e pista molhada"]),
 ("🚁 Socorro pelo SAER",["Motorista levado ao Hospital São José","Em Criciúma, gravemente ferido"]),
 ("🚛 Caminhão",["Condutor de 24 anos","Bafômetro negativo, segundo a PMRv"])],cor="#7c2d12")

novos=[(art_b,bloco_b,og_b),(art_a,bloco_a,og_a),(art_f,bloco_f,og_f),(art_m,bloco_m,og_m)]
for art,_,_ in novos: assert art["slug"] not in {d["slug"] for d in dados}
for i,(art,_,_) in enumerate(novos): dados.insert(1+i,art)
for art,bloco,og in novos:
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+art["corpo"][0][:40]; assert ancora in pagina,ancora
    pagina=pagina.replace(ancora,bloco+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{og}")
    pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))

# ---------- atualizações mesma URL ----------
def atualizar(slug,paras,label,audio_nome,voz,audio_texto,bloco,fonte_nova=None):
    d=next(e for e in dados if e["slug"]==slug)
    if not d["corpo"][0].startswith(paras[0][:40]): d["corpo"]=paras+d["corpo"]
    d["label"]=label; d["audio"]=audio_nome
    if fonte_nova and not any(f.get("slug_curto")==fonte_nova["slug_curto"] for f in d.get("fontes",[])):
        d.setdefault("fontes",[]).append(fonte_nova)
    audio(audio_nome,audio_texto,voz)
    p=BASE/"noticias"/f"{slug}.html"; h=p.read_text(encoding="utf-8")
    h=re.sub(r'content="/audios/[^"]+\.mp3"',f'content="/audios/{audio_nome}"',h,count=1)
    h=re.sub(r'("dateModified": ")[^"]+(")',r'\g<1>2026-12-30T06:00:00-03:00\g<2>',h)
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
            assert "</article>" in h or "artigo-corpo" in h
            h=h.replace("</article>",sec+"</article>",1) if "</article>" in h else h
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2"):
        assert marca not in h,marca
    assert h.count('name="portal:audio"')==1
    p.write_text(h,encoding="utf-8"); print("atualizado",slug,len(h))

slug_c="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
atualizar(slug_c,[
 "Atualização — 30/12/2026 hr06:00: a Defesa Civil de Santa Catarina, na previsão nº 364/2026 elaborada às 5h desta quarta-feira (30) pelo meteorologista Eduardo Cho-Luck, mantém o calor no Litoral Sul, com máxima se aproximando de 38°C e vento norte moderado com rajadas de 50 a 70 quilômetros por hora. O valor de hoje, perto de 38°C, atualiza os cerca de 39°C citados nas previsões anteriores desta matéria.",
 "O calor, combinado à umidade, provoca temporais isolados a partir da tarde desta quarta-feira, e à noite a instabilidade aumenta com a chegada da frente fria às áreas de divisa com o Rio Grande do Sul. O risco é moderado a pontualmente alto para alagamentos e enxurradas pontuais, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos.",
 "Na quinta-feira (31), segundo a previsão nº 364/2026, a frente fria avança por Santa Catarina com chuva e temporais em todas as regiões, atingindo a divisa com o Rio Grande do Sul já na madrugada e as demais regiões ao longo da manhã e da tarde. A princípio, a chuva cessa até a metade da noite, o Litoral segue com muitas nuvens, o risco é moderado e as máximas não passam de 30°C — panorama direto para o Réveillon de Balneário Gaivota, Passo de Torres e Torres. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193. O histórico desta matéria, com as previsões anteriores, segue abaixo."],
 "Clima · Sombrio · 28/12, 12:00 · atualizado às 06:00 de 30/12",slug_c+"-v10.mp3",VOZ_CLIMA,
 "Atualização do Portal LivreSom sobre o tempo em Sombrio e Balneário Gaivota, quarta-feira, trinta de dezembro, às seis horas. "
 "A Defesa Civil de Santa Catarina, na previsão número trezentos e sessenta e quatro, das cinco horas de hoje, mantém o calor no Litoral Sul, com máxima se aproximando de trinta e oito graus e rajadas de cinquenta a setenta quilômetros por hora. Temporais isolados a partir da tarde, e à noite a instabilidade aumenta com a chegada da frente fria. O risco é moderado a pontualmente alto para alagamentos, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos. "
 "Na quinta-feira, a frente fria avança com chuva e temporais, cessando até a metade da noite, com máximas de até trinta graus na virada do ano. "
 "Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom.",
 cards("🌡️ Previsão nº 364/2026 da Defesa Civil — quarta-feira (30), 5h",[
  ("🌡️ Hoje (30)",["Máxima perto de 38°C no Litoral Sul","Rajadas de 50 a 70 km/h"]),
  ("⛈️ Tarde e noite",["Temporais isolados a partir da tarde","Frente fria chega à noite na divisa com o RS"]),
  ("🎆 Quinta (31)",["Chuva e temporais, cessando até metade da noite","Máximas de até 30°C"]),
  ("📞 Emergência",["Defesa Civil: 199","Corpo de Bombeiros: 193"])],cor="#9a3412"),
 fonte_nova={"titulo":"Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 364/2026, 30/12/2026 às 5h","slug_curto":"TEMPO2026-42"})

slug_g="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"
atualizar(slug_g,[
 "Atualização — 30/12/2026 hr06:00: Balneário Gaivota fechou os 31 anos com festa na noite de terça-feira (29), na Terceira Avenida. O bolo de 31 metros foi produzido pelo Serviço de Convivência e Fortalecimento de Vínculos, o SCFV, da Assistência Social, levou quase três dias para ficar pronto e foi distribuído ao público durante a festa, segundo a Gaiva TV.",
 "O prefeito Kekinha desceu do trio elétrico, conversou com moradores e visitantes e agradeceu à equipe do município. Mesmo com a chuva da noite, o público permaneceu na festa, que teve Banda GDO e DJ Cardoso. O histórico da programação, com as divulgações anteriores, segue abaixo."],
 "Cidades · Balneário Gaivota · 28/12, 06:00 · atualizado às 06:00 de 30/12",slug_g+"-v8.mp3",VOZ,
 "Atualização do Portal LivreSom sobre os trinta e um anos de Balneário Gaivota, quarta-feira, trinta de dezembro, às seis horas. "
 "A festa foi na noite de terça-feira, na Terceira Avenida. O bolo de trinta e um metros foi produzido pelo Serviço de Convivência e Fortalecimento de Vínculos, da Assistência Social, levou quase três dias para ficar pronto e foi distribuído ao público, segundo a Gaiva TV. "
 "O prefeito Kekinha desceu do trio elétrico, conversou com moradores e visitantes e agradeceu à equipe do município. Mesmo com a chuva, o público permaneceu na festa, com Banda G D O e D J Cardoso. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 cards("🎂 Balneário Gaivota, 31 anos — desfecho da festa de terça-feira (29)",[
  ("🍰 Bolo de 31 metros",["Produzido pelo SCFV, da Assistência Social","Quase três dias de preparo, distribuído ao público"]),
  ("📍 Terceira Avenida",["Festa na noite de terça-feira (29)","Banda GDO e DJ Cardoso, público mesmo com chuva"])],cor="#9a3412"),
 fonte_nova={"titulo":"Gaiva TV — bolo de 31 metros do SCFV distribuído na festa dos 31 anos de Balneário Gaivota, 29/12/2026","slug_curto":"GAIVOTA2026-14"})

slug_bal="balneabilidade-ima-relatorio-4-gaivota-6-de-7-pontos-proprios-22-dezembro"
atualizar(slug_bal,[
 "Atualização — 30/12/2026 hr06:00: o relatório nº 5 de balneabilidade do Instituto do Meio Ambiente de Santa Catarina, o IMA, datado de terça-feira (29) com amostragens de segunda-feira (28) em 267 pontos, mantém Balneário Gaivota com seis dos sete pontos próprios para banho. O único impróprio segue sendo o Ponto 02, em frente à Rua Espírito Santo, lado esquerdo do córrego — o mesmo ponto impróprio do relatório nº 4.",
 "Nos municípios vizinhos, segundo o relatório nº 5 do IMA: em Araranguá, o único ponto, no Morro dos Conventos em frente à Rua do Badejo, está impróprio; em Balneário Arroio do Silva, estão impróprios os Pontos 01, na Rua Apolônio Ireno Cardoso, e 05, na Rua Domingos Campos, e próprios os Pontos 02, 03, 04 e 17; em Passo de Torres, a praia, no Ponto 01 da Rua Blumenau, está própria, e o Braço Morto do Rio Mampituba, Ponto 02 do monitoramento complementar, está impróprio. No estado, são 191 pontos próprios e 72 impróprios, de 263 pontos do programa.",
 "Com os temporais previstos para esta quarta-feira (30), vale a recomendação do IMA de evitar banho de mar nas 24 a 48 horas após chuva intensa, principalmente perto de saídas de canais e galerias. O histórico desta matéria, com o relatório anterior, segue abaixo."],
 "Serviço · Balneário Gaivota · 22/12, 17:00 · atualizado às 06:00 de 30/12",slug_bal+"-v2.mp3",VOZ,
 "Atualização do Portal LivreSom sobre a balneabilidade em Balneário Gaivota, quarta-feira, trinta de dezembro, às seis horas. "
 "O relatório número cinco do IMA, datado de terça-feira com coletas de segunda-feira, mantém Balneário Gaivota com seis dos sete pontos próprios para banho. O único impróprio segue sendo o Ponto zero dois, em frente à Rua Espírito Santo. "
 "Em Araranguá, o ponto do Morro dos Conventos está impróprio. No Arroio do Silva, estão impróprios os Pontos zero um e zero cinco. Em Passo de Torres, a praia está própria. "
 "Com os temporais previstos para hoje, o IMA recomenda evitar banho de mar nas vinte e quatro a quarenta e oito horas após chuva intensa. "
 "Por Máikon Cristian, Portal LivreSom, com informações do IMA. Narração: repórter do Portal LivreSom.",
 cards("🏖️ Balneabilidade — relatório nº 5 do IMA (coletas de 28/12)",[
  ("✅ Gaivota: 6 de 7 próprios",["Impróprio: Ponto 02, Rua Espírito Santo","Mesmo ponto do relatório nº 4"]),
  ("⚠️ Araranguá e Arroio",["Morro dos Conventos impróprio","Arroio: Pontos 01 e 05 impróprios"]),
  ("✅ Passo de Torres",["Praia própria (Rua Blumenau)","Braço Morto do Mampituba impróprio"]),
  ("🌧️ Após chuva intensa",["Evitar banho por 24 a 48 horas","Recomendação do IMA"])],cor="#0369a1"),
 fonte_nova={"titulo":"IMA/SC — relatório nº 5 de balneabilidade, 29/12/2026 (coletas de 28/12/2026)","slug_curto":"BALNEABILIDADE2026-01"})

slug_s="santa-rosa-do-sul-prestacao-contas-2026-ordens-servico-10-milhoes-terca-29-dezembro"
atualizar(slug_s,[
 "Atualização — 30/12/2026 hr06:00: a Administração Municipal de Santa Rosa do Sul realizou na tarde de terça-feira (29) a prestação de contas de 2026, com apresentação das secretarias e departamentos. Segundo o prefeito, em entrevista ao jornalista Romildo Black, do 2linhas.com, foram mais de R$ 40 milhões investidos em 2026, totalizando R$ 130 milhões desde 2021, além de aproximadamente 60 quilômetros de pavimentação nos últimos seis anos.",
 "Na ocasião, segundo o prefeito, foram anunciados R$ 10 milhões em novas obras, com previsão de início a partir de 5 de janeiro de 2027, entre elas a primeira etapa do programa Estrada Boa Rural, nas comunidades de Vila Bitencourt, Lageado e Peroba, a pavimentação do Parque Industrial e a construção de cinco pavilhões industriais. O prefeito também citou o crescimento do orçamento municipal, de R$ 31 milhões para previsão de R$ 90 milhões, e lembrou que em 4 de janeiro Santa Rosa do Sul comemora 38 anos de emancipação. O histórico desta matéria segue abaixo."],
 "Cidade · Santa Rosa do Sul · 28/12, 21:29 · atualizado às 06:00 de 30/12",slug_s+"-v2.mp3",VOZ,
 "Atualização do Portal LivreSom sobre Santa Rosa do Sul, quarta-feira, trinta de dezembro, às seis horas. "
 "A Administração Municipal realizou na tarde de terça-feira a prestação de contas de dois mil e vinte e seis. Segundo o prefeito, foram mais de quarenta milhões de reais investidos no ano, totalizando cento e trinta milhões desde dois mil e vinte e um. "
 "Também segundo o prefeito, foram anunciados dez milhões de reais em novas obras a partir de cinco de janeiro, entre elas a primeira etapa do Estrada Boa Rural, a pavimentação do Parque Industrial e cinco pavilhões industriais. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 cards("📋 Santa Rosa do Sul — prestação de contas de 2026 (terça, 29)",[
  ("💰 Mais de R$ 40 milhões",["Investidos em 2026, segundo o prefeito","R$ 130 milhões desde 2021"]),
  ("🏗️ R$ 10 milhões em obras",["A partir de 5 de janeiro de 2027","Estrada Boa Rural e Parque Industrial"])],cor="#9a3412"),
 fonte_nova={"titulo":"2linhas.com — prestação de contas de 2026 de Santa Rosa do Sul, entrevista do prefeito, 29/12/2026","slug_curto":"SANTAROSA2026-03"})

(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"alpha1",dados[0]["slug"],"bomdia2",dados[1]["slug"])
fonte("TEMPO2026-42","Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 364/2026, 30/12/2026 às 5h",
 "https://defesacivil.sc.gov.br/previsao-para-os-proximos-5-dias-30-12-3/",slug_b)
fonte("BALNEABILIDADE2026-01","IMA/SC — relatório nº 5 de balneabilidade, 29/12/2026 (coletas de 28/12/2026)",
 "https://balneabilidade.ima.sc.gov.br/relatorio/pdf",slug_bal)
fonte("SOMBRIO2026-07","Polícia Militar de Sombrio — apreensão de arma calibre .22 na São José, 29/12/2026",
 "https://www.instagram.com/stories/pmscsombrio/4063227287518495071",slug_a)
fonte("SOMBRIO2026-08","Polícia Militar de Sombrio — mercadorias furtadas recuperadas e quatro suspeitos conduzidos, 29/12/2026",
 "https://www.instagram.com/stories/pmscsombrio/4063230001140736464",slug_f)
fonte("MORRO2026-01","Revista Única, com dados da PMRv — colisão na SC-447 em Morro Grande, 29/12/2026",
 "https://lerunica.com.br/regiao-sul/idoso-fica-gravemente-ferido-em-colisao-entre-carro-e-caminhao-em-morro-grande-18276",slug_m)
fonte("GAIVOTA2026-14","Gaiva TV — bolo de 31 metros do SCFV na festa dos 31 anos de Balneário Gaivota, 29/12/2026",
 "https://www.instagram.com/reel/Dhjen48TVuq/",slug_g)
fonte("SANTAROSA2026-03","2linhas.com — prestação de contas de 2026 de Santa Rosa do Sul, 29/12/2026",
 "https://www.instagram.com/reel/Dhj6iN4NUcC/",slug_s)

ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for s in [slug_b,slug_a,slug_f,slug_m,slug_c,slug_g,slug_bal,slug_s]:
    nome=next(e["audio"] for e in dados if e["slug"]==s)
    ha[s]={"seconds":dur(BASE/"audios"/nome),"src":f"/audios/{nome}"}
    print("home-audio",s,ha[s])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# ---------- horóscopo sem áudio ----------
amanha=json.loads((BASE/"horoscopo-amanha.json").read_text(encoding="utf-8"))
assert amanha["data"]=="2026-12-30",amanha["data"]
(BASE/"horoscopo.json").write_text(json.dumps(amanha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
r=subprocess.run(["python3","scripts/buscar-horoscopo.py","--data","2026-12-31","--out","horoscopo-amanha.json"],
                 cwd=BASE,capture_output=True,text=True,timeout=300)
print("buscar-horoscopo 31/12",r.stdout[-300:],r.stderr[-300:]); assert r.returncode==0
r=subprocess.run(["python3","scripts/gerar-horoscopo-html.py","--json","horoscopo.json","--amanha","horoscopo-amanha.json","--index","horoscopo.html"],
                 cwd=BASE,capture_output=True,text=True,timeout=300)
print("gerar-horoscopo-html",r.stdout[-300:],r.stderr[-300:]); assert r.returncode==0
hp=BASE/"horoscopo.html"; h=hp.read_text(encoding="utf-8")
if "pl-horoscopo-sem-audio" not in h:
    h=h.replace("</head>",'<style id="pl-horoscopo-sem-audio">.horo-audio-slot,.horo-audio{display:none!important}</style></head>',1)
hp.write_text(h,encoding="utf-8")
assert "30/12/2026" in h and "Madame Astra" in h
print("horoscopo ok",len(h))

# ---------- sitemaps ----------
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art,_,_ in novos:
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-30T06:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx=sn.find("  <url>"); assert idx>0
    if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
for s in (slug_c,slug_g,slug_bal,slug_s):
    sm=re.sub(r'('+re.escape(s)+r'\.html</loc>\s*<lastmod>)[^<]*(</lastmod>)',r'\g<1>2026-12-30\g<2>',sm)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
