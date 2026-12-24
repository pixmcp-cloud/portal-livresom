#!/usr/bin/env python3
"""Edição regional 18h 24/12/2026: novas ocorrências da ventania (item 767) na mesma URL do tempo + prazo Chegue Cedo (768) em Shows/Agenda."""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent
SLUG = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
TITULO = "Ventania derruba postes na Guarita, em Sombrio, destelha casa em Passo de Torres e põe fogo em poste no Centro de Balneário Gaivota"
SUB = "Novas ocorrências da tarde desta quinta (24), véspera de Natal, registradas pelo Corpo de Bombeiros Militar; informações preliminares, sem confirmação de feridos, e aviso amarelo do INMET até as 23h59"
RESUMO = "Ventania da véspera de Natal derrubou postes na Guarita, em Sombrio, destelhou casa com idosos e pessoa cadeirante em Passo de Torres e pôs fogo em poste no Centro de Balneário Gaivota"
UPDATE = ("Atualização — 24/12/2026 hr18:00: o forte vento da tarde desta quinta-feira (24), véspera de Natal, "
"provocou novas ocorrências na região, registradas pelo Corpo de Bombeiros Militar e divulgadas pelo 2Linhas às "
"16h39. Em Sombrio, houve queda de postes no bairro Guarita. Em Passo de Torres, uma residência foi destelhada "
"na comunidade de Rosa do Mar, onde estavam idosos e uma pessoa cadeirante. Em Balneário Gaivota, um poste pegou "
"fogo e deixou fiação solta sobre a via pública na Rua Antônio Reinaldo de Souza, no Centro. As informações são "
"preliminares e, até esta atualização, não havia confirmação de feridos. Às 17h03, o 17º Batalhão de Bombeiros "
"Militar informou que as guarnições seguem mobilizadas em Araranguá e região, removendo árvores e eliminando "
"riscos provocados pelo vendaval. Serviço — onde: bairro Guarita, em Sombrio; comunidade de Rosa do Mar, em "
"Passo de Torres; Rua Antônio Reinaldo de Souza, no Centro de Balneário Gaivota; e Araranguá e região; quando: "
"tarde desta quinta (24), ocorrências divulgadas às 16h39 e mobilização confirmada às 17h03; como o morador se "
"protege: não tocar em fiação caída ou solta, manter distância de postes e árvores e sair da água e da faixa de "
"areia com rajadas ou raios; emergência: Bombeiros 193 e Defesa Civil 199. O aviso amarelo (perigo potencial) de "
"tempestade do Instituto Nacional de Meteorologia (INMET) segue válido nesta quinta até as 23h59, com novo aviso "
"amarelo no Natal (25) e aviso laranja (perigo) no sábado (26). O Portal LivreSom atualizará esta matéria assim "
"que houver confirmação de feridos, moradores desabrigados ou desalojados, ruas interditadas e falta de energia.")
CARDS = ('<style>.pl-cards-18h{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0}'
'.pl-card-18h{border:1px solid #c3ced8;border-radius:14px;padding:14px;background:rgba(127,127,127,.08)}'
'.pl-card-18h b{display:block;font-size:1.15rem;margin-bottom:4px}.pl-card-18h span{font-size:.95rem}</style>'
'<div class="pl-cards-18h">'
'<div class="pl-card-18h"><b>Sombrio</b><span>Queda de postes no bairro Guarita na tarde desta quinta (24)</span></div>'
'<div class="pl-card-18h"><b>Passo de Torres</b><span>Casa destelhada na Rosa do Mar, onde estavam idosos e uma pessoa cadeirante</span></div>'
'<div class="pl-card-18h"><b>Balneário Gaivota</b><span>Fogo em poste com fiação solta na Rua Antônio Reinaldo de Souza, no Centro</span></div>'
'<div class="pl-card-18h"><b>Bombeiros</b><span>Guarnições mobilizadas em Araranguá e região · emergência 193 · Defesa Civil 199</span></div></div>')
FONTES = "".join(
 f'<li><span class="pl-fonte-titulo">{t}</span><br><a href="https://fonte.livresom.com/{s}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{s}</a></li>'
 for t, s in [
  ("2Linhas — ventania: postes na Guarita, destelhamento em Rosa do Mar e fogo em poste na Gaivota, 24/12/2026", "VENTO2026-08"),
  ("Corpo de Bombeiros Militar, 17º Batalhão — guarnições mobilizadas removendo árvores e eliminando riscos do vendaval, 24/12/2026", "VENTO2026-09")])

