#!/usr/bin/env python3
"""Retrospectiva 2026 Governo SC/SPAF: VOA+SC e infraestrutura, 27/12/2026."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE = Path(__file__).resolve().parent
ML = BASE.parent / "user/media_library/image"
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
logo = Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w,h = im.size; lw=int(w*0.30); lh=int(logo.height*lw/logo.width)
    lg=logo.resize((lw,lh)); pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150))
    d=ImageDraw.Draw(pill); d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150))
    im.paste(pill,(16,16),pill); im.paste(lg,(30,26),lg); return im
def inteiro_blur(src,W,H):
    esc=max(W/src.width,H/src.height)
    bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
    bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
    if src.width/src.height>=W/H: fg=src.resize((W,int(W*src.height/src.width)))
    else: fg=src.resize((int(H*src.width/src.height),H))
    bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2)); return bg

slug="santa-catarina-voa-sc-aviacao-regional-jaguaruna-forquilhinha-retrospectiva-2026"
fotos=[("27/279ca70ead749d36451c18e9f1fee0f18adaf4669a86bd79ff4e9babeff03c6b.jpg","governador-aviao","Governador Jorginho Mello ao lado de aeronave da Azul Conecta do programa VOA+SC","Jonatã Rocha/SecomGOVSC"),
("3c/3c76540847c9246b9a2e16cd0d2064ac0d0af3a41107598ab2581e11790a1798.jpg","azul-decolando","Aeronave da Azul Conecta decolando em voo regional de Santa Catarina","Leo Munhoz/SecomGOVSC"),
("3f/3fad45b5f1f0b4f31c291f50a0196f7775e7e00ddba3717cc39a30e7b435e407.jpg","engordamento-itapoa","Vista aérea do engordamento da praia de Itapoá, com sedimentos da dragagem da Baía da Babitonga","Gustavo Rotta/PSFS"),
("e7/e7c8691b".replace("e7c8691b","e7c8691bcbab1f0fdd5b5fa776cbad3a0c11881714476f299a44ce281f1dfb8f.jpg"),"reuniao-aquaviario","Reunião sobre o projeto-piloto de transporte aquaviário na Grande Florianópolis","Divulgação/SPAF")]
galeria=[]
for rel,nome,alt,cred in fotos:
    src=Image.open(ML/rel).convert("RGB")
    out=f"santa-catarina-voa-sc-retrospectiva-2026-{nome}-20261227-limpo.webp"
    timbra(inteiro_blur(src,1200,675)).save(BASE/"images"/out,quality=84)
    galeria.append((out,alt,cred)); print(out)
capa=galeria[1][0]  # avião decolando
og="santa-catarina-voa-sc-retrospectiva-2026-azul-decolando-20261227-og-limpo.jpg"
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)

corpo=[
"Jaguaruna e Forquilhinha estão entre os 12 municípios catarinenses com voos regulares em 2026, ano da implantação do programa VOA+SC, do Governo do Estado, por meio da Secretaria de Portos, Aeroportos e Ferrovias (SPAF). O balanço foi divulgado pela secretaria neste domingo (27), na retrospectiva das ações de infraestrutura do ano.",
"O programa iniciou a oferta de ligações aéreas entre nove cidades do interior e Florianópolis, com operações da Azul Conecta. Segundo a SPAF, as passagens custam entre R$ 315 e R$ 815 e reduzem para menos de três horas deslocamentos que poderiam passar de 12 horas por via terrestre, como entre Florianópolis e São Miguel do Oeste.",
"Para manter os preços tabelados, o Governo do Estado investe entre R$ 1,2 milhão e R$ 1,8 milhão por mês no subsídio às operações, com abatimento dos valores arrecadados com passagens e transporte de cargas, informou a secretaria.",
"“O VOA+ veio sendo construído desde o início da gestão do governador Jorginho Mello, que criou esta Secretaria e determinou melhorias em todos os aeroportos regionais. Realizamos diversas obras e qualificações, como a reforma da pista do Aeroporto de São Miguel do Oeste, que prepararam os nossos aeroportos para este momento”, afirmou o secretário da SPAF, Ivan Amaral.",
"Em 2026, foram destinados R$ 42 milhões aos aeroportos de Blumenau, Caçador, Concórdia, Correia Pinto, Curitibanos, Dionísio Cerqueira, Forquilhinha, Jaguaruna, Lages, Pinhalzinho, Rio do Sul/Lontras, Rio Negrinho, São Joaquim, São Miguel do Oeste, Três Barras, Videira e Xanxerê, segundo a SPAF.",
"Com a ampliação, Santa Catarina passou a ter voos regulares em 12 municípios — Florianópolis, Navegantes, Chapecó, Joinville, Jaguaruna, Correia Pinto, Blumenau, Caçador, Forquilhinha, Joaçaba, Lages e São Miguel do Oeste — e está entre os três estados com maior número de cidades atendidas, de acordo com a secretaria. O Aeroporto de Florianópolis ampliou de 15 para 24 os destinos e ocupa a 11ª posição no ranking nacional, conforme dados apresentados pela Azul Conecta.",
"Na movimentação de passageiros, o Estado manteve a terceira posição nacional no segmento internacional, com mais de 1 milhão de passageiros acumulados já em setembro. A projeção da SPAF é de 1,3 milhão de passageiros internacionais até o fim de dezembro, alta de cerca de 9% sobre 2025, e de 7,6 milhões no mercado doméstico, crescimento próximo de 3%. Somados os segmentos, a previsão é encerrar 2026 com quase 9 milhões de passageiros.",
"Nos portos, a principal entrega citada foi a conclusão, em 2026, da dragagem e do aprofundamento do canal de acesso à Baía da Babitonga, em parceria público-privada iniciada em 2025. Os sedimentos retirados foram destinados ao engordamento da praia de Itapoá, e o investimento final foi de R$ 384,5 milhões. A secretaria também investiu R$ 1,8 milhão em projetos de dragagem para o Porto de Laguna e de dragagem a montante no Porto de Itajaí.",
"Nas ferrovias, os estados do Conselho de Desenvolvimento e Integração Sul (Codesul) — Santa Catarina, Paraná, Rio Grande do Sul e Mato Grosso do Sul — mantiveram posição contrária ao fatiamento da concessão da Malha Sul e defenderam, nas audiências do Ministério dos Transportes, a prorrogação do contrato atual, que termina no primeiro trimestre de 2027, a manutenção da malha e investimentos na futura concessão. Um estudo foi contratado via Banco Regional de Desenvolvimento do Extremo Sul (BRDE), e os projetos do Corredor Ferroviário de SC e da Ferrovia dos Portos estão em análise técnica da SPAF.",
"No transporte aquaviário, a SPAF iniciou discussões com Florianópolis, Biguaçu, Palhoça e São José para um projeto-piloto na Grande Florianópolis, com grupo de trabalho formado e previsão de primeira linha em operação em 2028. No ferryboat entre Itajaí e Navegantes, houve instalação de reconhecimento facial para usuários com gratuidade e aperfeiçoamentos na cobrança, dentro de Termo de Compromisso com a operadora. Também está em elaboração um Estudo de Viabilidade Técnica, Econômica e Ambiental (EVTEA) de rotas na Baía da Babitonga, com conclusão prevista para 2027.",
"Por Maikon Cristian — Portal LivreSom, com informações do Governo de Santa Catarina e da SPAF. Narração: repórter do Portal LivreSom.",
]
art={"slug":slug,
"titulo":"Retrospectiva 2026: VOA+SC leva voos regulares a Jaguaruna e Forquilhinha e SC fecha o ano com quase 9 milhões de passageiros",
"subtitulo":"Programa ligou nove cidades do interior a Florianópolis com passagens de R$ 315 a R$ 815; balanço da SPAF inclui R$ 42 milhões em aeroportos, dragagem da Babitonga, Malha Sul e aquaviário previsto para 2028",
"resumo":"Retrospectiva 2026 da SPAF: VOA+SC com voos regulares em Jaguaruna e Forquilhinha, passagens de R$ 315 a R$ 815, quase 9 milhões de passageiros previstos e obras em portos, ferrovias e aquaviário",
"cidade":"Santa Catarina","cidade_key":"regiao","cidades_keys":["criciuma"],
"categoria":"Infraestrutura","categoria_key":"infraestrutura","data":"2026-12-27","hora":"14:20",
"imagem":capa,"img_w":1200,"img_h":675,
"imagem_credito":"Foto: Leo Munhoz/SecomGOVSC — aeronave da Azul Conecta em voo regional",
"imagem_tipo":"foto","img_alt":galeria[1][1],
"fonte_nome":"Governo de Santa Catarina / Secretaria de Portos, Aeroportos e Ferrovias (SPAF), retrospectiva 2026, 27/12/2026",
"fontes":[{"titulo":"Governo de Santa Catarina/SPAF — Retrospectiva 2026: aviação regional com o VOA+SC e projetos de infraestrutura, 27/12/2026","slug_curto":"AVIACAO2026-02"},
{"titulo":"SPAF — balanço 2026 de aeroportos, portos, ferrovias e transporte aquaviário, secretário Ivan Amaral, 27/12/2026","slug_curto":"AVIACAO2026-03"}],
"fonte_url":"","destaque":False,"secao":"grid","ordem":0,
"label":"Infraestrutura · Santa Catarina · 27/12, 14:20","data_cat":"","data_city":"",
"autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
"audio":slug+".mp3","corpo":corpo}

mp3=BASE/"audios"/art["audio"]
if not mp3.exists():
    texto=("Retrospectiva dois mil e vinte e seis: o VOA mais SC leva voos regulares a Jaguaruna e Forquilhinha, "
    "e Santa Catarina fecha o ano com quase nove milhões de passageiros. "
    "Jaguaruna e Forquilhinha estão entre os doze municípios catarinenses com voos regulares em dois mil e vinte e seis, "
    "ano da implantação do programa VOA mais SC, do Governo do Estado, pela Secretaria de Portos, Aeroportos e Ferrovias, a SPAF. "
    "O programa ligou nove cidades do interior a Florianópolis, com operações da Azul Conecta. "
    "Segundo a secretaria, as passagens custam entre trezentos e quinze e oitocentos e quinze reais, e reduzem para menos de três horas "
    "deslocamentos que passariam de doze horas por terra. O subsídio estadual fica entre um milhão e duzentos mil e um milhão e oitocentos mil reais por mês. "
    "Em dois mil e vinte e seis, foram destinados quarenta e dois milhões de reais a aeroportos do interior, incluindo Jaguaruna e Forquilhinha. "
    "Na movimentação, a projeção é de um milhão e trezentos mil passageiros internacionais e sete milhões e seiscentos mil no mercado doméstico, "
    "quase nove milhões no total. Nos portos, a dragagem da Baía da Babitonga foi concluída, com investimento de trezentos e oitenta e quatro milhões e meio de reais "
    "e sedimentos destinados ao engordamento da praia de Itapoá. Nas ferrovias, os estados do Sul mantiveram posição contrária ao fatiamento da Malha Sul. "
    "E no transporte aquaviário da Grande Florianópolis, a previsão é de primeira linha em operação em dois mil e vinte e oito. "
    "Por Maikon Cristian, Portal LivreSom, com informações do Governo de Santa Catarina e da SPAF. Narração: repórter do Portal LivreSom.")
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR",
                      "--voice","avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"],input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:300]); assert x.returncode==0 and bruto.exists(),x.stderr[:400]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400]; bruto.unlink()
print("audio",mp3.stat().st_size)

CARDS_CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-galeria figure{margin:0}.pl-galeria img{width:100%;height:auto;border-radius:14px;display:block}'
'.pl-galeria figcaption{font-size:.85rem;margin-top:6px;opacity:.85}'
'@media(max-width:640px){.pl-servico-cards,.pl-galeria{grid-template-columns:1fr}}</style>')
def cards(titulo,itens):
    c=CARDS_CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b,s in itens: c+=f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c+'</div>'

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
pagina=gp.render_artigo(art,[art]+dados)
ancora="<p>Jaguaruna e Forquilhinha estão"
assert ancora in pagina
bloco=(cards("✈️ VOA+SC em números — 2026",[
 ("🛫 Jaguaruna e Forquilhinha","Voos regulares no Sul do Estado, entre os 12 municípios atendidos"),
 ("🎟️ R$ 315 a R$ 815","Faixa de preço das passagens regionais, segundo a SPAF"),
 ("💰 R$ 1,2 mi a R$ 1,8 mi/mês","Subsídio estadual às operações da Azul Conecta"),
 ("🏗️ R$ 42 milhões","Destinados a 17 aeroportos, incluindo Jaguaruna e Forquilhinha"),
 ("👥 Quase 9 milhões","Passageiros previstos em 2026 (1,3 mi internacional + 7,6 mi doméstico)")])
+cards("🚢 Portos, ferrovias e aquaviário",[
 ("⚓ R$ 384,5 milhões","Dragagem da Baía da Babitonga concluída; areia no engordamento de Itapoá"),
 ("🚆 Malha Sul","Estados do Codesul contra o fatiamento; contrato atual termina no 1º trimestre de 2027"),
 ("⛴️ Aquaviário em 2028","Previsão da primeira linha na Grande Florianópolis"),
 ("📋 EVTEA até 2027","Estudo de rotas de navegação na Baía da Babitonga")])
+'<h2 class="pl-servico-titulo">📸 As imagens da retrospectiva</h2><div class="pl-galeria">'
+"".join(f'<figure><img src="/images/{n}" alt="{a}" loading="lazy"><figcaption>{a}. Foto: {c}</figcaption></figure>' for n,a,c in galeria)
+'</div>')
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "AVIACAO2026-02" in pagina and og in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
tmp=BASE/".tmp-voa-sc-20261227"; tmp.mkdir(exist_ok=True)
(tmp/"registro.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
print("pagina",len(pagina))
