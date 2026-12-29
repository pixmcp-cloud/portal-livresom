#!/usr/bin/env python3
"""Edição 06h 29/12/2026 — Bom Dia AMESC, Torres (952) nova, atualizações
tempo (949), festa Gaivota (951), Araranguá vendaval (953), horóscopo sem áudio.
950/954/955/956 segurados. Sem revarrer: só coletor 05:21 itens 949-956."""
import html as H, importlib.util, json, re, subprocess, shutil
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
    assert voz.split(":")[-1].split("_")[0] in x.stdout or voz in x.stdout,x.stdout[:300]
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
assert len(dados)==610 and dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc",len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)

# ---------- capas ----------
# Bom Dia: família premium, faixa inferior nova com data grande
im=Image.open(BASE/"images/bom-dia-amesc-2026-12-28.webp").convert("RGB")
d=ImageDraw.Draw(im); d.rectangle([0,688,1200,800],fill=(4,18,38)); d.rectangle([0,688,1200,693],fill=(255,190,30))
fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",52)
fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",30)
t1="TERÇA  •  29/12/2026  •  06:00"; t2="Temporal de manhã e à tarde/noite e Gaivota em festa hoje"
for t,f,y,c in [(t1,fb,700,(255,210,63)),(t2,fs,758,(255,255,255))]:
    w=d.textlength(t,font=f); d.text(((1200-w)/2,y),t,font=f,fill=c)
capa_b="bom-dia-amesc-2026-12-29.webp"; og_b="bom-dia-amesc-2026-12-29-og.jpg"
im.save(BASE/"images"/capa_b,quality=82)
im.crop((0,85,1200,715)).save(BASE/"images"/og_b,quality=88)
print(capa_b,(BASE/"images"/capa_b).stat().st_size,og_b,(BASE/"images"/og_b).stat().st_size)
# Torres ilustrativa foto-realista
slug_t="torres-brigada-militar-apreende-29-milhoes-tirzepatida-posto-fiscal"
capa_t="torres-apreensao-tirzepatida-posto-fiscal-20261229-limpo.webp"; og_t=capa_t.replace(".webp","-og-limpo.jpg")
im=Image.open("/tmp/ed06-20261229/media-generation-foto-jornal-stica-realista-16-0-ee976164-b1e7-4fd5-9c12-21ca2ca09085.webp").convert("RGB").resize((1200,675))
timbra(im).save(BASE/"images"/capa_t,quality=80)
Image.open(BASE/"images"/capa_t).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og_t,quality=88)
print(capa_t,(BASE/"images"/capa_t).stat().st_size,og_t,(BASE/"images"/og_t).stat().st_size)

