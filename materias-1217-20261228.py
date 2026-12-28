#!/usr/bin/env python3
"""28/12 12:17 Maikon: atualiza Timbé + Gaivota 31 anos (mesmas URLs) e cria CDL Araranguá."""
import importlib.util, json, subprocess, copy
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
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
def inteiro_blur(src,W,H):
    esc=max(W/src.width,H/src.height)
    bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
    bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
    if src.width/src.height>=W/H: fg=src.resize((W,int(W*src.height/src.width)))
    else: fg=src.resize((int(H*src.width/src.height),H))
    bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2));return bg
def salva(src_rel,nome):
    im=Image.open(ML/src_rel).convert("RGB")
    timbra(inteiro_blur(im,1200,675)).save(BASE/"images"/nome,quality=84)
    og=nome.replace("-limpo.webp","-og-limpo.jpg")
    Image.open(BASE/"images"/nome).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
    print(nome,og);return nome,og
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
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
def busca(slug): return copy.deepcopy([d for d in dados if d["slug"]==slug][0])
def render(art,bloco,og,ancora):
    pagina=gp.render_artigo(art,[art]+dados)
    assert ancora in pagina,ancora[:60]
    pagina=pagina.replace(ancora,bloco+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{og}")
    pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art['slug'],len(pagina))
regs={}

# ---------- 1) TIMBÉ (atualização mesma URL) ----------
slug="timbe-do-sul-pavimentacao-vila-nova-asfalto-fevereiro-2027"
capa,og=salva("90/900c08891a5b6959cc52130167ec63251b5468544bdf07cf576d867244e0e56e.jpg",
              "timbe-do-sul-vila-nova-terraplanagem-rolo-20261228-limpo.webp")
g1,_=salva("c1/c1744aa4bd1c1f63346b6f10bba37b17f21fa1bfbd10ef4219c37ce4656a3915.jpg",
           "timbe-do-sul-vila-nova-estrada-terra-20261228-limpo.webp")
g2,_=salva("40/40e200979d0b699df2378861f98dd5fdaa2f71dfe2aca6be8830c022698a9d3e.jpg",
           "timbe-do-sul-vila-nova-asfalto-maquinas-20261228-limpo.webp")
art=busca(slug)
art.update({"imagem":capa,"img_w":1200,"img_h":675,
 "imagem_credito":"Foto: Eduarda P. Benhardt/Prefeitura de Timbé do Sul — terraplanagem na estrada da Vila Nova",
 "img_alt":"Rolo compactador trabalhando na terraplanagem da estrada da Vila Nova, em Timbé do Sul, com casas e lavoura ao fundo"})
bloco=cards("🚧 A obra em cards",[
 ("📍 Onde",["Comunidade de Vila Nova, em direção à Vila Marchesini","Timbé do Sul/SC"]),
 ("🛣️ Trecho",["4,7 quilômetros de pavimentação asfáltica","Programa Estrada Boa Rural"]),
 ("🏗️ Etapa atual",["Terraplanagem em andamento","Execução: Líder Pavimentação"]),
 ("📅 Previsão",["Início do asfalto: começo de fevereiro de 2027"]),
])+galeria(g1,"Estrada de terra da Vila Nova em Timbé do Sul, com árvores, casas e milharal",
           "Estrada da Vila Nova em fase de terraplanagem. Foto: Eduarda P. Benhardt/Prefeitura de Timbé do Sul")\
 +galeria(g2,"Máquinas aplicando asfalto em estrada rural com eucaliptos dos dois lados",
           "Máquinas da pavimentação em trecho da obra. Foto: Eduarda P. Benhardt/Prefeitura de Timbé do Sul")
render(art,bloco,og,"<p>A pavimentação asfáltica da comunidade de Vila Nova")
regs[slug]=art

# ---------- 2) GAIVOTA 31 ANOS (atualização mesma URL) ----------
slug="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"
capa,og=salva("7c/7cc051f1f307853c1bcfe3b256e1c432a716594e7e6cfe40d530449526aad464.jpg",
              "balneario-gaivota-orla-aerea-31-anos-20261228-limpo.webp")
g1,_=salva("6b/6b754771ab4ea3bc7d2e4bd3247041eef76a8602d60db380848079708d85b149.jpg",
           "balneario-gaivota-passarelas-orla-20261228-limpo.webp")
g2,_=salva("f2/f214b11055e682c2f93ddf589fe6a3db8f4e95c7cc2062e2faa41ebb0e7fe2e5.jpg",
           "balneario-gaivota-bolo-aniversario-prefeito-vice-20261228-limpo.webp")
