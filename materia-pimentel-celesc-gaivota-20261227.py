#!/usr/bin/env python3
"""Matéria jornalista Jorge Pimentel (feed) 27/12/2026 12:29: Celesc avança
recuperação após vendaval sábado 26; Gaivota domingo sol/praia bandeira amarela."""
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

slug="balneario-gaivota-celesc-recuperacao-energia-vendaval-domingo-sol-praia-27-dezembro"
fotos=[("f8/f8664cdee9e0ef2ee6e1bdf002c4315b060332b970d94c7acaa5076d4ffbd7d1.jpg","celesc-equipes","Equipes da Celesc trabalhando na rede elétrica após o vendaval"),
("e2/e25b8a21255f82d11dc03cb8c9bfa7bfb6e38db2fc1621dee3decaa3bc87e71e.jpg","praia-cheia","Praia de Balneário Gaivota cheia de banhistas e guarda-sóis neste domingo (27)"),
("35/352ed5a167cc492ee6e2dfd0bca15892b09a9613a4a01433306d27f8d6258a20.jpg","praia-orla","Orla de Balneário Gaivota movimentada no domingo de sol (27)"),
("9a/9adf62c6d3a8e99a795f3b9b7832c9d09a4e5d8e9707bc8928f295f402e544a0.jpg","praia-banhistas","Banhistas aproveitando o mar de Balneário Gaivota neste domingo (27)"),
("c6/c6ac28499083f3afefd8a954289e821a8d33819a9df4983adde366717bf09314.jpg","praia-acesso","Moradores e visitantes atravessando para a praia de Balneário Gaivota neste domingo (27)")]
galeria=[]
for rel,nome,alt in fotos:
    src=Image.open(ML/rel).convert("RGB")
    out=f"balneario-gaivota-celesc-vendaval-domingo-{nome}-20261227-limpo.webp"
    timbra(inteiro_blur(src,1200,675)).save(BASE/"images"/out,quality=84)
    galeria.append((out,alt)); print(out)
capa=galeria[1][0]
og="balneario-gaivota-celesc-vendaval-domingo-praia-cheia-20261227-og-limpo.jpg"
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)

corpo=[
"Após o vendaval registrado no final da manhã de sábado (26), que pegou banhistas de surpresa no Litoral Sul catarinense e provocou danos à rede elétrica, as equipes seguem mobilizadas para a normalização completa dos serviços em Balneário Gaivota.",
"O município foi o mais afetado da região no levantamento inicial da Celesc, com 14.844 unidades consumidoras sem energia elétrica, seguido por Santa Rosa do Sul (4.384), Araranguá (3.793) e Criciúma (1.426).",
"De acordo com a companhia, todas as ocorrências foram classificadas como acidentais — ou seja, sem programação prévia. O gerente regional da Celesc em Criciúma, Marcelo de Vila Oliveira, informou que as interrupções foram causadas pelas rajadas de vento e que as equipes vêm sendo acionadas para restabelecer o fornecimento com segurança.",
"Em paralelo, a Prefeitura de Balneário Gaivota manteve frentes de atendimento desde as primeiras horas após o temporal. Segundo o secretário de Obras, Jusa Santos, a secretaria atuou na remoção de galhos que caíram sobre vias públicas para liberar o trânsito e garantir a trafegabilidade.",
"A Defesa Civil Municipal também prestou suporte em ocorrências pontuais de destelhamento, sem registro de pessoas desalojadas.",
"A Administração Municipal manifesta solidariedade aos moradores, veranistas e comerciantes que tiveram transtornos ou prejuízos em decorrência do episódio meteorológico, associado à influência do fenômeno El Niño na região.",
"Se o sábado foi marcado por ventania e esvaziamento da orla, o cenário mudou neste domingo (27), último do ano de 2026. O tempo firme e o sol atraíram bom público às praias de Balneário Gaivota, com moradores e visitantes aproveitando o dia. Na faixa de areia, os guarda-vidas atuam com sinalização de bandeira amarela, reforçando a atenção dos banhistas às condições do mar.",
"Serviço — falta de energia ou fio caído: Celesc pelo 0800 048 0196; emergência e risco de queda de árvore ou poste: Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193. Na praia, respeite a bandeira amarela e as orientações dos guarda-vidas.",
"Por Jorge Pimentel — Portal LivreSom, com informações da Celesc e da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
]
art={"slug":slug,
"titulo":"Balneário Gaivota: Celesc avança na recuperação da energia após vendaval de sábado (26) e domingo é de sol e praia cheia",
"subtitulo":"Município foi o mais afetado da região no levantamento inicial, com 14.844 unidades sem luz; neste domingo (27), orla cheia e guarda-vidas com bandeira amarela",
"resumo":"Celesc segue mobilizada para normalizar a energia em Balneário Gaivota após o vendaval de sábado (26), que deixou 14.844 unidades sem luz no levantamento inicial; domingo (27) de sol, praia cheia e bandeira amarela",
"cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
"categoria":"Serviço","categoria_key":"servico","data":"2026-12-27","hora":"12:29",
"imagem":capa,"img_w":1200,"img_h":675,
"imagem_credito":"Foto: Jorge Pimentel/Portal LivreSom — praia de Balneário Gaivota neste domingo (27)",
"imagem_tipo":"foto","img_alt":galeria[1][1],
"fonte_nome":"Jorge Pimentel, com informações da Celesc e da Prefeitura de Balneário Gaivota, 27/12/2026",
"fontes":[{"titulo":"Celesc — levantamento inicial do vendaval de sábado (26/12/2026) e recuperação da energia, via jornalista Jorge Pimentel","slug_curto":"CELESC2026-21"},
{"titulo":"Prefeitura de Balneário Gaivota — frentes de atendimento após o temporal e domingo de praia, via jornalista Jorge Pimentel, 27/12/2026","slug_curto":"VENTO2026-20"}],
"fonte_url":"","destaque":False,"secao":"grid","ordem":0,
"label":"Serviço · Balneário Gaivota · 27/12, 12:29","data_cat":"","data_city":"",
"autor":"Jorge Pimentel","autor_url":"/pimentel.html","autor_foto":"/jorge-pimentel-colunista-20261215-480.webp",
"audio":slug+".mp3","corpo":corpo}