# ---------- Bom Dia ----------
slug_b="bom-dia-amesc-2026-12-29"
corpo_b=[
 "⏳ Validade deste serviço: terça-feira, 29/12/2026. A previsão da Defesa Civil de Santa Catarina nº 363/2026, das 5h de hoje, vale para hoje e os próximos dias; a festa dos 31 anos de Balneário Gaivota é hoje às 19h30, na Terceira Avenida. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta terça-feira, 29 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
 "Tempo: segundo a Defesa Civil de Santa Catarina, na previsão nº 363/2026 elaborada às 5h de hoje, a terça-feira é de tempo instável em todo o estado, com chuva a qualquer momento e temporais mais intensos no início da manhã e entre a tarde e a noite. O risco é moderado a pontualmente alto para alagamentos, queda de galhos e árvores, danos na rede elétrica e destelhamentos, com máxima em torno de 30°C. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
 "Na quarta-feira (30), ainda segundo a Defesa Civil, o calor aperta no Litoral Sul, com rajadas de vento de 50 a 70 quilômetros por hora e máxima se aproximando de 38°C. Na quinta-feira (31), uma frente fria traz chuva e temporais, cessando até a metade da noite, com máximas de até 30°C — é o panorama da virada do ano para quem vai passar o Réveillon na praia.",
 "Agenda de hoje em Balneário Gaivota: o município completa 31 anos e a festa de aniversário é hoje, às 19h30, na Terceira Avenida, com o bolo de 31 metros e show de GDO e DJ Cardoso, gratuito, segundo a Prefeitura. Hoje é feriado municipal: Prefeitura, unidades de saúde da família, transporte de pacientes e farmácias municipais fechados, com a SHE atendendo das 8h às 17h e emergência pelo 192. Como há risco de temporal à tarde e à noite, o Portal LivreSom volta a conferir a manutenção da festa no fim da tarde.",
 "Também hoje: Balneário Arroio do Silva comemora 31 anos com show nacional da banda Ira! na Praça Central, e Santa Rosa do Sul apresenta a prestação de contas de 2026 às 16h, no auditório da Prefeitura, com entrega de R$ 10 milhões em ordens de serviço. As duas matérias completas estão no Portal LivreSom.",
 "Manchetes da madrugada: em Torres, a Brigada Militar apreendeu cerca de R$ 29 milhões em tirzepatida no Posto Fiscal, a maior apreensão do produto já registrada no Rio Grande do Sul, segundo a corporação — a matéria completa sai nesta edição. Em Araranguá, a Defesa Civil municipal atualizou o balanço do vendaval de sábado (26) para oito casas destelhadas, com moradores que ficaram até 40 horas sem luz.",
 "Horóscopo: as previsões de Madame Astra para esta terça-feira, com os 12 signos, já estão na página do horóscopo do Portal LivreSom, junto com as de amanhã, quarta-feira (30).",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina e das prefeituras de Balneário Gaivota, Balneário Arroio do Silva e Santa Rosa do Sul. Narração: repórter do Portal LivreSom."]
art_b={"slug":slug_b,"data":"2026-12-29","hora":"06:00","imagem":capa_b,"img_w":1200,"img_h":800,
 "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+2,
 "label":"Serviço · Sombrio · 29/12, 06:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug_b+".mp3",
 "titulo":"Bom dia, AMESC: terça (29) com temporais de manhã e à tarde/noite em Sombrio e Balneário Gaivota e festa dos 31 anos da Gaivota — 29/12",
 "subtitulo":"Defesa Civil prevê tempo instável e risco moderado a pontualmente alto hoje, calor perto de 38°C na quarta (30) e frente fria na virada; Gaivota faz 31 anos com bolo de 31 metros às 19h30 na Terceira Avenida",
 "resumo":"Terça (29) em Sombrio e Balneário Gaivota: temporais de manhã e à tarde/noite, máxima em torno de 30°C, festa dos 31 anos da Gaivota às 19h30, Ira! no Arroio do Silva e horóscopo de Madame Astra",
 "cidade":"Sombrio","cidade_key":"sombrio","cidades_keys":["sombrio","gaivota"],
 "categoria":"Serviço","categoria_key":"servico",
 "imagem_credito":"Arte do programa Bom dia AMESC — Portal LivreSom",
 "img_alt":"Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de terça-feira, 29 de dezembro de 2026, às 6h",
 "fonte_nome":"Defesa Civil de Santa Catarina e prefeituras de Balneário Gaivota, Balneário Arroio do Silva e Santa Rosa do Sul",
 "fontes":[{"titulo":"Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 363/2026, 29/12/2026 às 5h","slug_curto":"TEMPO2026-38"},
           {"titulo":"Prefeitura de Balneário Gaivota — 31 anos hoje: festa às 19h30 na Terceira Avenida, bolo de 31 metros e GDO & DJ Cardoso, 28/12/2026","slug_curto":"GAIVOTA2026-10"}],
 "corpo":corpo_b}
audio(art_b["audio"],
 "Bom dia, AMESC. Terça-feira, vinte e nove de dezembro de dois mil e vinte e seis, serviço da manhã do Portal LivreSom, com prioridade para Sombrio e Balneário Gaivota. "
 "Tempo: segundo a Defesa Civil de Santa Catarina, na previsão número trezentos e sessenta e três, das cinco horas de hoje, a terça-feira é de tempo instável, com chuva a qualquer momento e temporais mais intensos no início da manhã e entre a tarde e a noite. O risco é moderado a pontualmente alto para alagamentos, queda de galhos e árvores, danos na rede elétrica e destelhamentos, com máxima em torno de trinta graus. Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Na quarta-feira, o calor aperta no Litoral Sul, com rajadas de cinquenta a setenta quilômetros por hora e máxima se aproximando de trinta e oito graus. Na quinta-feira, uma frente fria traz chuva e temporais, cessando até a metade da noite, com máximas de até trinta graus. "
 "Agenda de hoje: Balneário Gaivota completa trinta e um anos, com festa às dezenove horas e trinta minutos na Terceira Avenida, bolo de trinta e um metros e show de G D O e D J Cardoso, gratuito. Hoje é feriado municipal na Gaivota, com a SHE atendendo das oito às dezessete horas e emergência pelo cento e noventa e dois. Balneário Arroio do Silva também faz trinta e um anos, com show da banda Ira na Praça Central. E Santa Rosa do Sul apresenta a prestação de contas de dois mil e vinte e seis às dezesseis horas, na Prefeitura. "
 "Manchetes da madrugada: em Torres, a Brigada Militar apreendeu cerca de vinte e nove milhões de reais em tirzepatida no Posto Fiscal, a maior apreensão do produto no Rio Grande do Sul, segundo a corporação. Em Araranguá, o balanço do vendaval de sábado foi atualizado para oito casas destelhadas. "
 "As previsões de Madame Astra para hoje, com os doze signos, já estão na página do horóscopo do Portal LivreSom. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",VOZ)
bloco_b=cards("🌅 Bom dia, AMESC — terça-feira, 29/12/2026, às 06:00",[
 ("⛈️ Tempo hoje",["Temporais de manhã e à tarde/noite, máxima ~30°C","Risco moderado a pontualmente alto (Defesa Civil nº 363/2026, 5h)"]),
 ("🌡️ Quarta (30) e virada",["Quarta: rajadas de 50 a 70 km/h e máxima perto de 38°C","Quinta (31): frente fria, chuva cessando até metade da noite"]),
 ("🎂 Gaivota, 31 anos",["Hoje, 19h30, Terceira Avenida, gratuito","Bolo de 31 metros e show GDO & DJ Cardoso"]),
 ("🏥 Feriado na Gaivota",["SHE das 8h às 17h, emergência 192","Prefeitura e unidades de saúde fechadas hoje"]),
 ("🎸 Arroio do Silva, 31 anos",["Show nacional da banda Ira! hoje","Praça Central — matéria completa no Portal"]),
 ("📋 Santa Rosa do Sul",["Prestação de contas 2026 hoje, às 16h","Auditório da Prefeitura, R$ 10 milhões em ordens de serviço"]),
 ("🚔 Torres",["Brigada Militar apreende ~R$ 29 milhões em tirzepatida","Maior apreensão do RS, segundo a corporação"]),
 ("🔮 Horóscopo",["Madame Astra: os 12 signos de hoje e de amanhã","Na página do horóscopo do Portal LivreSom"])])

# ---------- Torres nova ----------
corpo_t=[
 "A Brigada Militar apreendeu cerca de R$ 29 milhões em medicamentos para emagrecer no Posto Fiscal de Torres, no Litoral Norte gaúcho, na manhã de domingo (27). Segundo a Brigada Militar, é a maior apreensão de tirzepatida já registrada no Rio Grande do Sul.",
 "Ao todo, segundo a corporação, foram apreendidas cerca de 66 mil ampolas de tirzepatida e 550 canetas injetáveis. Os produtos são de origem paraguaia e não possuem autorização para comercialização no Brasil. A tirzepatida é um dos princípios ativos presentes nas chamadas canetas emagrecedoras, utilizadas no tratamento do diabetes tipo 2 e da obesidade.",
 "A ação ocorreu quando policiais militares do Grupamento de Apoio à Fiscalização Fazendária, o GAFF, abordaram um caminhão conduzido por um homem de 43 anos, segundo a Brigada Militar. Durante a fiscalização, os medicamentos foram localizados no compartimento de carga do veículo.",
 "Além dos medicamentos, segundo a corporação, foram apreendidas 20 scooters elétricas, diversos móveis, um telefone celular e um notebook. O condutor foi preso e o material apreendido foi encaminhado à Polícia Federal para os procedimentos legais. O homem é suspeito e tem direito à presunção de inocência até decisão definitiva da Justiça.",
 "Alerta ao morador: medicamento sem autorização de comercialização no Brasil não deve ser comprado nem utilizado, pois não há garantia de origem, conservação e segurança do produto.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Brigada Militar do Rio Grande do Sul. Narração: repórter do Portal LivreSom."]
art_t={"slug":slug_t,"data":"2026-12-29","hora":"06:00","imagem":capa_t,"img_w":1200,"img_h":675,
 "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Segurança · Torres · 29/12, 06:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug_t+".mp3",
 "titulo":"Torres: Brigada Militar apreende R$ 29 milhões em tirzepatida no Posto Fiscal, maior apreensão do RS",
 "subtitulo":"Cerca de 66 mil ampolas e 550 canetas injetáveis de origem paraguaia, sem autorização no Brasil, estavam em caminhão abordado pelo GAFF na manhã de domingo (27); condutor de 43 anos foi preso",
 "resumo":"Brigada Militar apreende no Posto Fiscal de Torres cerca de 66 mil ampolas de tirzepatida e 550 canetas, avaliadas em cerca de R$ 29 milhões; condutor de 43 anos foi preso e o material foi à Polícia Federal",
 "cidade":"Torres","cidade_key":"torres","cidades_keys":["torres"],
 "categoria":"Segurança","categoria_key":"seguranca",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Mesa de apreensão com caixas de medicamentos e canetas injetáveis, caminhão baú aberto e scooters elétricas em posto fiscal de rodovia",
 "fonte_nome":"Brigada Militar do Rio Grande do Sul, 28/12/2026",
 "fontes":[{"titulo":"Brigada Militar do Rio Grande do Sul — apreensão de aproximadamente R$ 29 milhões em medicamentos para emagrecer em Torres, 28/12/2026","slug_curto":"TORRES2026-10"}],
 "corpo":corpo_t}
audio(art_t["audio"],
 "Torres: Brigada Militar apreende vinte e nove milhões de reais em tirzepatida no Posto Fiscal, maior apreensão do Rio Grande do Sul. "
 "A apreensão foi na manhã de domingo, dia vinte e sete, no Posto Fiscal de Torres, no Litoral Norte gaúcho. Segundo a Brigada Militar, é a maior apreensão de tirzepatida já registrada no estado. "
 "Ao todo, foram apreendidas cerca de sessenta e seis mil ampolas de tirzepatida e quinhentas e cinquenta canetas injetáveis. Os produtos são de origem paraguaia e não possuem autorização para comercialização no Brasil. "
 "Policiais do Grupamento de Apoio à Fiscalização Fazendária abordaram um caminhão conduzido por um homem de quarenta e três anos e localizaram os medicamentos no compartimento de carga. Também foram apreendidas vinte scooters elétricas, móveis, um celular e um notebook. O condutor foi preso e o material foi encaminhado à Polícia Federal. "
 "Alerta ao morador: medicamento sem autorização de comercialização no Brasil não deve ser comprado nem utilizado. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Brigada Militar do Rio Grande do Sul. Narração: repórter do Portal LivreSom.",VOZ)
bloco_t=cards("🚔 Apreensão no Posto Fiscal de Torres — manhã de domingo (27)",[
 ("💉 ~66 mil ampolas",["550 canetas injetáveis de tirzepatida","Origem paraguaia, sem autorização no Brasil"]),
 ("💰 ~R$ 29 milhões",["Maior apreensão de tirzepatida do RS","Segundo a Brigada Militar"]),
 ("🚛 Caminhão abordado",["GAFF localizou os medicamentos na carga","Condutor de 43 anos foi preso"]),
 ("🛴 Também apreendidos",["20 scooters elétricas e móveis","Celular e notebook; material à Polícia Federal"])],cor="#7c2d12")

for art in (art_b,art_t): assert art["slug"] not in {d["slug"] for d in dados}
dados.insert(1,art_b); dados.insert(2,art_t)
for art,bloco,og in [(art_b,bloco_b,og_b),(art_t,bloco_t,og_t)]:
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
def atualizar(slug,paras,label,audio_nome,voz,audio_texto,bloco,fonte_nova=None,old_audio=None):
    d=next(e for e in dados if e["slug"]==slug)
    if not d["corpo"][0].startswith(paras[0][:40]): d["corpo"]=paras+d["corpo"]
    d["label"]=label; d["audio"]=audio_nome
    if fonte_nova and not any(f.get("slug_curto")==fonte_nova["slug_curto"] for f in d["fontes"]):
        d["fontes"].append(fonte_nova)
    audio(audio_nome,audio_texto,voz)
    p=BASE/"noticias"/f"{slug}.html"; h=p.read_text(encoding="utf-8")
    h=re.sub(r'content="/audios/[^"]+\.mp3"',f'content="/audios/{audio_nome}"',h,count=1)
    h=re.sub(r'("dateModified": ")[^"]+(")',r'\g<1>2026-12-29T06:00:00-03:00\g<2>',h)
    if paras[0][:40] not in h:
        marca='<div class="artigo-corpo">'; assert marca in h
        h=h.replace(marca,marca+"\n        "+bloco+"".join(f"<p>{t}</p>\n        " for t in paras),1)
    if fonte_nova and fonte_nova["slug_curto"] not in h:
        li=(f'<li><span class="pl-fonte-titulo">{H.escape(fonte_nova["titulo"])}</span><br>'
            f'<a href="https://fonte.livresom.com/{fonte_nova["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_nova["slug_curto"]}</a></li>')
        assert "</ul></section>" in h
        h=h.replace("</ul></section>",li+"</ul></section>",1)
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2"):
        assert marca not in h,marca
    assert h.count('name="portal:audio"')==1
    p.write_text(h,encoding="utf-8"); print("atualizado",slug,len(h))

slug_c="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
atualizar(slug_c,[
 "Atualização — 29/12/2026 hr06:00: a Defesa Civil de Santa Catarina, na previsão nº 363/2026 elaborada às 5h desta terça-feira (29), prevê tempo instável em todo o estado, com chuva a qualquer momento e temporais mais intensos no início da manhã e entre a tarde e a noite. O risco é moderado a pontualmente alto para alagamentos, queda de galhos e árvores, danos na rede elétrica e destelhamentos, com máxima em torno de 30°C nesta terça-feira.",
 "Na quarta-feira (30), segundo a previsão nº 363/2026 da Defesa Civil, as rajadas de vento chegam a 50 a 70 quilômetros por hora e a máxima se aproxima de 38°C no Litoral Sul — valor atualizado em relação aos cerca de 39°C citados nas previsões anteriores desta matéria. Na quinta-feira (31), uma frente fria traz chuva e temporais, cessando até a metade da noite, com máximas de até 30°C na virada do ano.",
 "Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193. O histórico desta matéria, com as previsões anteriores, segue abaixo."],
 "Clima · Sombrio · 28/12, 12:00 · atualizado às 06:00 de 29/12",slug_c+"-v6.mp3",VOZ_CLIMA,
 "Atualização do Portal LivreSom sobre o tempo em Sombrio e Balneário Gaivota, terça-feira, vinte e nove de dezembro, às seis horas. "
 "A Defesa Civil de Santa Catarina, na previsão número trezentos e sessenta e três, das cinco horas de hoje, prevê tempo instável, com chuva a qualquer momento e temporais mais intensos no início da manhã e entre a tarde e a noite. O risco é moderado a pontualmente alto para alagamentos, queda de galhos e árvores, danos na rede elétrica e destelhamentos, com máxima em torno de trinta graus. "
 "Na quarta-feira, as rajadas chegam a cinquenta a setenta quilômetros por hora e a máxima se aproxima de trinta e oito graus no Litoral Sul. Na quinta-feira, uma frente fria traz chuva e temporais, cessando até a metade da noite, com máximas de até trinta graus na virada do ano. "
 "Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom.",
 cards("⛈️ Previsão nº 363/2026 da Defesa Civil — terça-feira (29), 5h",[
  ("🌧️ Hoje (29)",["Temporais de manhã e à tarde/noite","Máxima em torno de 30°C, risco moderado a pontualmente alto"]),
  ("🌡️ Quarta (30)",["Rajadas de 50 a 70 km/h","Máxima se aproximando de 38°C no Litoral Sul"]),
  ("🎆 Quinta (31)",["Frente fria com chuva e temporais","Cessando até a metade da noite, máxima de 30°C"]),
  ("📞 Emergência",["Defesa Civil: 199","Corpo de Bombeiros: 193"])],cor="#9a3412"),
 fonte_nova={"titulo":"Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 363/2026, 29/12/2026 às 5h","slug_curto":"TEMPO2026-38"})

slug_f="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"
atualizar(slug_f,[
 "Atualização — 29/12/2026 hr06:00: é hoje. Balneário Gaivota completa 31 anos nesta terça-feira (29) e a festa de aniversário começa às 19h30, na Terceira Avenida, com o bolo de 31 metros e show de GDO e DJ Cardoso, gratuito, segundo a Prefeitura. Divulgações anteriores citavam a Avenida Beira-Mar e apenas a banda GDO; a programação oficial mais recente confirma a Terceira Avenida e GDO e DJ Cardoso.",
 "A Defesa Civil de Santa Catarina prevê risco de temporal entre a tarde e a noite desta terça-feira. O Portal LivreSom volta a conferir no fim da tarde, por volta das 18h, se a festa está mantida no horário e no local anunciados. Hoje é feriado municipal: Prefeitura, unidades de saúde da família, transporte de pacientes e farmácias municipais fechados, com a SHE atendendo das 8h às 17h e emergência pelo 192."],
 "Cidades · Balneário Gaivota · 28/12, 06:00 · atualizado às 06:00 de 29/12",slug_f+"-v3.mp3",VOZ,
 "Atualização do Portal LivreSom: é hoje o aniversário de trinta e um anos de Balneário Gaivota, terça-feira, vinte e nove de dezembro. "
 "A festa começa às dezenove horas e trinta minutos, na Terceira Avenida, com o bolo de trinta e um metros e show de G D O e D J Cardoso, gratuito, segundo a Prefeitura. "
 "A Defesa Civil prevê risco de temporal entre a tarde e a noite. O Portal LivreSom volta a conferir no fim da tarde, por volta das dezoito horas, se a festa está mantida no horário e no local anunciados. "
 "Hoje é feriado municipal: a SHE atende das oito às dezessete horas e a emergência é pelo cento e noventa e dois. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
 cards("🎂 É hoje: Balneário Gaivota, 31 anos — terça-feira (29)",[
  ("🕢 19h30, Terceira Avenida",["Bolo de 31 metros","Show GDO & DJ Cardoso, gratuito"]),
  ("⛈️ Atenção ao tempo",["Risco de temporal à tarde/noite","Nova conferência por volta das 18h"]),
  ("🏥 Feriado municipal",["SHE das 8h às 17h","Emergência: 192"])],cor="#9a3412"),
 fonte_nova={"titulo":"Prefeitura de Balneário Gaivota — 31 anos hoje: festa às 19h30 na Terceira Avenida, bolo de 31 metros e GDO & DJ Cardoso, 28/12/2026","slug_curto":"GAIVOTA2026-10"})

slug_v="ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil"
atualizar(slug_v,[
 "Atualização — 29/12/2026 hr06:00: a Defesa Civil municipal de Araranguá atualizou o balanço do vendaval de sábado (26), com rajadas de 87 quilômetros por hora, para oito residências destelhadas — eram seis no balanço inicial desta matéria — e três quedas de árvores, uma delas atingindo uma casa. As ocorrências foram principalmente na Sanga da Areia e no Jardim das Avenidas, e houve moradores que ficaram até 40 horas sem energia elétrica.",
 "No estado, segundo a Defesa Civil de Santa Catarina, foram registradas ocorrências em 14 municípios e 6.096 habitações afetadas desde o Natal, em balanço até a manhã de segunda-feira (28), com 44 pessoas desalojadas. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193."],
 "🌬️ Araranguá · 26/12, 20:05 · atualizado 29/12, 06:00",slug_v+"-v5.mp3",VOZ_CLIMA,
 "Atualização do Portal LivreSom sobre o vendaval de sábado em Araranguá, terça-feira, vinte e nove de dezembro, às seis horas. "
 "A Defesa Civil municipal atualizou o balanço para oito residências destelhadas, eram seis no balanço inicial, e três quedas de árvores, uma delas atingindo uma casa. As ocorrências foram principalmente na Sanga da Areia e no Jardim das Avenidas, e houve moradores que ficaram até quarenta horas sem energia elétrica. "
 "No estado, segundo a Defesa Civil de Santa Catarina, foram registradas ocorrências em quatorze municípios e seis mil e noventa e seis habitações afetadas desde o Natal, com quarenta e quatro pessoas desalojadas. "
 "Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 cards("🌬️ Vendaval de sábado (26) em Araranguá — balanço atualizado",[
  ("🏠 8 casas destelhadas",["Balanço inicial era de 6","Sanga da Areia e Jardim das Avenidas"]),
  ("🌳 3 árvores caídas",["Uma atingiu uma casa","Rajadas de 87 km/h no sábado"]),
  ("💡 Até 40 horas sem luz",["Moradores afetados no município","Emergência: Defesa Civil 199, Bombeiros 193"]),
  ("🗺️ No estado",["14 municípios com ocorrências desde o Natal","6.096 habitações afetadas e 44 desalojados"] )],cor="#9a3412"),
 fonte_nova={"titulo":"Defesa Civil municipal de Araranguá — balanço atualizado do vendaval de sábado (26): oito casas destelhadas, 28/12/2026","slug_curto":"VENTO2026-22"})

