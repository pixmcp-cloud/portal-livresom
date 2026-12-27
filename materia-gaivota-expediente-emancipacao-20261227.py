#!/usr/bin/env python3
"""Serviço Prefeitura Balneário Gaivota: expediente 28 e feriado emancipação 29/12/2026."""
import importlib.util, json, subprocess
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
def inteiro_blur(src,W,H):
    esc=max(W/src.width,H/src.height)
    bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
    bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
    if src.width/src.height>=W/H: fg=src.resize((W,int(W*src.height/src.width)))
    else: fg=src.resize((int(H*src.width/src.height),H))
    bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2));return bg
slug="balneario-gaivota-prefeitura-atendimento-normal-segunda-28-feriado-emancipacao-29-dezembro"
src=Image.open(ML/"b6/b6ccc17633dc01ea3302e0f7c75e253e6ef45cf3ae63ec4454b98f9a772ef15c.jpg").convert("RGB")
capa="balneario-gaivota-prefeitura-expediente-emancipacao-20261227-limpo.webp"
timbra(inteiro_blur(src,1200,675)).save(BASE/"images"/capa,quality=84)
og="balneario-gaivota-prefeitura-expediente-emancipacao-20261227-og-limpo.jpg"
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
print(capa,og)
corpo=[
"A Prefeitura de Balneário Gaivota terá atendimento normal ao público nesta segunda-feira (28), véspera do feriado municipal do Dia da Emancipação Político-Administrativa do município, informou a Administração Municipal neste domingo (27).",
"Na segunda-feira, o expediente na Administração Municipal direta e nas secretarias municipais será das 7h30 às 11h30 e das 13h às 17h. As unidades de saúde da Estratégia Saúde da Família, a ESF, também atendem das 7h30 às 11h30 e das 13h às 17h. Já o Serviço de Horário Estendido, o SHE, funciona normalmente, das 6h às 23h59.",
"Na terça-feira (29), quando Balneário Gaivota comemora 31 anos de emancipação político-administrativa, será feriado municipal e não haverá atendimento nas repartições públicas. A exceção é o SHE, que atenderá das 8h às 17h.",
"A Administração Municipal orienta a população a se programar e, se precisar de atendimento nos serviços públicos municipais, procurar os órgãos na segunda-feira (28), em horário normal, ou o SHE, que mantém funcionamento também no feriado.",
"Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
]
art={"slug":slug,
"titulo":"Prefeitura de Balneário Gaivota atende normal na segunda (28); terça (29) é feriado dos 31 anos de emancipação",
"subtitulo":"Secretarias e unidades ESF funcionam das 7h30 às 11h30 e das 13h às 17h na segunda; no feriado de terça, só o SHE atende, das 8h às 17h",
"resumo":"Serviço: Prefeitura de Balneário Gaivota atende normal na segunda (28), das 7h30 às 11h30 e das 13h às 17h; terça (29), feriado de 31 anos de emancipação, só o SHE das 8h às 17h",
"cidade":"Balneário Gaivota","cidade_key":"gaivota","cidades_keys":["gaivota"],
"categoria":"Serviço","categoria_key":"servico","data":"2026-12-27","hora":"14:25",
"imagem":capa,"img_w":1200,"img_h":675,
"imagem_credito":"Foto: Prefeitura de Balneário Gaivota/divulgação — prédio da Administração Municipal",
"imagem_tipo":"foto","img_alt":"Prédio da Prefeitura de Balneário Gaivota, com faixas azul e rosa na fachada e rampa de acesso",
"fonte_nome":"Prefeitura de Balneário Gaivota, comunicado de expediente, 27/12/2026",
"fontes":[{"titulo":"Prefeitura de Balneário Gaivota — atendimento normal na segunda (28) e feriado de emancipação na terça (29), 27/12/2026","slug_curto":"GAIVOTA2026-01"}],
"fonte_url":"","destaque":False,"secao":"grid","ordem":0,
"label":"Serviço · Balneário Gaivota · 27/12, 14:25","data_cat":"","data_city":"",
"autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
"audio":slug+".mp3","corpo":corpo}
mp3=BASE/"audios"/art["audio"]
if not mp3.exists():
    texto=("Serviço em Balneário Gaivota. A Prefeitura atende normal nesta segunda-feira, dia vinte e oito, véspera do feriado de emancipação do município. "
    "Secretarias e unidades de saúde da ESF funcionam das sete e meia às onze e meia da manhã e da uma às cinco da tarde. "
    "O Serviço de Horário Estendido, o S H E, funciona das seis da manhã às onze e cinquenta e nove da noite. "
    "Na terça-feira, dia vinte e nove, Balneário Gaivota comemora trinta e um anos de emancipação político-administrativa. "
    "Será feriado municipal, sem atendimento nas repartições públicas. A exceção é o S H E, que atende das oito da manhã às cinco da tarde. "
    "A orientação da Prefeitura é se programar e procurar os serviços na segunda-feira, ou o S H E no feriado. "
    "Por Maikon Cristian, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.")
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR",
                      "--voice","avocado_v2:vdc_5723_pt_br_2324b424"],input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:400]
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink()
print("audio",mp3.stat().st_size)
CARDS_CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,itens):
    c=CARDS_CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b,s in itens: c+=f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c+'</div>'
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
pagina=gp.render_artigo(art,[art]+dados)
ancora="<p>A Prefeitura de Balneário Gaivota terá"
assert ancora in pagina
bloco=(cards("🗓️ Segunda-feira, 28 de dezembro — atendimento normal",[
 ("🏛️ 7h30–11h30 · 13h–17h","Prefeitura, Administração Municipal direta e secretarias"),
 ("🩺 7h30–11h30 · 13h–17h","Unidades de saúde da ESF"),
 ("🌙 6h às 23h59","Serviço de Horário Estendido (SHE), funcionamento normal")])
+cards("🎉 Terça-feira, 29 de dezembro — feriado municipal",[
 ("🎂 31 anos","Emancipação político-administrativa de Balneário Gaivota"),
 ("🚫 Sem atendimento","Repartições públicas fechadas no feriado"),
 ("🕗 SHE 8h às 17h","Único serviço municipal em funcionamento na terça")]))
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "GAIVOTA2026-01" in pagina and og in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
tmp=BASE/".tmp-gaivota-expediente-20261227";tmp.mkdir(exist_ok=True)
(tmp/"registro.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
print("pagina",len(pagina))
