#!/usr/bin/env python3
"""Edição 14h 27/12/2026: (1) Lotofácil 3864 — aposta de Passo de Torres
acerta os 15 números (dados da Caixa); (2) atualização/correção na MESMA
URL de Jacinto Machado — inscrições dos cargos não suspensos encerram hoje
às 18h na Legalle, 39 vagas + CR, e correção do alcance da suspensão do
Edital 03/2026 (parcial por lista de cargos)."""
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

CARDS_CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,itens):
    c=CARDS_CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b,s in itens: c+=f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c+'</div>'

def narrar(texto, voz, destino):
    if destino.exists():
        print("audio existe", destino.name); return
    bruto = destino.with_name(".bruto-"+destino.name)
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin",
                        "--language","pt_BR","--voice",voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode==0 and bruto.exists(), x.stderr[:400]
    assert voz.split(":")[-1] in x.stdout, x.stdout[:400]
    y = subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto),str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode==0, y.stderr[:400]; bruto.unlink()
    print("audio", destino.name, destino.stat().st_size)

# ---------- 1) Lotofácil Passo de Torres (matéria nova) ----------
slug="passo-de-torres-lotofacil-3864-aposta-15-numeros-485-mil-27-dezembro"
src=Image.open(BASE/".tmp-edicao-1400-20261227/passo-src.jpg").convert("RGB")
capa="passo-de-torres-lotofacil-3864-molhes-20261227-limpo.webp"
timbra(inteiro_blur(src,1200,675)).save(BASE/"images"/capa,quality=84)
og="passo-de-torres-lotofacil-3864-molhes-20261227-og-limpo.jpg"
Image.open(BASE/"images"/capa).convert("RGB").crop((0,22,1200,652)).save(BASE/"images"/og,quality=88)
print(capa,(BASE/"images"/capa).stat().st_size)

corpo=[
"Uma aposta registrada em Passo de Torres acertou os 15 números do concurso 3864 da Lotofácil, sorteado neste domingo (27), e vai receber R$ 485.879,88, segundo os dados da Caixa Econômica Federal. O jogo vencedor é uma aposta simples, de 15 dezenas, feita pelos canais eletrônicos das Loterias Caixa.",
"Ao todo, três apostas dividiram o prêmio principal de R$ 1.457.639,64: além da de Passo de Torres, acertaram os 15 números um jogo de Ipiaú, na Bahia, também pelos canais eletrônicos, e um jogo presencial registrado em uma lotérica da capital paulista. Cada uma recebe R$ 485.879,88.",
"As dezenas sorteadas no concurso 3864 foram 01, 02, 04, 05, 06, 07, 08, 10, 11, 12, 18, 19, 20, 22 e 23. O sorteio foi realizado no Espaço da Sorte, em São Paulo, e a arrecadação do concurso chegou a R$ 19.243.826,00, conforme a Caixa.",
"Nas demais faixas, 230 apostas acertaram 14 números e levam R$ 1.898,34 cada uma; 7.009 jogos fizeram 13 pontos, com prêmio de R$ 35,00; 82.428 apostas acertaram 12 números, com R$ 14,00; e 466.129 jogos fizeram 11 pontos, com R$ 7,00.",
"Serviço — quem fez aposta neste concurso deve conferir o bilhete ou o comprovante digital nos canais oficiais das Loterias Caixa. Prêmios de loteria prescrevem em 90 dias contados da data do sorteio, conforme as regras da Caixa. O próximo concurso da Lotofácil, o 3865, está previsto para esta segunda-feira (28), com prêmio estimado em R$ 2 milhões.",
"Por Maikon Cristian — Portal LivreSom, com informações da Caixa Econômica Federal. Narração: repórter do Portal LivreSom.",
]
art={"slug":slug,
"titulo":"Passo de Torres: aposta acerta os 15 números da Lotofácil 3864 e leva R$ 485,8 mil neste domingo (27)",
"subtitulo":"Jogo simples feito pelos canais eletrônicos dividiu o prêmio principal com apostas de Ipiaú (BA) e São Paulo (SP); dezenas sorteadas foram 01, 02, 04, 05, 06, 07, 08, 10, 11, 12, 18, 19, 20, 22 e 23",
"resumo":"Aposta simples registrada em Passo de Torres acertou os 15 números da Lotofácil 3864, sorteada neste domingo (27), e recebe R$ 485.879,88, segundo a Caixa",
"cidade":"Passo de Torres","cidade_key":"passo-de-torres","cidades_keys":["passo-de-torres"],
"categoria":"Curiosidades","categoria_key":"curiosidades","data":"2026-12-27","hora":"14:00",
"imagem":capa,"img_w":1200,"img_h":675,
"imagem_credito":"Foto: Curta Litoral SC — passarela e molhes de Passo de Torres",
"imagem_tipo":"foto","img_alt":"Passarela de madeira e molhes na foz do rio Mampituba, em Passo de Torres, em dia de céu azul",
"fonte_nome":"Caixa Econômica Federal — resultado do concurso 3864 da Lotofácil, 27/12/2026",
"fontes":[{"titulo":"Caixa Econômica Federal — Lotofácil, resultado do concurso 3864 (27/12/2026)","slug_curto":"LOTERIA2026-01"}],
"fonte_url":"","destaque":False,"secao":"grid","ordem":0,
"label":"Curiosidades · Passo de Torres · 27/12, 14:00","data_cat":"","data_city":"",
"autor":"Maikon Cristian","audio":slug+".mp3","corpo":corpo}