(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"alpha1",dados[0]["slug"],"bomdia2",dados[1]["slug"])
fonte("TEMPO2026-38","Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 363/2026, 29/12/2026 às 5h",
 "https://defesacivil.sc.gov.br/previsao-para-os-proximos-5-dias-29-12-3/",slug_b)
fonte("GAIVOTA2026-10","Prefeitura de Balneário Gaivota — 31 anos hoje: festa às 19h30 na Terceira Avenida, bolo de 31 metros e GDO & DJ Cardoso, 28/12/2026",
 "https://www.instagram.com/p/DhgbCPeBe5Q/",slug_f)
fonte("TORRES2026-10","Brigada Militar do Rio Grande do Sul — apreensão de aproximadamente R$ 29 milhões em medicamentos para emagrecer em Torres, 28/12/2026",
 "https://www.bm.rs.gov.br/brigada-militar-de-torres-apreende-r-5-milhoes-em-medicamentos-para-emagrecer",slug_t)
fonte("VENTO2026-22","Defesa Civil municipal de Araranguá — balanço atualizado do vendaval de sábado (26): oito casas destelhadas, 28/12/2026",
 "https://acontecesc.com.br/temporais-afetam-8-cidades-de-sc-e-otacilio-costa-decreta-emergencia-apos-vendaval/",slug_v)

ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for s in [slug_b,slug_t,slug_c,slug_f,slug_v]:
    nome=next(e["audio"] for e in dados if e["slug"]==s)
    ha[s]={"seconds":dur(BASE/"audios"/nome),"src":f"/audios/{nome}"}
    print("home-audio",s,ha[s])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# ---------- horóscopo sem áudio ----------