art=busca(slug)
art.update({
 "titulo":"Balneário Gaivota celebra 31 anos nesta terça (29) com bolo de 31 metros e show da GDO; veja o balanço de obras",
 "subtitulo":"Festa gratuita às 19h30 no palco da Terceira Avenida, com homenagens; Prefeitura divulga balanço de 2026 com mais de 150 km pavimentados e 120 câmeras",
 "resumo":"Gaivota 31 anos terça (29) 19h30 Terceira Avenida: bolo de 31 m, GDO, entrada gratuita + balanço 2026 (150 km vias, 120 câmeras, creche R$ 3,22 mi)",
 "imagem":capa,"img_w":1200,"img_h":675,
 "imagem_credito":"Foto: Prefeitura de Balneário Gaivota/divulgação — vista aérea da orla e da cidade",
 "img_alt":"Vista aérea da praia e da malha urbana de Balneário Gaivota, com a Avenida Beira-Mar ao longo da orla",
 "audio":slug+"-v2.mp3",
 "fontes":art.get("fontes",[])+[{"titulo":"Prefeitura de Balneário Gaivota — 31 anos de emancipação, festa gratuita e balanço de obras de 2026, 28/12/2026","slug_curto":"GAIVOTA2026-05"}],
 "corpo":[
  "⏳ Validade deste serviço: festa de aniversário na terça-feira, 29/12/2026, às 19h30, no palco da Terceira Avenida, em Balneário Gaivota, segundo a Prefeitura. Depois disso, confira a atualização mais recente.",
  "Balneário Gaivota comemora nesta terça-feira (29) os 31 anos de emancipação político-administrativa com celebração aberta ao público às 19h30, no palco da Terceira Avenida. A festa, gratuita, terá homenagens, o tradicional bolo de 31 metros — um metro para cada ano do município — e show da banda GDO, informou a Prefeitura nesta segunda-feira (28).",
  "Emancipada de Sombrio em 1995 e instalada em 1997, sob a gestão de Everaldo João Ferreira, a cidade é administrada hoje pelo prefeito Everaldo dos Santos, o Kekinha, e pelo vice-prefeito Jonatã Coelho (gestões 2021–2024 e 2025–2028). São cerca de 20 mil moradores, chegando a 150 mil pessoas no verão. O município ostenta oficialmente o título de “Cidade das Passarelas” (Lei Estadual nº 19.578), com 47 acessos à orla.",
  "No balanço de 2026 divulgado pela Prefeitura, a mobilidade e a drenagem somam mais de 150 quilômetros de vias pavimentadas e drenadas, incluindo avanços nas rodovias Jorge Floriano Borges, Almiro Manoel de Souza e Caminhos do Mar (antiga Interpraias), novas frentes de asfalto na Beira Mar Sul, drenagem no bairro Janaína, pavimentação da Avenida Barramares Sul e calçamento em lajotas, com recursos próprios e emendas, em dezenas de ruas e nos bairros Palmeira, Lagoinha, Rua Nova e Lagoa de Fora.",
  "Na orla e na segurança, foram instaladas 120 câmeras de videomonitoramento e concluído o novo Posto de Guarda-Vidas Central na Avenida Beira-Mar. No planejamento urbano, a Prefeitura divulgou o cronograma do TAC de Lagoinhas (mais de R$ 13 milhões previstos até 2037), assinou o TAC do loteamento Praia Ouro Verde com o Ministério Público de Santa Catarina e elaborou o Plano Diretor Participativo.",
  "Em educação, saúde, social e serviços, o balanço cita o avanço da nova creche de Areias Claras (R$ 3,22 milhões em parceria com o FNDE), a criação do Departamento de Bem-Estar Animal, a castração de 1.100 animais, a conclusão da Capela Mortuária Municipal, a inauguração do Serviço de Família Acolhedora e a manutenção do Serviço de Horário Estendido (SHE) na Unidade Central de Saúde. A Banda da EEF Professor Darcy Ribeiro teve ano de destaque, com seis primeiros lugares no VII CONESUL, em Cocal do Sul, e dois ouros no XVII CONFABANSUL, em Correia Pinto.",
  "No turismo e nos eventos, 2026 teve o 2º Festival de Balonismo, o 3º Gaivota Fest, o 6º Natal Dunas Encantadas, o 3º Encontro Paramotor, o 48º Rodeio Nacional e 3º Internacional do CTG, o 2º Hard Roía, conquistas no esporte (JERVA 2026 e ADG Voleibol) e o Gaivotão de Futebol de Campo. A programação de fim de ano segue na quarta (30), com a escolha da Garota Verão e show da banda Plano B, e no Réveillon, quinta (31), a partir das 22h, com fogos sem estampido à meia-noite.",
  "Serviço — o quê: festa de 31 anos de Balneário Gaivota, com bolo de 31 metros, homenagens e show da banda GDO. Quando: terça-feira, 29 de dezembro de 2026, às 19h30. Onde: palco da Terceira Avenida. Quanto custa: entrada gratuita.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]})
audio(art["audio"],
 "Balneário Gaivota celebra trinta e um anos nesta terça-feira, dia vinte e nove, com festa gratuita às sete e meia da noite, no palco da Terceira Avenida. "
 "Terá homenagens, o tradicional bolo de trinta e um metros e show da banda G D O. "
 "Emancipada de Sombrio em mil novecentos e noventa e cinco, a cidade tem cerca de vinte mil moradores e chega a cento e cinquenta mil pessoas no verão. É a Cidade das Passarelas, com quarenta e sete acessos à orla. "
 "No balanço de dois mil e vinte e seis, a Prefeitura cita mais de cento e cinquenta quilômetros de vias pavimentadas e drenadas, cento e vinte câmeras de videomonitoramento, o novo Posto de Guarda-Vidas Central e a nova creche de Areias Claras, de três milhões e duzentos e vinte mil reais, em parceria com o F N D E. "
 "Também foram castrados mil e cem animais, e a banda da Escola Darcy Ribeiro conquistou títulos estaduais e sul-brasileiros. "
 "Serviço: terça-feira, dia vinte e nove, às sete e meia da noite, palco da Terceira Avenida, entrada gratuita. "
 "Por Maikon Cristian, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
bloco=cards("🎂 Festa e balanço em cards",[
 ("🎉 Terça · 29/12 · 19h30",["Palco da Terceira Avenida","Bolo de 31 metros + homenagens","Show da banda GDO · entrada gratuita"]),
 ("🛣️ Mobilidade e drenagem",["Mais de 150 km de vias pavimentadas e drenadas","Caminhos do Mar, Beira Mar Sul, Janaína, Barramares Sul"]),
 ("📹 Orla e segurança",["120 câmeras de videomonitoramento","Novo Posto de Guarda-Vidas Central · Av. Beira-Mar"]),
 ("🏙️ Planejamento",["TAC de Lagoinhas: +R$ 13 milhões até 2037","TAC Praia Ouro Verde com o MPSC","Plano Diretor Participativo"]),
 ("🏫 Educação, saúde e social",["Creche Areias Claras: R$ 3,22 milhões (FNDE)","1.100 animais castrados","Capela Mortuária e Família Acolhedora"]),
 ("🎈 Turismo e eventos",["Balonismo, Gaivota Fest, Natal Dunas Encantadas","Rodeio do CTG, Paramotor e Gaivotão"]),
])+galeria(g1,"Passarelas de madeira sobre as dunas de Balneário Gaivota, vistas de cima",
           "Passarelas de acesso à orla — são 47 na Cidade das Passarelas. Foto: Prefeitura de Balneário Gaivota/divulgação")\
 +galeria(g2,"Dois homens sorrindo com pratos de bolo em festa de aniversário da cidade à noite",
           "Bolo de aniversário em edição anterior da festa da cidade. Foto: Prefeitura de Balneário Gaivota/divulgação")
render(art,bloco,og,"<p>⏳ Validade deste serviço")
regs[slug]=art

# ---------- 3) CDL ARARANGUÁ (nova) ----------
slug="ararangua-cdl-sorteio-natal-premiado-quarta-30-dezembro-16h-scooters-bikes"
capa,og=salva("a5/a50c37b11abd4163e3ff614ddc04ecbc826326ae8b7fc3f4a63c1f4a800eca55.jpg",
              "ararangua-cdl-natal-premiado-sorteio-20261228-limpo.webp")
base=busca("balneario-arroio-silva-praia-movimentada-ultimo-fim-semana-ano-programacao-aniversario-reveillon")
art={k:base.get(k) for k in base}
art.update({"slug":slug,
 "titulo":"Araranguá: CDL sorteia 15 scooters e 10 bicicletas elétricas do Natal Premiado nesta quarta (30), às 16h",
 "subtitulo":"Sorteio na sede da CDL, na Avenida Getúlio Vargas, 429, com transmissão ao vivo pelo Instagram; empresa participante concorre a R$ 15 mil e vendedores a vales de R$ 300",
 "resumo":"CDL Araranguá sorteia Natal Premiado quarta (30) 16h: 15 scooters e 10 bikes elétricas, R$ 15 mil p/ empresa, vales R$ 300 vendedores, live no Instagram",
 "cidade":"Araranguá","cidade_key":"ararangua","cidades_keys":["ararangua"],
 "categoria":"Economia","categoria_key":"economia","data":"2026-12-28","hora":"12:17",
 "imagem":capa,"img_w":1200,"img_h":675,
 "imagem_credito":"Arte: CDL Araranguá/divulgação — campanha Natal Premiado 2026",
 "imagem_tipo":"arte","img_alt":"Arte do Natal Premiado da CDL Araranguá com scooter e bicicleta elétricas e os prêmios da campanha",
 "fonte_nome":"CDL Araranguá, convite do sorteio do Natal Premiado 2026, 28/12/2026",
 "fontes":[{"titulo":"CDL Araranguá — convite para o sorteio do Natal Premiado 2026, quarta-feira 30/12 às 16h","slug_curto":"CDLARARANGUA2026-01"}],
 "fonte_url":"","destaque":False,"secao":"grid","ordem":0,
 "label":"Economia · Araranguá · 28/12, 12:17",
 "audio":slug+".mp3",
 "corpo":[
  "⏳ Validade deste serviço: sorteio na quarta-feira, 30/12/2026, às 16h, na sede da CDL Araranguá. Depois disso, confira a atualização mais recente com os ganhadores.",
  "A CDL Araranguá realiza nesta quarta-feira (30), às 16h, o grande sorteio da campanha Natal Premiado 2026, na sede da entidade, na Avenida Getúlio Vargas, nº 429, no Centro de Araranguá. O convite é aberto a profissionais da imprensa, empresários, comerciários e toda a comunidade, e o sorteio também será transmitido ao vivo pelo Instagram oficial da CDL.",
  "Serão conhecidos os ganhadores das premiações destinadas a consumidores, vendedores e empresas participantes: 15 scooters elétricas e 10 bicicletas elétricas para os consumidores, R$ 15 mil para uma das empresas participantes e vales-compras de R$ 300 para os vendedores premiados, vinculados aos cupons contemplados.",
  "A campanha distribuiu cupons a cada R$ 100 em compras nas lojas participantes, com participação até esta terça-feira (29), conforme a arte oficial da promoção (certificado de autorização SPA/ME nº 06.052576/2026, válido de 09/11 a 29/12/2026). O Natal Premiado conta com o apoio do Abimar Supermercados, do Sicredi e do Center Shopping Araranguá.",
  "Serviço — o quê: sorteio do Natal Premiado 2026 da CDL Araranguá. Quando: quarta-feira, 30 de dezembro de 2026, às 16h. Onde: sede da CDL, Avenida Getúlio Vargas, nº 429, Araranguá. Como acompanhar: presencialmente ou ao vivo pelo Instagram oficial da CDL Araranguá.",
  "Por Maikon Cristian — Portal LivreSom, com informações da CDL Araranguá. Narração: repórter do Portal LivreSom."]})
audio(art["audio"],
 "Araranguá: a C D L sorteia nesta quarta-feira, dia trinta, às quatro da tarde, os prêmios do Natal Premiado dois mil e vinte e seis. "
 "São quinze scooters elétricas e dez bicicletas elétricas para os consumidores. Uma das empresas participantes leva quinze mil reais, e os vendedores premiados recebem vales-compras de trezentos reais. "
 "O sorteio é na sede da C D L, na Avenida Getúlio Vargas, número quatrocentos e vinte e nove, com transmissão ao vivo pelo Instagram oficial da entidade. "
 "A campanha deu cupom a cada cem reais em compras nas lojas participantes, até esta terça-feira, dia vinte e nove. Apoio do Abimar Supermercados, do Sicredi e do Center Shopping Araranguá. "
 "Por Maikon Cristian, Portal LivreSom, com informações da C D L Araranguá. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
bloco=cards("🎁 Sorteio em cards",[
 ("📅 Quarta · 30/12/2026 · 16h",["Sede da CDL Araranguá","Av. Getúlio Vargas, nº 429"]),
 ("🛵 Consumidores",["15 scooters elétricas","10 bicicletas elétricas"]),
 ("🏪 Empresa participante",["R$ 15 mil para uma das empresas"]),
 ("🧑‍💼 Vendedores",["Vales-compras de R$ 300"]),
 ("📲 Ao vivo",["Transmissão pelo Instagram oficial da CDL"]),
 ("🤝 Apoio",["Abimar Supermercados · Sicredi","Center Shopping Araranguá"]),
])
render(art,bloco,og,"<p>⏳ Validade deste serviço")
regs[slug]=art

tmp=BASE/".tmp-materias-1217-20261228";tmp.mkdir(exist_ok=True)
(tmp/"registros.json").write_text(json.dumps(regs,ensure_ascii=False,indent=2),encoding="utf-8")
print("regs",list(regs))