texto_tts=("Passo de Torres: aposta acerta os quinze números da Lotofácil e leva quatrocentos e oitenta e cinco mil reais. "
"Por Máikon Cristian. "
"Uma aposta registrada em Passo de Torres acertou os quinze números do concurso três mil oitocentos e sessenta e quatro da Lotofácil, "
"sorteado neste domingo, dia vinte e sete, e vai receber quatrocentos e oitenta e cinco mil, oitocentos e setenta e nove reais e oitenta e oito centavos, "
"segundo os dados da Caixa Econômica Federal. O jogo vencedor é uma aposta simples, de quinze dezenas, feita pelos canais eletrônicos das Loterias Caixa. "
"Ao todo, três apostas dividiram o prêmio principal: além da de Passo de Torres, acertaram um jogo de Ipiaú, na Bahia, e um jogo presencial de São Paulo. "
"As dezenas sorteadas foram: zero um, zero dois, zero quatro, zero cinco, zero seis, zero sete, zero oito, dez, onze, doze, dezoito, dezenove, vinte, vinte e dois e vinte e três. "
"Nas demais faixas, duzentas e trinta apostas acertaram quatorze números e levam mil oitocentos e noventa e oito reais e trinta e quatro centavos cada uma. "
"Quem fez aposta neste concurso deve conferir o bilhete ou o comprovante digital nos canais oficiais das Loterias Caixa. "
"Os prêmios prescrevem em noventa dias contados da data do sorteio. "
"Por Máikon Cristian, Portal LivreSom, com informações da Caixa Econômica Federal. Narração: repórter do Portal LivreSom.")
narrar(texto_tts,"avocado_v2:vd3_qvd_04433",BASE/"audios"/art["audio"])

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
pagina=gp.render_artigo(art,[art]+dados)
ancora="<p>Uma aposta registrada em Passo de Torres"
assert ancora in pagina
bloco=cards("🍀 Lotofácil 3864 — o prêmio de Passo de Torres",[
 ("💰 R$ 485.879,88","Valor que a aposta de Passo de Torres recebe pelos 15 acertos"),
 ("🎯 Aposta simples","Jogo de 15 dezenas registrado pelos canais eletrônicos das Loterias Caixa"),
 ("🔢 Dezenas sorteadas","01 · 02 · 04 · 05 · 06 · 07 · 08 · 10 · 11 · 12 · 18 · 19 · 20 · 22 · 23"),
 ("🏆 Prêmio dividido","Três apostas acertaram os 15 números: Passo de Torres (SC), Ipiaú (BA) e São Paulo (SP)"),
 ("🗓️ Sorteio","Domingo, 27/12/2026, no Espaço da Sorte, em São Paulo (Caixa)"),
 ("⏳ Confira o bilhete","Prêmios prescrevem em 90 dias da data do sorteio, pelas regras da Caixa")])
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('<meta property="og:image:height" content="675">','<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
assert "LOTERIA2026-01" in pagina and og in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
tmp=BASE/".tmp-edicao-1400-20261227"; tmp.mkdir(exist_ok=True)
(tmp/"registro.json").write_text(json.dumps(art,ensure_ascii=False,indent=2),encoding="utf-8")
print("pagina lotofacil",len(pagina))

# ---------- 2) Jacinto Machado: atualização + correção na mesma URL ----------
jslug="jacinto-machado-processo-seletivo-94-vagas-inscricoes-27-dezembro"
jpath=BASE/"noticias"/f"{jslug}.html"
html=jpath.read_text(encoding="utf-8")

atualizacao=("Atualização e correção — 27/12/2026 hr14:00: as inscrições dos cargos não suspensos dos processos "
"seletivos da Prefeitura de Jacinto Machado encerram hoje, domingo (27), às 18h, exclusivamente pelo site da "
"Legalle Concursos. Restam 39 vagas imediatas, mais cadastro reserva, com salários de R$ 2.216,64 a "
"R$ 16.707,51 nos cargos que seguem abertos; conforme o cronograma dos editais, a taxa é de R$ 80,00 para os "
"cargos de níveis fundamental, médio e técnico e de R$ 100,00 para os de nível superior, com pagamento até "
"segunda-feira (28), e a prova teórico-objetiva está prevista para 9 de janeiro de 2027. Correção: a suspensão "
"judicial do Edital nº 03/2026 é parcial, por lista de cargos — seguem abertos, além de Assistente Social e "
"Médico Veterinário, cargos como Agente de Regulação, Auxiliar de Farmácia, Educador Físico, Enfermeiro, "
"Farmacêutico, Fiscal Sanitário, Fisioterapeuta, Fonoaudiólogo, Médico e especialidades, Motorista da Saúde, "
"Nutricionista, Odontólogo, Psicólogo, Técnico Bucal e Técnico de Enfermagem, conforme a lista vigente da "
"banca. No Edital nº 02/2026, a suspensão atinge Agente Comunitário de Saúde e Agente de Combate a Endemias, "
"e seguem abertos Enfermeiro, Médico e Técnico de Enfermagem da Saúde e da Família. O Edital nº 04/2026 segue "
"suspenso integralmente, e o Edital nº 01/2026, da Educação, fora da suspensão. Antes de pagar a taxa, confira "
"se o seu cargo está na lista vigente da Legalle Concursos. Serviço — onde: site da Legalle Concursos; quando: "
"inscrições até hoje, 27 de dezembro, às 18h, pagamento até 28 de dezembro e prova prevista para 9 de janeiro "
"de 2027; quanto: R$ 80,00 a R$ 100,00, conforme o nível do cargo.")

bloco_j=cards("⏰ Últimas horas — inscrições até hoje (27), às 18h",[
 ("🗓️ Prazo final","Hoje, domingo, 27/12, às 18h (Brasília), só pelo site da Legalle Concursos"),
 ("💼 39 vagas + cadastro reserva","É o que resta aberto dos 94 cargos originais, após a suspensão judicial parcial"),
 ("💰 Salários","De R$ 2.216,64 a R$ 16.707,51 nos cargos que seguem abertos"),
 ("🧾 Taxa e pagamento","R$ 80,00 (fundamental/médio/técnico) a R$ 100,00 (superior), pagamento até 28/12"),
 ("📝 Prova","Teórico-objetiva prevista para 9 de janeiro de 2027, conforme o cronograma dos editais"),
 ("⚠️ Confira o cargo","Edital 04 suspenso integralmente; 02 e 03 com suspensão parcial por lista de cargos")])

# corrige o card do Edital 03 e a caixa de validade
html=html.replace("<span>Suspenso, exceto Assistente Social e Médico Veterinário</span>",
                  "<span>Suspensão parcial por lista de cargos — vários cargos seguem abertos, confira na Legalle</span>")
html=html.replace("suspensão judicial dos editais nº 02 (parcial), 03 (exceto Assistente Social e Médico Veterinário) e 04/2026 (integral)",
                  "suspensão judicial parcial dos editais nº 02 e 03/2026 (por lista de cargos) e integral do 04/2026")
# insere atualização logo após a caixa de validade
ancora_j='<style>.pl-servico-cards'
assert ancora_j in html
html=html.replace(ancora_j, bloco_j+f"<p>{atualizacao}</p>"+ancora_j,1)
# áudio novo -v3 só com a atualização
html=html.replace(f'/audios/{jslug}-v2.mp3', f'/audios/{jslug}-v3.mp3')
html=html.replace('"dateModified": "2026-12-14T15:00:00-03:00"',
                  '"dateModified": "2026-12-27T14:00:00-03:00"')
# bloco Fontes no fim (antes do fechamento do corpo, após a assinatura)
fontes_j=('<style>.pl-fontes{margin:22px 0 6px;padding:14px 16px;border:1px solid #c3ced8;border-radius:14px}'
 '.pl-fontes-titulo{font-size:1.05rem;margin:0 0 8px}.pl-fontes-lista{margin:0;padding-left:18px}'
 '.pl-fontes-lista li{margin:6px 0}.pl-fontes-lista a{word-break:break-all}</style>'
 '<section class="pl-fontes" aria-label="Fontes"><h2 class="pl-fontes-titulo">Fontes</h2><ul class="pl-fontes-lista">'
 '<li><span class="pl-fonte-titulo">Legalle Concursos — Processo Seletivo 01, 02, 03 e 04/2026 de Jacinto Machado (inscrições até 27/12, às 18h)</span><br>'
 '<a href="https://fonte.livresom.com/SELETIVO2026-01" target="_blank" rel="nofollow noopener">fonte.livresom.com/SELETIVO2026-01</a></li>'
 '<li><span class="pl-fonte-titulo">Diário Oficial dos Municípios/SC — comunicado oficial de suspensão, 18/12/2026</span><br>'
 '<a href="https://fonte.livresom.com/SELETIVO2026-02" target="_blank" rel="nofollow noopener">fonte.livresom.com/SELETIVO2026-02</a></li>'
 '</ul></section>')
if "SELETIVO2026-01" not in html:
    marca='<p class="source fonte-box">'
    assert marca in html
    html=html.replace(marca, fontes_j+marca,1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in html,marca
assert html.count('name="portal:audio"')==1
jpath.write_text(html,encoding="utf-8")
print("pagina jacinto atualizada",len(html))

texto_j=("Atualização de Jacinto Machado: inscrições dos processos seletivos encerram hoje, às dezoito horas. "
"Por Máikon Cristian. "
"As inscrições dos cargos não suspensos dos processos seletivos da Prefeitura de Jacinto Machado encerram hoje, domingo, dia vinte e sete, "
"às dezoito horas, exclusivamente pelo site da Legalle Concursos. Restam trinta e nove vagas imediatas, mais cadastro reserva, "
"com salários de dois mil duzentos e dezesseis reais e sessenta e quatro centavos a dezesseis mil setecentos e sete reais e cinquenta e um centavos. "
"Conforme o cronograma dos editais, a taxa é de oitenta reais para os cargos de níveis fundamental, médio e técnico, "
"e de cem reais para os de nível superior, com pagamento até segunda-feira, dia vinte e oito. A prova está prevista para nove de janeiro de dois mil e vinte e sete. "
"Correção importante: a suspensão judicial do Edital número três é parcial, por lista de cargos. Seguem abertos, além de Assistente Social e Médico Veterinário, "
"cargos como Enfermeiro, Farmacêutico, Fisioterapeuta, Médico e especialidades, Nutricionista, Odontólogo e Psicólogo. "
"No Edital número dois, seguem abertos Enfermeiro, Médico e Técnico de Enfermagem da Saúde e da Família. "
"O Edital número quatro segue suspenso integralmente, e o Edital número um, da Educação, fora da suspensão. "
"Antes de pagar a taxa, confira se o seu cargo está na lista vigente da Legalle Concursos. "
"Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Jacinto Machado, do Diário Oficial dos Municípios e da Legalle Concursos. "
"Narração: repórter do Portal LivreSom.")
narrar(texto_j,"avocado_v2:vdc_5723_pt_br_2324b424",BASE/"audios"/f"{jslug}-v3.mp3")
(tmp/"jacinto-atualizacao.json").write_text(json.dumps(
    {"slug":jslug,"atualizacao":atualizacao,"audio":f"{jslug}-v3.mp3"},ensure_ascii=False,indent=2),encoding="utf-8")
print("ok edicao 1400 materia+atualizacao")