amanha=json.loads((BASE/"horoscopo-amanha.json").read_text(encoding="utf-8"))
assert amanha["data"]=="2026-12-29",amanha["data"]
(BASE/"horoscopo.json").write_text(json.dumps(amanha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
r=subprocess.run(["python3","scripts/buscar-horoscopo.py","--data","2026-12-30","--out","horoscopo-amanha.json"],
                 cwd=BASE,capture_output=True,text=True,timeout=300)
print("buscar-horoscopo 30/12",r.stdout[-300:],r.stderr[-300:]); assert r.returncode==0
r=subprocess.run(["python3","scripts/gerar-horoscopo-html.py","--json","horoscopo.json","--amanha","horoscopo-amanha.json","--index","horoscopo.html"],
                 cwd=BASE,capture_output=True,text=True,timeout=300)
print("gerar-horoscopo-html",r.stdout[-300:],r.stderr[-300:]); assert r.returncode==0
hp=BASE/"horoscopo.html"; h=hp.read_text(encoding="utf-8")
# decisão 28/12: sem áudios/botão Ouvir — oculta slot/botões sem alterar script protegido
if "pl-horoscopo-sem-audio" not in h:
    h=h.replace("</head>",'<style id="pl-horoscopo-sem-audio">.horo-audio-slot,.horo-audio{display:none!important}</style></head>',1)
hp.write_text(h,encoding="utf-8")
assert "29/12/2026" in h and "Madame Astra" in h
print("horoscopo ok",len(h))

# ---------- sitemaps ----------
agora=datetime(2026,12,29,6,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art in (art_b,art_t):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-29T06:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx=sn.find("  <url>"); assert idx>0
    if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
for s in (slug_c,slug_f,slug_v):
    sm=re.sub(r'('+re.escape(s)+r'\.html</loc>\s*<lastmod>)[^<]*(</lastmod>)',r'\g<1>2026-12-29\g<2>',sm)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