mp3=BASE/"audios"/art["audio"]
if not mp3.exists():
    texto=("Balneário Gaivota: Celesc avança na recuperação da energia após o vendaval de sábado, "
    "e o domingo é de sol e praia cheia. Por Jorge Pimentel. "
    "Após o vendaval do final da manhã de sábado, dia vinte e seis, que pegou banhistas de surpresa no Litoral Sul "
    "e danificou a rede elétrica, as equipes seguem mobilizadas para a normalização completa em Balneário Gaivota. "
    "O município foi o mais afetado da região no levantamento inicial da Celesc, com quatorze mil oitocentas e quarenta e quatro "
    "unidades consumidoras sem energia, seguido por Santa Rosa do Sul, com quatro mil trezentas e oitenta e quatro, "
    "Araranguá, com três mil setecentas e noventa e três, e Criciúma, com mil quatrocentas e vinte e seis. "
    "Todas as ocorrências foram acidentais, sem programação prévia. O gerente regional da Celesc em Criciúma, Marcelo de Vila Oliveira, "
    "informou que as interrupções foram causadas pelas rajadas de vento e que as equipes vêm sendo acionadas para restabelecer o fornecimento com segurança. "
    "A Prefeitura manteve frentes desde as primeiras horas: segundo o secretário de Obras, Jusa Santos, houve remoção de galhos sobre vias públicas "
    "para liberar o trânsito. A Defesa Civil Municipal apoiou ocorrências pontuais de destelhamento, sem pessoas desalojadas. "
    "A Administração Municipal manifestou solidariedade a moradores, veranistas e comerciantes, em episódio associado à influência do El Niño. "
    "E o domingo, último de dois mil e vinte e seis, mudou o cenário: tempo firme, sol e bom público nas praias da Gaivota, "
    "com guarda-vidas sinalizando bandeira amarela e reforçando a atenção às condições do mar. "
    "Serviço: falta de energia ou fio caído, Celesc pelo zero oitocentos zero quatro oito zero um nove seis; emergência, Defesa Civil um nove nove e Bombeiros um nove três. "
    "Por Jorge Pimentel, Portal LivreSom, com informações da Celesc e da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.")
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR",
                      "--voice","avocado_v2:vdc_5723_pt_br_2324b424"],input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:300]); assert x.returncode==0 and bruto.exists(),x.stderr[:400]
    assert "vdc_5723" in x.stdout
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400]; bruto.unlink()
print("audio",mp3.stat().st_size)

CARDS_CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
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
ancora="<p>Após o vendaval registrado"
assert ancora in pagina
bloco=(cards("⚡ Levantamento inicial da Celesc — sábado (26)",[
 ("🏖️ Balneário Gaivota: 14.844","Unidades consumidoras sem energia — município mais afetado da região"),
 ("🌾 Santa Rosa do Sul: 4.384","Unidades sem energia no levantamento inicial"),
 ("🌬️ Araranguá: 3.793","Unidades sem energia no levantamento inicial"),
 ("🏙️ Criciúma: 1.426","Unidades sem energia no levantamento inicial"),
 ("⚠️ Todas acidentais","Sem programação prévia; causa nas rajadas de vento, segundo a Celesc")])
+cards("☀️ Domingo (27) na Gaivota",[
 ("🏖️ Praia cheia","Tempo firme e sol atraíram bom público às praias"),
 ("🟨 Bandeira amarela","Guarda-vidas reforçando a atenção às condições do mar"),
 ("🧹 Obras nas vias","Remoção de galhos para liberar o trânsito (Jusa Santos)"),
 ("🏠 Sem desalojados","Defesa Civil apoiou destelhamentos pontuais"),
 ("☎️ Serviço","Celesc 0800 048 0196 · Defesa Civil 199 · Bombeiros 193")])
+'<h2 class="pl-servico-titulo">📸 As imagens do domingo</h2><div class="pl-galeria">'
+"".join(f'<figure><img src="/images/{n}" alt="{a}" loading="lazy"><figcaption>{a}. Foto: Jorge Pimentel/Portal LivreSom</figcaption></figure>' for n,a in galeria)
+'</div>'
+'<p>Leia também: <a href="/noticias/sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro.html">o balanço atualizado da Celesc na região</a> e <a href="/noticias/ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil.html">os estragos e a limpeza após o vendaval em Araranguá</a>.</p>')
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "CELESC2026-21" in pagina and "VENTO2026-20" in pagina and og in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
tmp=BASE/".tmp-pimentel-celesc-20261227"; tmp.mkdir(exist_ok=True)
(tmp/"registro.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
print("pagina",len(pagina))
