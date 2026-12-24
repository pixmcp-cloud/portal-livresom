#!/usr/bin/env python3
"""Edição regional 17h 24/12/2026: danos da ventania (item 764) na mesma URL do tempo."""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent
SLUG = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
TITULO = "Ventania derruba dois postes em Araranguá e tenda de piscina em Sombrio; nuvem prateleira avança sobre Balneário Gaivota"
SUB = "Danos da tarde desta quinta (24), véspera de Natal, sem feridos nos registros divulgados; aviso amarelo do INMET vale até as 23h59 e temporais isolados seguem possíveis à noite"
RESUMO = "Ventania da tarde da véspera de Natal derrubou dois postes em Araranguá e uma tenda de piscina em Sombrio, sem feridos nos registros divulgados; nuvem prateleira avançou sobre Balneário Gaivota"
UPDATE = ("Atualização — 24/12/2026 hr17:00: a ventania da tarde desta quinta-feira (24), véspera de Natal, deixou "
"danos na região. Em Araranguá, dois postes caíram na Rua Prefeito Walter Belinzoni, nas proximidades da Autoprosul, "
"pouco antes das 15h, sem informação sobre feridos até a divulgação do Portal Agora. Em Sombrio, uma rajada derrubou "
"a tenda montada sobre a piscina de uma casa; crianças que estavam no quintal correram para dentro e ninguém se "
"feriu, segundo o Sombrio Sincero, que também divulgou um redemoinho filmado por seguidor na cidade. Em Balneário "
"Gaivota, uma nuvem prateleira avançou sobre a praia e uma formação circular de nuvens foi registrada na comunidade "
"de Lagoa de Fora; em Araranguá, moradores registraram tempestade de areia na comunidade de Sanga da Toca II. É o "
"desdobramento em campo dos temporais muito isolados previstos pela Defesa Civil de Santa Catarina para a tarde e a "
"noite de hoje (boletim das 11h30, risco baixo a moderado para alagamentos pontuais, destelhamentos, danos na rede "
"elétrica e queda de galhos e árvores). O INMET mantém aviso amarelo (perigo potencial) de tempestade nesta quinta "
"até as 23h59, novo aviso amarelo no Natal (25) e aviso laranja (perigo) no sábado (26). Serviço — onde: Rua "
"Prefeito Walter Belinzoni e Sanga da Toca II, em Araranguá; casa em Sombrio; praia e Lagoa de Fora, em Balneário "
"Gaivota; quando: tarde desta quinta (24), postes pouco antes das 15h; como o morador se protege: não se aproximar "
"de poste ou fio caído, recolher objetos soltos do quintal e sair da água e da faixa de areia com rajadas ou raios; "
"emergência: Defesa Civil 199 e Bombeiros 193. O Portal LivreSom atualizará esta matéria assim que a Prefeitura de "
"Araranguá ou a Defesa Civil confirmarem interdição da rua, falta de energia e o balanço de danos.")
CARDS = ('<style>.pl-cards-17h{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0}'
'.pl-card-17h{border:1px solid #c3ced8;border-radius:14px;padding:14px;background:rgba(127,127,127,.08)}'
'.pl-card-17h b{display:block;font-size:1.15rem;margin-bottom:4px}.pl-card-17h span{font-size:.95rem}</style>'
'<div class="pl-cards-17h">'
'<div class="pl-card-17h"><b>Araranguá</b><span>Dois postes caíram na Rua Prefeito Walter Belinzoni, perto da Autoprosul, pouco antes das 15h</span></div>'
'<div class="pl-card-17h"><b>Sombrio</b><span>Rajada derrubou tenda de piscina de uma casa; crianças correram para dentro e ninguém se feriu</span></div>'
'<div class="pl-card-17h"><b>Balneário Gaivota</b><span>Nuvem prateleira avançou sobre a praia; formação circular registrada na Lagoa de Fora</span></div>'
'<div class="pl-card-17h"><b>Até 23h59</b><span>Aviso amarelo de tempestade do INMET nesta quinta · Defesa Civil 199 · Bombeiros 193</span></div></div>')
FONTES = "".join(
 f'<li><span class="pl-fonte-titulo">{t}</span><br><a href="https://fonte.livresom.com/{s}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{s}</a></li>'
 for t, s in [
  ("Portal Agora — dois postes caem na Rua Prefeito Walter Belinzoni, em Araranguá, 24/12/2026", "VENTO2026-04"),
  ("Sombrio Sincero — rajada derruba tenda de piscina em Sombrio, sem feridos, 24/12/2026", "VENTO2026-05"),
  ("2Linhas — nuvem prateleira avança sobre a praia de Balneário Gaivota, 24/12/2026", "VENTO2026-06"),
  ("Gaiva TV — formação circular de nuvens na Lagoa de Fora, Balneário Gaivota, 24/12/2026", "VENTO2026-07")])

p = BASE / "noticias.json"; data = json.loads(p.read_text())
items = data if isinstance(data, list) else data["noticias"]
x = [i for i in items if i["slug"] == SLUG][0]
old_titulo, old_sub, old_resumo = x["titulo"], x["subtitulo"], x["resumo"]
x["titulo"], x["subtitulo"], x["resumo"] = TITULO, SUB, RESUMO
x["label"] = "Clima · Sombrio e Balneário Gaivota · 24/12, 17:00"
x["fonte_nome"] = ("Portal Agora, Sombrio Sincero, 2Linhas e Gaiva TV, registros da tarde de 24/12; "
 "Defesa Civil de Santa Catarina, avisos nº 226/2026 (24/12 às 11h30) e nº 228/2026 (24/12 às 11h); "
 "INMET, avisos amarelos de tempestade de 24/12 e do Natal (25/12) até as 23h59 e aviso laranja de sábado (26); "
 "Climatempo, dados divulgados pelo Sombrio Sincero em 24/12 às 14h10; MET Norway")
assert x["corpo"][0].startswith("⏳")
if not any(c.startswith("Atualização — 24/12/2026 hr17:00") for c in x["corpo"]):
    x["corpo"].insert(1, UPDATE)
p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")

hp = BASE / "noticias" / f"{SLUG}.html"; h = hp.read_text()
h = h.replace(old_titulo, TITULO).replace(old_sub, SUB).replace(old_resumo, RESUMO)
h = h.replace("Clima · Sombrio e Balneário Gaivota · 24/12, 16:00", "Clima · Sombrio e Balneário Gaivota · 24/12, 17:00")
h = h.replace('"dateModified": "2026-12-24T16:00:00-03:00"', '"dateModified": "2026-12-24T17:00:00-03:00"')
h = h.replace(f"/audios/{SLUG}-v26.mp3", f"/audios/{SLUG}-v27.mp3")
if "Atualização — 24/12/2026 hr17:00" not in h:
    anchor = "<p>Atualização — 24/12/2026 hr16:00:"
    assert anchor in h
    h = h.replace(anchor, f"<p>{UPDATE}</p>\n        {CARDS}\n        {anchor}", 1)
if "VENTO2026-04" not in h:
    h = h.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + FONTES, 1)
hp.write_text(h)
for bad in ["Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div", "&lt;h2"]:
    assert bad not in h, bad
assert h.count('name="portal:audio"') == 1
assert "hr17:00" in h and "VENTO2026-07" in h
print("ok", len(h))