p = BASE / "noticias.json"; data = json.loads(p.read_text())
items = data if isinstance(data, list) else data["noticias"]
x = [i for i in items if i["slug"] == SLUG][0]
old_titulo, old_sub, old_resumo = x["titulo"], x["subtitulo"], x["resumo"]
x["titulo"], x["subtitulo"], x["resumo"] = TITULO, SUB, RESUMO
x["label"] = "Clima · Sombrio e Balneário Gaivota · 24/12, 18:00"
x["fonte_nome"] = ("2Linhas, ocorrências da ventania registradas pelo Corpo de Bombeiros Militar, 24/12 às 16h39; "
 "Corpo de Bombeiros Militar, 17º Batalhão, mobilização em Araranguá e região, 24/12 às 17h03; "
 "Portal Agora, Sombrio Sincero, 2Linhas e Gaiva TV, registros da tarde de 24/12; "
 "Defesa Civil de Santa Catarina, avisos nº 226/2026 (24/12 às 11h30) e nº 228/2026 (24/12 às 11h); "
 "INMET, avisos amarelos de tempestade de 24/12 e do Natal (25/12) até as 23h59 e aviso laranja de sábado (26); "
 "Climatempo, dados divulgados pelo Sombrio Sincero em 24/12 às 14h10; MET Norway")
assert x["corpo"][0].startswith("⏳")
if not any(c.startswith("Atualização — 24/12/2026 hr18:00") for c in x["corpo"]):
    x["corpo"].insert(1, UPDATE)
p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")

hp = BASE / "noticias" / f"{SLUG}.html"; h = hp.read_text()
h = h.replace(old_titulo, TITULO).replace(old_sub, SUB).replace(old_resumo, RESUMO)
h = h.replace("Clima · Sombrio e Balneário Gaivota · 24/12, 17:00", "Clima · Sombrio e Balneário Gaivota · 24/12, 18:00")
h = h.replace('"dateModified": "2026-12-24T17:00:00-03:00"', '"dateModified": "2026-12-24T18:00:00-03:00"')
h = h.replace(f"/audios/{SLUG}-v27.mp3", f"/audios/{SLUG}-v28.mp3")
if "Atualização — 24/12/2026 hr18:00" not in h:
    anchor = "<p>Atualização — 24/12/2026 hr17:00:"
    assert anchor in h
    h = h.replace(anchor, f"<p>{UPDATE}</p>\n        {CARDS}\n        {anchor}", 1)
if "VENTO2026-08" not in h:
    h = h.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + FONTES, 1)
hp.write_text(h)
for bad in ["Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div", "&lt;h2"]:
    assert bad not in h, bad
assert h.count('name="portal:audio"') == 1
assert "hr18:00" in h and "VENTO2026-09" in h

# Item 768: prazo do lote Chegue Cedo na divulgação existente (Shows + Agenda), sem matéria nova e sem preço
for nome, velho, novo in [
 ("shows.html",
  "Classificação de 16 anos.",
  "Classificação de 16 anos. Ingresso Chegue Cedo só até hoje, quinta-feira (24), segundo a casa; compra pelo Guichê Web."),
 ("agenda.html",
  "Quem chegar até as 18h tem até 50% de desconto no ingresso, em até 200 ingressos com esse benefício (anunciado pela casa em 20/12).",
  "Quem chegar até as 18h tem até 50% de desconto no ingresso, em até 200 ingressos com esse benefício (anunciado pela casa em 20/12). Ingresso Chegue Cedo só até hoje, quinta-feira (24), segundo a casa; classificação de 16 anos; compra pelo Guichê Web."),
]:
    fp = BASE / nome; t = fp.read_text()
    if "Chegue Cedo só até hoje" not in t:
        assert velho in t, nome
        t = t.replace(velho, novo, 1)
        fp.write_text(t)
    for bad in ["&lt;style", "&lt;div", "&lt;h2"]:
        assert bad not in t, (nome, bad)
print("ok", len(h))
