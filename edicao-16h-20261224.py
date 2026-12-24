#!/usr/bin/env python3
"""Edição regional 16h 24/12/2026: ventania Gaivota/Torres (item 763) atualizada na mesma URL do tempo."""
import json, re
from pathlib import Path
BASE = Path(__file__).resolve().parent
SLUG = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
TITULO = "Ventania forte atinge Balneário Gaivota e Torres na véspera de Natal e banhistas deixam a faixa de areia"
SUB = "Rajadas na tarde desta quinta (24) confirmam os temporais muito isolados previstos pela Defesa Civil; aviso amarelo do INMET vale até as 23h59 e a onda de calor segue até sábado (26)"
RESUMO = "Ventania forte em Balneário Gaivota e Torres na tarde da véspera de Natal fez banhistas deixarem a faixa de areia; temporais isolados seguem possíveis à noite, com aviso amarelo do INMET até as 23h59"
UPDATE = ("Atualização — 24/12/2026 hr16:00: fortes rajadas de vento atingiram Balneário Gaivota na tarde desta "
"quinta-feira (24), véspera de Natal. Vídeos de seguidores divulgados pelo Sombrio Sincero mostram a intensidade "
"da ventania e banhistas deixando a faixa de areia. O Portal Agora relatou mudança repentina do tempo no Litoral "
"Sul de Santa Catarina após o calor intenso, com nuvens escuras tomando o céu em minutos; em Torres (RS), registro "
"da tarde mostra rajadas fortes e mar agitado na Praia da Prainha. É a confirmação em campo dos temporais muito "
"isolados previstos pela Defesa Civil de Santa Catarina para a tarde e a noite de hoje (boletim das 11h30, risco "
"baixo a moderado para alagamentos pontuais, destelhamentos, danos na rede elétrica e queda de galhos e árvores). "
"O INMET mantém aviso amarelo (perigo potencial) de tempestade nesta quinta até as 23h59, novo aviso amarelo no "
"Natal (25) e aviso laranja (perigo) no sábado (26), quando a frente fria chega e a onda de calor tem pico de "
"40°C a 43°C no litoral. Serviço — onde: praia de Balneário Gaivota, Praia da Prainha em Torres e todo o Litoral "
"Sul; quando: tarde e noite desta quinta (24); como o morador se protege: com rajadas ou raios, sair da faixa de "
"areia e da água, não se abrigar debaixo de árvores e evitar estruturas soltas; emergência: Defesa Civil 199 e "
"Bombeiros 193. O Portal LivreSom atualizará esta matéria assim que a Defesa Civil divulgar novo boletim para a "
"noite de hoje e para o Natal.")
CARDS = ('<style>.pl-cards-16h{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0}'
'.pl-card-16h{border:1px solid #c3ced8;border-radius:14px;padding:14px;background:rgba(127,127,127,.08)}'
'.pl-card-16h b{display:block;font-size:1.15rem;margin-bottom:4px}.pl-card-16h span{font-size:.95rem}</style>'
'<div class="pl-cards-16h">'
'<div class="pl-card-16h"><b>Balneário Gaivota</b><span>Ventania forte na tarde de quinta (24); banhistas deixaram a faixa de areia</span></div>'
'<div class="pl-card-16h"><b>Torres (RS)</b><span>Rajadas fortes e mar agitado na Praia da Prainha</span></div>'
'<div class="pl-card-16h"><b>Até 23h59</b><span>Aviso amarelo de tempestade do INMET nesta quinta; novo aviso no Natal (25)</span></div>'
'<div class="pl-card-16h"><b>Emergência</b><span>Defesa Civil 199 · Bombeiros 193</span></div></div>')
FONTES = "".join(
 f'<li><span class="pl-fonte-titulo">{t}</span><br><a href="https://fonte.livresom.com/{s}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{s}</a></li>'
 for t, s in [
  ("Sombrio Sincero — ventania em Balneário Gaivota na tarde da véspera de Natal, 24/12/2026", "VENTO2026-01"),
  ("Portal Agora — mudança repentina do tempo no Litoral Sul de SC, 24/12/2026", "VENTO2026-02"),
  ("Torres Eu Amo Eu Cuido — rajadas fortes e mar agitado na Praia da Prainha, Torres, 24/12/2026", "VENTO2026-03")])

# noticias.json
p = BASE / "noticias.json"; data = json.loads(p.read_text())
items = data if isinstance(data, list) else data["noticias"]
x = [i for i in items if i["slug"] == SLUG][0]
old_titulo, old_sub, old_resumo = x["titulo"], x["subtitulo"], x["resumo"]
x["titulo"], x["subtitulo"], x["resumo"] = TITULO, SUB, RESUMO
x["label"] = "Clima · Sombrio e Balneário Gaivota · 24/12, 16:00"
x["fonte_nome"] = ("Sombrio Sincero, Portal Agora e Torres Eu Amo Eu Cuido, registros da tarde de 24/12; "
 "Defesa Civil de Santa Catarina, avisos nº 226/2026 (24/12 às 11h30) e nº 228/2026 (24/12 às 11h); "
 "INMET, avisos amarelos de tempestade de 24/12 e do Natal (25/12) até as 23h59 e aviso laranja de sábado (26); "
 "Climatempo, dados divulgados pelo Sombrio Sincero em 24/12 às 14h10; MET Norway")
# corpo: validade é corpo[0]; atualização nova entra logo depois
assert x["corpo"][0].startswith("⏳")
if not any(c.startswith("Atualização — 24/12/2026 hr16:00") for c in x["corpo"]):
    x["corpo"].insert(1, UPDATE)
p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")

# HTML
hp = BASE / "noticias" / f"{SLUG}.html"; h = hp.read_text()
h = h.replace(old_titulo, TITULO).replace(old_sub, SUB)
# description/resumo truncado no JSON-LD e meta: troca prefixo conhecido
h = h.replace("Sensação térmica de 42°C em Araranguá, Maracajá, Meleiro e Turvo e de 39°C em Sombrio e Balneário Gaivota nesta quinta (24), segundo dados do Climatempo divulgados pelo Sombrio Sin…", RESUMO)
h = h.replace("Sensação térmica de 42°C em Araranguá, Maracajá, Meleiro e Turvo e de 39°C em Sombrio e Balneário Gaivota nesta quinta (24), segundo dados do Climatempo divulgados pelo Sombrio Sincero; onda de calor segue até sábado", RESUMO)
h = h.replace("Clima · Sombrio e Balneário Gaivota · 24/12, 15:00", "Clima · Sombrio e Balneário Gaivota · 24/12, 16:00")
h = h.replace('"dateModified": "2026-12-24T15:00:00-03:00"', '"dateModified": "2026-12-24T16:00:00-03:00"')
h = h.replace(f"/audios/{SLUG}-v25.mp3", f"/audios/{SLUG}-v26.mp3")
if "24/12/2026 hr16:00" not in h:
    anchor = "<p>Atualização — 24/12/2026 hr15:00:"
    assert anchor in h
    h = h.replace(anchor, f"<p>{UPDATE}</p>\n        {CARDS}\n        {anchor}", 1)
if "VENTO2026-01" not in h:
    h = h.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + FONTES, 1)
hp.write_text(h)
# travas
for bad in ["Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div", "&lt;h2"]:
    assert bad not in h, bad
assert h.count('name="portal:audio"') == 1
print("ok", len(h))
