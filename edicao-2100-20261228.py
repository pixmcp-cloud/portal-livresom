#!/usr/bin/env python3
"""Edição 21h 28/12/2026 — itens 939 (Gaivota 31 anos, nova), 940 (Araranguá PM, nova)
e 941 (INMET laranja terça 29, atualização mesma URL do tempo). Item 942 segurado."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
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
assert len(dados)==607 and dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max=max(d.get("ordem",0) for d in dados)

# ---------- 939 Gaivota 31 anos ----------
slug_g="balneario-gaivota-31-anos-balanco-2026-150-km-obras-120-cameras"
capa_g="balneario-gaivota-beira-mar-passarelas-balanco-2026-20261228-limpo.webp"
og_g=capa_g.replace(".webp","-og-limpo.jpg")
im=Image.open("/tmp/ed21/gaivota-prefeitura.png").convert("RGB")  # foto oficial Prefeitura (banner do site)
im=im.crop((620,0,620+1067,600)).resize((1200,675))
timbra(im).save(BASE/"images"/capa_g,quality=82)
Image.open(BASE/"images"/capa_g).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og_g,quality=88)
print(capa_g,(BASE/"images"/capa_g).stat().st_size,og_g,(BASE/"images"/og_g).stat().st_size)
corpo_g=[
 "Balneário Gaivota completa 31 anos de emancipação nesta terça-feira (29), e a Prefeitura divulgou nesta segunda-feira (28) um balanço de 2026 com os principais números da gestão. Segundo o balanço divulgado pela Prefeitura, o município, emancipado em 1995 e instalado em 1997, tem cerca de 20 mil moradores e chega a receber cerca de 150 mil pessoas no verão. Os números abaixo são os apresentados pela administração municipal no balanço oficial.",
 "Na infraestrutura, segundo o balanço divulgado pela Prefeitura, foram mais de 150 quilômetros de intervenções em pavimentação e drenagem, com obras citadas como as ruas Jorge Floriano Borges e Almiro Manoel de Souza, a Caminhos do Mar (Interpraias), a Beira-Mar Sul, a drenagem da Janaína, o Barramares Sul e lajotas na Palmeira, na Lagoinha, na Rua Nova e na Lagoa de Fora, com recursos próprios e emendas parlamentares.",
 "O balanço também destaca as 47 passarelas de acesso à orla e o título de Cidade das Passarelas, concedido pela Lei Estadual 19.578, além de 120 câmeras de videomonitoramento. Na segurança da praia, segundo a Prefeitura, o novo Posto de Guarda-Vidas Central, na Avenida Beira-Mar, tem 160 metros quadrados, custou R$ 464.889,96 e foi entregue ao Corpo de Bombeiros em dezembro.",
 "No planejamento e no meio ambiente, o balanço cita o Plano Diretor Participativo, o Termo de Ajustamento de Conduta (TAC) de Lagoinhas, com mais de R$ 13 milhões previstos até 2037, e o TAC da Praia Ouro Verde, firmado com o Ministério Público de Santa Catarina (MPSC). Na educação, a creche de Areias Claras, de cerca de R$ 3,22 milhões com recursos do Fundo Nacional de Desenvolvimento da Educação (FNDE), segue em andamento, segundo a Prefeitura.",
 "Na saúde e na assistência, o balanço divulgado pela Prefeitura cita a SHE Unidade Central, o programa Família Acolhedora, a Capela Mortuária e o Bem-Estar Animal, com 1.100 castrações realizadas. A programação de aniversário dos 31 anos, nesta terça-feira (29), já foi publicada pelo Portal LivreSom.",
 "Por Maikon Cristian — Portal LivreSom, com informações do balanço divulgado pela Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]
art_g={"slug":slug_g,"data":"2026-12-28","hora":"21:00","imagem":capa_g,"img_w":1200,"img_h":675,
 "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+2,
 "label":"Cidade · Balneário Gaivota · 28/12, 21:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug_g+".mp3",
 "titulo":"Balneário Gaivota faz 31 anos: Prefeitura divulga balanço de 2026 com 150 km de obras e 120 câmeras",
 "subtitulo":"Segundo o balanço divulgado pela Prefeitura, município emancipado em 1995 registra mais de 150 km de pavimentação e drenagem, 47 passarelas, posto de guarda-vidas de R$ 464.889,96 e 1.100 castrações",
 "resumo":"Balneário Gaivota completa 31 anos nesta terça (29): segundo o balanço divulgado pela Prefeitura, são mais de 150 km de pavimentação e drenagem, 47 passarelas, 120 câmeras e 1.100 castrações em 2026",
 "cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
 "categoria":"Cidade","categoria_key":"cidade",
 "imagem_credito":"Avenida Beira-Mar e passarelas de acesso à praia em Balneário Gaivota. Foto: Prefeitura de Balneário Gaivota",
 "img_alt":"Avenida Beira-Mar de Balneário Gaivota com passarelas de madeira sobre as dunas, posto de guarda-vidas vermelho e praia movimentada ao fundo",
 "fonte_nome":"Balanço de 2026 divulgado pela Prefeitura de Balneário Gaivota, 28/12/2026",
 "fontes":[{"titulo":"Prefeitura de Balneário Gaivota — balanço de 2026 nos 31 anos do município, via Assessoria de Comunicação, 28/12/2026","slug_curto":"GAIVOTA2026-09"}],
 "corpo":corpo_g}
audio(art_g["audio"],
 "Balneário Gaivota faz trinta e um anos: Prefeitura divulga balanço de dois mil e vinte e seis com cento e cinquenta quilômetros de obras e cento e vinte câmeras. "
 "O município completa trinta e um anos de emancipação nesta terça-feira, dia vinte e nove, e a Prefeitura divulgou nesta segunda-feira o balanço do ano. Segundo o balanço divulgado pela Prefeitura, Balneário Gaivota, emancipado em mil, novecentos e noventa e cinco e instalado em mil, novecentos e noventa e sete, tem cerca de vinte mil moradores e chega a receber cerca de cento e cinquenta mil pessoas no verão. "
 "Na infraestrutura, segundo a Prefeitura, foram mais de cento e cinquenta quilômetros de intervenções em pavimentação e drenagem, com obras como as ruas Jorge Floriano Borges e Almiro Manoel de Souza, a Caminhos do Mar, a Beira-Mar Sul, a drenagem da Janaína, o Barramares Sul e lajotas na Palmeira, na Lagoinha, na Rua Nova e na Lagoa de Fora. "
 "O balanço destaca ainda as quarenta e sete passarelas de acesso à orla, o título de Cidade das Passarelas e cento e vinte câmeras de videomonitoramento. O novo Posto de Guarda-Vidas Central, na Avenida Beira-Mar, tem cento e sessenta metros quadrados, custou quatrocentos e sessenta e quatro mil, oitocentos e oitenta e nove reais e noventa e seis centavos e foi entregue ao Corpo de Bombeiros em dezembro, segundo a Prefeitura. "
 "Também são citados o Plano Diretor Participativo, o TAC de Lagoinhas, com mais de treze milhões de reais previstos até dois mil e trinta e sete, o TAC da Praia Ouro Verde, a creche de Areias Claras, de cerca de três milhões e duzentos e vinte mil reais, em andamento, e mil e cem castrações de animais. "
 "Por Máikon Cristian, Portal LivreSom, com informações do balanço divulgado pela Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",VOZ)
bloco_g=cards("🎂 Balneário Gaivota, 31 anos — balanço de 2026 da Prefeitura",[
 ("🛣️ +150 km",["Pavimentação e drenagem, segundo a Prefeitura","Jorge Floriano Borges, Almiro Manoel de Souza, Caminhos do Mar e Beira-Mar Sul"]),
 ("🌉 47 passarelas",["Título de Cidade das Passarelas","Lei Estadual 19.578"]),
 ("📹 120 câmeras",["Videomonitoramento no município","Posto Guarda-Vidas Central: 160 m² e R$ 464.889,96"]),
 ("🏫 Creche Areias Claras",["Cerca de R$ 3,22 milhões com o FNDE","Obra em andamento, segundo a Prefeitura"]),
 ("🌿 TAC Lagoinhas",["Mais de R$ 13 milhões previstos até 2037","TAC da Praia Ouro Verde com o MPSC"]),
 ("🐾 1.100 castrações",["Bem-Estar Animal, segundo o balanço","Família Acolhedora e Capela Mortuária também citados"])])

# ---------- 940 Araranguá PM ----------
slug_a="ararangua-pm-apreende-3-kg-drogas-revolver-oficina-mecanica"
capa_a="ararangua-pm-apreensao-oficina-mecanica-20261228-limpo.webp"
og_a=capa_a.replace(".webp","-og-limpo.jpg")
im=Image.open("/tmp/ed21/media-generation-foto-jornal-stica-realista-16-0-864741f6-57cf-4d13-9757-09e1b30c5047.webp").convert("RGB")
im=im.resize((1200,675));timbra(im).save(BASE/"images"/capa_a,quality=82)
Image.open(BASE/"images"/capa_a).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og_a,quality=88)
print(capa_a,(BASE/"images"/capa_a).stat().st_size,og_a,(BASE/"images"/og_a).stat().st_size)
corpo_a=[
 "A Polícia Militar apreendeu drogas, um revólver e munições em uma oficina mecânica de Araranguá na tarde desta segunda-feira (28). Segundo o 19º Batalhão de Polícia Militar (BPM), a guarnição averiguou uma denúncia de armazenamento de peças de motocicletas de origem ilícita no estabelecimento e contou com o apoio do cão de faro Argo, do Canil Setorial, que indicou a presença de entorpecentes no local.",
 "Nas buscas, segundo a Polícia Militar, foram apreendidos 3,32 quilos de maconha, 95 gramas de cocaína, 9,7 gramas de anfetaminas, 37 comprimidos de ecstasy, um revólver calibre .38, dez munições, três balanças e materiais utilizados para o acondicionamento de drogas.",
 "Uma mulher foi conduzida à Delegacia de Polícia Civil, juntamente com os materiais apreendidos, para os procedimentos legais cabíveis, segundo o 19º BPM. O desfecho da condução não foi divulgado até a publicação desta matéria, e a mulher não foi identificada pela Polícia Militar.",
 "Serviço — em emergência, ligue para a Polícia Militar pelo 190. Denúncias podem ser feitas pelos canais oficiais da Polícia Militar de Santa Catarina.",
 "Por Maikon Cristian — Portal LivreSom, com informações do 19º Batalhão de Polícia Militar. Narração: repórter do Portal LivreSom."]
art_a={"slug":slug_a,"data":"2026-12-28","hora":"21:00","imagem":capa_a,"img_w":1200,"img_h":675,
 "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Segurança · Araranguá · 28/12, 21:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug_a+".mp3",
 "titulo":"Araranguá: PM apreende 3,32 kg de maconha, cocaína, ecstasy e revólver .38 em oficina mecânica",
 "subtitulo":"Cão de faro Argo, do Canil Setorial do 19º BPM, indicou os entorpecentes durante averiguação de denúncia de peças de motocicletas de origem ilícita; uma mulher foi conduzida à Delegacia de Polícia Civil",
 "resumo":"PM apreende em oficina mecânica de Araranguá 3,32 kg de maconha, 95 g de cocaína, 9,7 g de anfetaminas, 37 comprimidos de ecstasy, revólver .38 e dez munições; uma mulher foi conduzida à Delegacia",
 "cidade":"Araranguá","cidade_key":"ararangua","cidades_keys":["ararangua"],
 "categoria":"Segurança","categoria_key":"seguranca",
 "imagem_credito":"Imagem ilustrativa",
 "img_alt":"Mesa de oficina mecânica com pacotes prensados, porções embaladas, balanças de precisão, revólver e munições, com cão policial ao fundo",
 "fonte_nome":"19º Batalhão de Polícia Militar, 28/12/2026",
 "fontes":[{"titulo":"Polícia Militar de Santa Catarina, 19º BPM — apreensão de drogas e arma de fogo em oficina mecânica de Araranguá, 28/12/2026","slug_curto":"ARARANGUA2026-03"}],
 "corpo":corpo_a}
audio(art_a["audio"],
 "Araranguá: Polícia Militar apreende três quilos e trezentos e vinte gramas de maconha, cocaína, ecstasy e revólver calibre trinta e oito em oficina mecânica. "
 "A apreensão foi na tarde desta segunda-feira, dia vinte e oito. Segundo o décimo nono Batalhão de Polícia Militar, a guarnição averiguou uma denúncia de armazenamento de peças de motocicletas de origem ilícita no estabelecimento e contou com o apoio do cão de faro Argo, do Canil Setorial, que indicou a presença de entorpecentes no local. "
 "Nas buscas, segundo a Polícia Militar, foram apreendidos três quilos e trezentos e vinte gramas de maconha, noventa e cinco gramas de cocaína, nove gramas e sete décimos de anfetaminas, trinta e sete comprimidos de ecstasy, um revólver calibre trinta e oito, dez munições, três balanças e materiais de acondicionamento de drogas. "
 "Uma mulher foi conduzida à Delegacia de Polícia Civil, juntamente com os materiais apreendidos, para os procedimentos legais cabíveis. O desfecho da condução não foi divulgado até a publicação desta matéria. "
 "Em emergência, ligue para a Polícia Militar pelo cento e noventa. "
 "Por Máikon Cristian, Portal LivreSom, com informações do décimo nono Batalhão de Polícia Militar. Narração: repórter do Portal LivreSom.",VOZ)
bloco_a=cards("🚔 Apreensão em oficina mecânica — Araranguá, tarde de segunda (28)",[
 ("🌿 3,32 kg de maconha",["95 g de cocaína","9,7 g de anfetaminas e 37 comprimidos de ecstasy"]),
 ("🔫 Revólver .38",["Dez munições apreendidas","Três balanças e materiais de acondicionamento"]),
 ("🐕 Cão Argo",["Canil Setorial do 19º BPM indicou os entorpecentes","Denúncia era de peças de motocicletas de origem ilícita"]),
 ("🚨 Emergência",["Polícia Militar: 190","Uma mulher foi conduzida à Delegacia de Polícia Civil"])],cor="#7c2d12")

for art,bloco,og in [(art_g,bloco_g,og_g),(art_a,bloco_a,og_a)]:
    assert art["slug"] not in {d["slug"] for d in dados}
dados.insert(1,art_g);dados.insert(2,art_a)
for art,bloco,og in [(art_g,bloco_g,og_g),(art_a,bloco_a,og_a)]:
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+art["corpo"][0][:40]
    assert ancora in pagina,ancora
    pagina=pagina.replace(ancora,bloco+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{og}")
    pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Cidade Alta"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))

# ---------- 941 clima: atualização mesma URL ----------
slug_c="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
d=next(e for e in dados if e["slug"]==slug_c)
paras_c=[
 "Atualização — 28/12/2026 hr21:00: o Instituto Nacional de Meteorologia (INMET) elevou para laranja (perigo) o alerta de tempestade desta terça-feira (29) para o Sul de Santa Catarina, incluindo Sombrio e Balneário Gaivota, e para o Oeste Catarinense. O alerta laranja vale das 0h às 23h59 de terça-feira (29). Segundo o INMET, são esperados chuva de 30 a 60 milímetros por hora ou de 50 a 100 milímetros no dia, ventos de 60 a 100 quilômetros por hora e queda de granizo, com risco de corte de energia elétrica, queda de árvores e alagamentos.",
 "Nesta segunda-feira (28) e na quarta-feira (30), a região segue em alerta amarelo (perigo potencial) de tempestade, segundo o INMET. A orientação em rajadas de vento é não se abrigar debaixo de árvores, não estacionar veículos perto de torres de transmissão e placas de propaganda e, se possível, desligar aparelhos elétricos. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
 "A previsão de calor forte para a quarta-feira (30) e o panorama da virada do ano seguem na matéria abaixo."]
if not d["corpo"][0].startswith("Atualização — 28/12/2026 hr21:00"):
    d["corpo"]=paras_c+d["corpo"]
d["label"]="Clima · Sombrio · 28/12, 12:00 · atualizado às 21:00 de 28/12"
d["audio"]=slug_c+"-v5.mp3"
if not any(f.get("slug_curto")=="TEMPO2026-37" for f in d["fontes"]):
    d["fontes"].append({"titulo":"INMET — aviso laranja (perigo) de tempestade para terça-feira (29) no Sul e no Oeste de SC, válido das 0h às 23h59","slug_curto":"TEMPO2026-37"})
audio(d["audio"],
 "Atualização do Portal LivreSom sobre o tempo em Sombrio e Balneário Gaivota. "
 "O INMET elevou para laranja, perigo, o alerta de tempestade desta terça-feira, dia vinte e nove, para o Sul de Santa Catarina, incluindo Sombrio e Balneário Gaivota, e para o Oeste Catarinense. O alerta vale da meia-noite às vinte e três horas e cinquenta e nove minutos de terça-feira. "
 "Segundo o INMET, são esperados chuva de trinta a sessenta milímetros por hora, ou de cinquenta a cem milímetros no dia, ventos de sessenta a cem quilômetros por hora e queda de granizo, com risco de corte de energia elétrica, queda de árvores e alagamentos. "
 "Nesta segunda-feira e na quarta-feira, a região segue em alerta amarelo, de perigo potencial. Em rajadas de vento, não se abrigue debaixo de árvores e não estacione perto de torres e placas. Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Por Máikon Cristian, Portal LivreSom, com informações do INMET. Narração: repórter do Portal LivreSom.",VOZ_CLIMA)
p=BASE/"noticias"/f"{slug_c}.html";h=p.read_text(encoding="utf-8")
h=h.replace(f'content="/audios/{slug_c}-v4.mp3"',f'content="/audios/{slug_c}-v5.mp3"')
bloco_c=cards("🟠 Alerta laranja do INMET — terça-feira (29), Sul de SC",[
 ("🕛 Validade",["Terça-feira (29), das 0h às 23h59","Sul Catarinense, incluindo Sombrio e Balneário Gaivota, e Oeste de SC"]),
 ("🌧️ Chuva e vento",["30 a 60 mm por hora ou 50 a 100 mm no dia","Ventos de 60 a 100 km/h e queda de granizo"]),
 ("⚠️ Riscos",["Corte de energia elétrica","Queda de árvores e alagamentos"]),
 ("📞 Emergência",["Defesa Civil: 199","Corpo de Bombeiros: 193"])],cor="#9a3412")
bloco_c+= "".join(f"<p>{t}</p>\n        " for t in paras_c)
if "Alerta laranja do INMET — terça-feira" not in h:
    marca='<div class="artigo-corpo">';assert marca in h
    h=h.replace(marca,marca+"\n        "+bloco_c,1)
if "TEMPO2026-37" not in h:
    li=('<li><span class="pl-fonte-titulo">INMET — aviso laranja (perigo) de tempestade para terça-feira (29) no Sul e no Oeste de SC, válido das 0h às 23h59</span><br>'
        '<a href="https://fonte.livresom.com/TEMPO2026-37" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-37</a></li>')
    assert "</ul></section>" in h
    h=h.replace("</ul></section>",li+"</ul></section>",1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2"):
    assert marca not in h,marca
assert h.count('name="portal:audio"')==1 and "TEMPO2026-37" in h
p.write_text(h,encoding="utf-8");print("clima atualizado",len(h))

(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"alpha1",dados[0]["slug"])
fonte("GAIVOTA2026-09","Prefeitura de Balneário Gaivota — balanço de 2026 nos 31 anos do município, via Assessoria de Comunicação, 28/12/2026",
 "https://scextremosul.com.br/balanco-2026-balneario-gaivota-registra-avancos-em-infraestrutura-planejamento-urbano-e-servicos-publicos/",slug_g)
fonte("ARARANGUA2026-03","Polícia Militar de Santa Catarina, 19º BPM — apreensão de drogas e arma de fogo em oficina mecânica de Araranguá, 28/12/2026",
 "https://www.instagram.com/reel/DhgoRgvsaJv/",slug_a)
fonte("TEMPO2026-37","INMET — aviso laranja (perigo) de tempestade para terça-feira (29) no Sul e no Oeste de SC, válido das 0h às 23h59",
 "https://avisos.inmet.gov.br/56896",slug_c)

ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for s in [slug_g,slug_a,slug_c]:
    nome=next(e["audio"] for e in dados if e["slug"]==s)
    ha[s]={"seconds":dur(BASE/"audios"/nome),"src":f"/audios/{nome}"}
    print("home-audio",s,ha[s])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

agora=datetime(2026,12,28,21,0,tzinfo=timezone(timedelta(hours=-3)))
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art in (art_g,art_a):
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-28T21:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx=sn.find("  <url>");assert idx>0
    if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
sm=re.sub(r'(sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo\.html</loc>\s*<lastmod>)[^<]*(</lastmod>)',r'\g<1>2026-12-28\g<2>',sm)
limite=agora-timedelta(hours=48);blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S)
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
