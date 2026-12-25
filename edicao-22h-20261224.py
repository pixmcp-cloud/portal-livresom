#!/usr/bin/env python3
"""Edição regional 22h 24/12/2026: item 773 (Prefeitura de Torres sem
internet/telefone) + nota meteorológica Defesa Civil SC 24/12, na mesma
URL do tempo."""
import json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
SLUG = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"

def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'
def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2"):
        assert marca not in pagina, (slug, marca)
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

for slug_curto, titulo_f, url_f in [
 ("VENTO2026-13", "Prefeitura de Torres — pontos da prefeitura sem internet e momentaneamente sem telefone na noite de 24/12/2026",
  "https://www.instagram.com/stories/prefeituratorres/4059541539914060726"),
 ("TEMPO2026-06", "Defesa Civil de Santa Catarina — nota meteorológica de 24/12/2026: rajadas de 70 a 80 km/h entre Balneário Gaivota e Criciúma",
  "https://defesacivil.sc.gov.br/nota-meteorologica-sdc-sc-24-12-temporais-e-rajadas-de-vento-marcam-a-vespera-de-natal-em-santa-catarina/"),
]:
    r = subprocess.run(["python3", str(BASE/"tools/fonte_curta.py"), "registrar", slug_curto, titulo_f, url_f, SLUG],
                       capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
x = {d["slug"]: d for d in dados}[SLUG]

TITULO = "Ventania deixa mais de cinco bairros de Balneário Gaivota sem energia e Prefeitura de Torres fica sem internet e telefone na noite de Natal"
SUB = "Rajadas de 70 a 80 km/h foram registradas entre Balneário Gaivota e Criciúma, segundo a Defesa Civil de Santa Catarina; em Torres, quem precisa de ajuda deve ligar para o 153"
RESUMO = "Mais de cinco bairros da Gaivota sem energia após a ventania e Prefeitura de Torres sem internet e telefone na noite de Natal; rajadas de 70 a 80 km/h entre Gaivota e Criciúma"
UPDATE = ("Atualização — 24/12/2026 hr22:00: a Prefeitura de Torres informou na noite desta quinta-feira (24), véspera de Natal, "
"que, por motivos de força maior, está sem internet nos pontos da prefeitura e momentaneamente sem telefone, e que retornará "
"em breve. O aviso, divulgado às 20h31, não informa a causa nem a previsão de normalização dos canais. É um desdobramento da "
"noite do vendaval em Torres, onde o Plano de Contingência Municipal foi acionado à tarde, com equipes da Defesa Civil e da "
"Guarda Municipal mobilizadas; quem precisar de auxílio deve ligar para o 153, informar o endereço e descrever a ocorrência. "
"Em Santa Catarina, a Defesa Civil estadual divulgou nesta quinta a nota meteorológica do dia: as estações de monitoramento "
"registraram rajadas de vento entre 70 e 80 quilômetros por hora na região entre Balneário Gaivota e Criciúma, e as "
"temperaturas atingiram a marca dos 40 graus no estado sob a onda de calor. Em Araranguá, a nuvem de areia observada em áreas "
"do município pode ter sido formada por uma frente de rajada, quando o ar mais frio desce das nuvens de tempestade e se espalha "
"ao atingir o solo, levantando a areia seca, segundo o órgão. Serviço — onde: mais de cinco bairros de Balneário Gaivota sem "
"energia e pontos da Prefeitura de Torres sem internet e telefone; quando: noite desta quinta (24); como o morador se protege: "
"não se aproximar de fio caído ou rompido e redobrar o cuidado ao circular; em Torres, ajuda pelo telefone 153, informando "
"endereço e ocorrência; ocorrências na rede elétrica: Celesc pelo 0800 048 0196 ou pelo aplicativo; emergência: Bombeiros 193 "
"e Defesa Civil 199. O aviso amarelo (perigo potencial) de tempestade do Instituto Nacional de Meteorologia (INMET) segue "
"válido nesta quinta até as 23h59, com novo aviso amarelo no Natal (25) e aviso laranja (perigo) no sábado (26). O Portal "
"LivreSom atualizará esta matéria assim que houver confirmação da normalização da energia na Gaivota, do retorno da internet e "
"do telefone da Prefeitura de Torres e do balanço de famílias atingidas.")

old_titulo, old_sub, old_resumo = x["titulo"], x["subtitulo"], x["resumo"]
x["titulo"], x["subtitulo"], x["resumo"] = TITULO, SUB, RESUMO
x["label"] = "Clima · Sombrio e Balneário Gaivota · 24/12, 22:00"
x["fonte_nome"] = ("Prefeitura de Torres, aviso de pontos sem internet e momentaneamente sem telefone, 24/12 às 20h31; "
 "Defesa Civil de Santa Catarina, nota meteorológica de 24/12 com rajadas de 70 a 80 km/h entre Balneário Gaivota e Criciúma; "
 "Gaivota em Foco, mais de cinco bairros de Balneário Gaivota sem energia após a ventania, 24/12; "
 "prefeito de Torres, Delci Dimer, Plano de Contingência Municipal em execução e ajuda pelo 153, 24/12; "
 "Defesa Civil de Santa Catarina, aviso nº 227/2026 de 24/12 às 19h35 sobre temporais no sábado (26); "
 "Gaivota em Foco, fio de alta tensão rompido na Terceira Avenida, 24/12 às 17h34; "
 "Celesc, nota sobre a ventania e unidades sem energia no Sul, divulgada pelo News Total em 24/12; "
 "2Linhas, ocorrências registradas pelo Corpo de Bombeiros Militar, 24/12 às 16h39; "
 "Corpo de Bombeiros Militar, 17º Batalhão, mobilização em Araranguá e região, 24/12 às 17h03; "
 "Portal Agora, Sombrio Sincero, 2Linhas e Gaiva TV, registros da tarde de 24/12; "
 "Defesa Civil de Santa Catarina, avisos nº 226/2026 (24/12 às 11h30) e nº 228/2026 (24/12 às 11h); "
 "INMET, avisos amarelos de tempestade de 24/12 e do Natal (25/12) até as 23h59 e aviso laranja de sábado (26); "
 "Climatempo, dados divulgados pelo Sombrio Sincero em 24/12 às 14h10; MET Norway")
assert x["corpo"][0].startswith("⏳")
if not any(c.startswith("Atualização — 24/12/2026 hr22:00") for c in x["corpo"]):
    x["corpo"].insert(1, UPDATE)

narr = ("Ventania deixa mais de cinco bairros de Balneário Gaivota sem energia e a Prefeitura de Torres fica sem internet e "
"telefone na noite de Natal. Atualização das vinte e duas horas desta quinta-feira, vinte e quatro de dezembro, véspera de "
"Natal. A Prefeitura de Torres informou nesta noite que, por motivos de força maior, está sem internet nos pontos da prefeitura "
"e momentaneamente sem telefone, e que retornará em breve. O aviso não informa a causa nem a previsão de normalização. Em "
"Torres, o Plano de Contingência Municipal segue em execução após o vendaval, e quem precisar de auxílio deve ligar para o um "
"cinco três, informar o endereço e descrever a ocorrência. Em Santa Catarina, a Defesa Civil estadual registrou rajadas de "
"vento entre setenta e oitenta quilômetros por hora na região entre Balneário Gaivota e Criciúma, e as temperaturas atingiram "
"a marca dos quarenta graus no estado. Em Araranguá, a nuvem de areia pode ter sido formada por uma frente de rajada, segundo o "
"órgão. Serviço: não se aproxime de fio caído ou rompido. Ocorrências na rede elétrica podem ser registradas na Celesc pelo "
"zero oitocentos, zero quarenta e oito, zero um nove seis, ou pelo aplicativo da companhia. Em emergência, ligue um nove três, "
"dos Bombeiros, ou um nove nove, da Defesa Civil. O Instituto Nacional de Meteorologia, o I N M E T, mantém aviso amarelo de "
"tempestade nesta quinta até as vinte e três horas e cinquenta e nove minutos, novo aviso amarelo no Natal e aviso laranja no "
"sábado. Narração: repórter do Portal LivreSom.")
(BASE / "narracao-tempo-22h-20261224.txt").write_text(narr + "\n", encoding="utf-8")
audio(f"{SLUG}-v31.mp3", narr, "avocado_v2:vdc_5723")  # Clima Solemn Pillar

hp = BASE / "noticias" / f"{SLUG}.html"; h = hp.read_text(encoding="utf-8")
h = h.replace(old_titulo, TITULO).replace(old_sub, SUB).replace(old_resumo, RESUMO)
h = h.replace("Clima · Sombrio e Balneário Gaivota · 24/12, 20:00", "Clima · Sombrio e Balneário Gaivota · 24/12, 22:00")
h = h.replace('"dateModified": "2026-12-24T20:00:00-03:00"', '"dateModified": "2026-12-24T22:00:00-03:00"')
h = h.replace(f"/audios/{SLUG}-v30.mp3", f"/audios/{SLUG}-v31.mp3")
CARDS22 = cards("🌪️ Ventania na noite de Natal — o que se sabe às 22h", [
 ("📍 Gaivota sem energia", "Mais de cinco bairros sem luz após rompimentos de fios e quedas de postes; equipes da Celesc trabalham no restabelecimento"),
 ("💨 Rajadas de 70 a 80 km/h", "Registradas entre Balneário Gaivota e Criciúma, segundo a Defesa Civil de Santa Catarina"),
 ("🏛️ Prefeitura de Torres", "Pontos da prefeitura sem internet e momentaneamente sem telefone na noite desta quinta (24), por motivos de força maior"),
 ("📞 Ajuda em Torres: 153", "Informe o endereço e descreva a ocorrência; Plano de Contingência Municipal em execução após o vendaval"),
 ("📞 Celesc 0800 048 0196", "Registro de ocorrências na rede elétrica, também pelo aplicativo da companhia"),
 ("🚨 Emergência 193 · 199", "Bombeiros e Defesa Civil; nunca se aproxime de fio caído ou rompido"),
])
if "Atualização — 24/12/2026 hr22:00" not in h:
    anchor = "<p>Atualização — 24/12/2026 hr20:00:"
    assert anchor in h
    h = h.replace(anchor, f"<p>{UPDATE}</p>\n        {CARDS22}\n        {anchor}", 1)
FONTES22 = "".join(
 f'<li><span class="pl-fonte-titulo">{t}</span><br><a href="https://fonte.livresom.com/{s}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{s}</a></li>'
 for t, s in [
  ("Prefeitura de Torres — pontos da prefeitura sem internet e momentaneamente sem telefone na noite de 24/12/2026", "VENTO2026-13"),
  ("Defesa Civil de Santa Catarina — nota meteorológica de 24/12/2026: rajadas de 70 a 80 km/h entre Balneário Gaivota e Criciúma", "TEMPO2026-06")])
if "VENTO2026-13" not in h:
    h = h.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + FONTES22, 1)
travas(h, SLUG)
assert "hr22:00" in h and "TEMPO2026-06" in h and f"{SLUG}-v31.mp3" in h
hp.write_text(h, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("tempo atualizado 22h", len(h), "noticias", len(dados))
