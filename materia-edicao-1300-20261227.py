#!/usr/bin/env python3
"""Edição 13h 27/12/2026: notificação de multa eletrônica como padrão em
1º/01/2027 (SNE/CNH do Brasil) — serviço Sombrio + Balneário Gaivota.
Fontes oficiais: Detran|ES 23/12/2026 e Detran|MT (Senatran/Serpro)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE = Path(__file__).resolve().parent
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

slug="sombrio-balneario-gaivota-notificacao-multa-transito-eletronica-1-janeiro-2027-cnh-brasil"
src=Image.open(BASE/".tmp-edicao-1300-20261227/br101.jpg").convert("RGB")
capa="sombrio-gaivota-multa-eletronica-br101-20261227-limpo.webp"
timbra(inteiro_blur(src,1200,675)).save(BASE/"images"/capa,quality=84)
og="sombrio-gaivota-multa-eletronica-br101-20261227-og-limpo.jpg"
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
print(capa, (BASE/"images"/capa).stat().st_size)

corpo=[
"Motoristas de Sombrio, Balneário Gaivota e de todo o país precisam ficar atentos a uma mudança que começa já na virada do ano: a partir de 1º de janeiro de 2027, as notificações de infrações de trânsito passam a ser emitidas, como padrão, em formato eletrônico, pelo Sistema de Notificação Eletrônica (SNE), no aplicativo CNH do Brasil.",
"A mudança vale para todo o Brasil e altera a forma como os órgãos de trânsito se comunicam com condutores e proprietários de veículos, segundo o Detran do Espírito Santo, que divulgou a orientação oficial no dia 23 de dezembro. Com a nova regra, prevista no Código de Trânsito Brasileiro (CTB), os cidadãos elegíveis serão automaticamente inscritos no SNE, e o meio digital se torna o padrão para o envio das notificações de autuação e de penalidade.",
"A notificação eletrônica já é prevista no artigo 282-A do CTB e, com a Lei nº 14.440/2022, passa a ser a regra a partir de 2027. O envio de correspondência pelos Correios fica como exceção, só para quem solicitar expressamente. A implementação é da Secretaria Nacional de Trânsito (Senatran), do Ministério dos Transportes, em parceria com o Serpro, conforme o Detran de Mato Grosso.",
"Quem já aderiu ao SNE não precisa fazer nada: o recebimento continua normalmente pelos canais digitais. Quem preferir continuar recebendo as notificações pela via postal deverá desativar a adesão ao SNE pelo aplicativo CNH do Brasil ou pelo Portal de Serviços da Senatran, sem perder o histórico de notificações.",
"As notificações eletrônicas poderão ser consultadas no aplicativo CNH do Brasil ou no Portal de Serviços da Senatran, onde também dá para acompanhar infrações, penalidades e os prazos para indicação do condutor, apresentação de defesa e recurso. A orientação dos órgãos de trânsito é manter os dados de contato sempre atualizados e as notificações do aplicativo ligadas, para não perder prazos de defesa, recurso ou pagamento.",
"Um cuidado importante: a adesão automática ao SNE não significa desconto automático de 40% no pagamento das multas. O desconto continua exigindo as condições previstas em lei, como reconhecer a infração e abrir mão da defesa e dos recursos, pagando dentro do prazo.",
"Serviço — onde: aplicativo CNH do Brasil (Android e iOS, com conta gov.br) e Portal de Serviços da Senatran; quando: a partir de 1º de janeiro de 2027; quanto: consulta gratuita; como: entrar com a conta gov.br, abrir a área de infrações e manter as notificações do aplicativo ativadas. Quem quiser a carta pelos Correios deve desativar o eletrônico nos canais oficiais. Nenhuma notificação de multa é enviada por WhatsApp ou SMS — desconfie de links suspeitos.",
"Por Maikon Cristian — Portal LivreSom, com informações do Detran do Espírito Santo e do Detran de Mato Grosso. Narração: repórter do Portal LivreSom.",
]
art={"slug":slug,
"titulo":"Sombrio e Balneário Gaivota: notificação de multa de trânsito vira eletrônica em 1º de janeiro de 2027, veja como consultar no CNH do Brasil",
"subtitulo":"Adesão ao Sistema de Notificação Eletrônica (SNE) passa a ser automática e a carta pelos Correios vira exceção; consulta é gratuita no aplicativo CNH do Brasil e no Portal de Serviços da Senatran",
"resumo":"A partir de 1º/01/2027, notificações de multa de trânsito passam a ser eletrônicas como padrão pelo SNE, no app CNH do Brasil; carta pelos Correios só para quem pedir, sem perder o histórico",
"cidade":"Sombrio","cidade_key":"sombrio","cidades_keys":["sombrio","gaivota"],
"categoria":"Trânsito","categoria_key":"transito","data":"2026-12-27","hora":"13:00",
"imagem":capa,"img_w":1200,"img_h":675,
"imagem_credito":"Foto: Loco085/Wikimedia Commons (CC BY) — trecho da BR-101 em Santa Catarina",
"imagem_tipo":"foto","img_alt":"Trecho duplicado da BR-101 em Santa Catarina, com caminhões e motocicleta",
"fonte_nome":"Detran do Espírito Santo, 23/12/2026, e Detran de Mato Grosso (Senatran/Serpro)",
"fontes":[{"titulo":"Detran do Espírito Santo — notificações de trânsito serão automaticamente eletrônicas a partir de 1º/01/2027, 23/12/2026","slug_curto":"TRANSITO2026-02"},
{"titulo":"Detran de Mato Grosso — notificações eletrônicas a partir de janeiro de 2027, implementação da Senatran com o Serpro","slug_curto":"TRANSITO2026-03"}],
"fonte_url":"","destaque":False,"secao":"grid","ordem":0,
"label":"Trânsito · Sombrio e Balneário Gaivota · 27/12, 13:00","data_cat":"","data_city":"",
"autor":"Maikon Cristian","audio":slug+".mp3","corpo":corpo}

mp3=BASE/"audios"/art["audio"]
if not mp3.exists():
    texto=("Sombrio e Balneário Gaivota: notificação de multa de trânsito vira eletrônica "
    "em primeiro de janeiro de dois mil e vinte e sete. Veja como consultar no C N H do Brasil. "
    "Por Máikon Cristian. "
    "Motoristas de Sombrio, Balneário Gaivota e de todo o país precisam ficar atentos: a partir de "
    "primeiro de janeiro de dois mil e vinte e sete, as notificações de infrações de trânsito passam a ser "
    "emitidas, como padrão, em formato eletrônico, pelo Sistema de Notificação Eletrônica, o S N E, "
    "no aplicativo C N H do Brasil. "
    "A mudança vale para todo o Brasil, segundo o Detran do Espírito Santo, que divulgou a orientação oficial "
    "no dia vinte e três de dezembro. Os cidadãos elegíveis serão automaticamente inscritos no S N E, e o meio "
    "digital se torna o padrão para as notificações de autuação e de penalidade. "
    "A regra está no artigo duzentos e oitenta e dois A do Código de Trânsito Brasileiro, com a Lei número "
    "quatorze mil quatrocentos e quarenta, de dois mil e vinte e dois. A carta pelos Correios vira exceção, "
    "só para quem solicitar expressamente. A implementação é da Secretaria Nacional de Trânsito, a Senatran, "
    "em parceria com o Serpro, conforme o Detran de Mato Grosso. "
    "Quem já aderiu ao S N E não precisa fazer nada. Quem preferir a via postal deve desativar a adesão "
    "pelo aplicativo C N H do Brasil ou pelo Portal de Serviços da Senatran, sem perder o histórico. "
    "No aplicativo e no portal dá para acompanhar infrações, penalidades e os prazos de indicação do condutor, "
    "defesa e recurso. Mantenha os dados atualizados e as notificações do aplicativo ligadas. "
    "E atenção: a adesão automática não significa desconto automático de quarenta por cento nas multas. "
    "Serviço: consulta gratuita no aplicativo C N H do Brasil, com conta gov ponto br, e no Portal de Serviços "
    "da Senatran, a partir de primeiro de janeiro. Nenhuma notificação de multa é enviada por WhatsApp ou S M S: "
    "desconfie de links suspeitos. "
    "Por Máikon Cristian, Portal LivreSom, com informações do Detran do Espírito Santo e do Detran de Mato Grosso. "
    "Narração: repórter do Portal LivreSom.")
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR",
                      "--voice","avocado_v2:melody"],input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:300]); assert x.returncode==0 and bruto.exists(),x.stderr[:400]
    assert "melody" in x.stdout
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400]; bruto.unlink()
print("audio",mp3.stat().st_size)

CARDS_CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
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
ancora="<p>Motoristas de Sombrio"
assert ancora in pagina
bloco=(cards("🚗 O que muda em 1º de janeiro de 2027",[
 ("📱 Eletrônico é o padrão","Notificações de autuação e penalidade pelo SNE, no app CNH do Brasil"),
 ("✅ Adesão automática","Cidadãos elegíveis inscritos sem precisar pedir; quem já aderiu não faz nada"),
 ("✉️ Carta vira exceção","Correios só para quem desativar o eletrônico nos canais oficiais, sem perder o histórico"),
 ("⚖️ Base legal","Art. 282-A do CTB, com a redação da Lei nº 14.440/2022"),
 ("🏛️ Quem implementa","Senatran (Ministério dos Transportes) em parceria com o Serpro")])
+cards("🧭 Serviço para o motorista",[
 ("📍 Onde consultar","App CNH do Brasil (conta gov.br) e Portal de Serviços da Senatran"),
 ("🗓️ Quando","A partir de 1º/01/2027, em todo o país"),
 ("💰 Quanto custa","Consulta gratuita"),
 ("🔔 Não perca o prazo","Dados atualizados e notificações do app ligadas: defesa, recurso e pagamento"),
 ("⚠️ Sem desconto automático","Os 40% seguem exigindo reconhecer a infração e abrir mão de defesa/recurso"),
 ("🚫 Golpe, não","Nenhuma notificação de multa chega por WhatsApp ou SMS")]))
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "TRANSITO2026-02" in pagina and "TRANSITO2026-03" in pagina and og in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
tmp=BASE/".tmp-edicao-1300-20261227"; tmp.mkdir(exist_ok=True)
(tmp/"registro.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
print("pagina",len(pagina))
