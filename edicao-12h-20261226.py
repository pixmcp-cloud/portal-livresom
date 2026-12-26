#!/usr/bin/env python3
"""Edição regional das 12h de 26/12/2026: atualização do tempo (item 811 da coleta)
na MESMA URL, com o boletim da Defesa Civil SC das 10h45. Sem matéria nova."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
SLUG = "sombrio-gaivota-sabado-calor-43-graus-frente-fria-temporal-tarde-26-dezembro"
html_path = BASE / "noticias" / f"{SLUG}.html"
h = html_path.read_text(encoding="utf-8")

bloco = (
    "<p><strong>Atualização — 26/12/2026 hr12:00:</strong> a Defesa Civil de Santa Catarina "
    "atualizou o aviso de temporais às 10h45 deste sábado (26), em boletim dos meteorologistas "
    "Eduardo Cho-Luck e Pedro Souza. As condições para temporais típicos de verão seguem em todo o "
    "estado ao longo do fim de semana, incluindo Sombrio, Balneário Gaivota e a AMESC. Neste sábado "
    "(26), os temporais podem vir com fortes rajadas de vento, chuva pontualmente intensa e eventual "
    "queda de granizo, com risco alto nas áreas em laranja do mapa e moderado nas áreas em amarelo "
    "para destelhamentos, danos na rede elétrica e queda de galhos e árvores. No domingo (27), "
    "aumentam as condições para chuvas intensas em curtos períodos, com acumulados pontualmente mais "
    "elevados e risco de alagamentos e enxurradas pontuais. A Defesa Civil recomenda acompanhar os "
    "boletins ao longo do dia; em emergência, Defesa Civil 199 e Corpo de Bombeiros 193.</p>\n        "
)
assert "Atualização — 26/12/2026 hr12:00" not in h
marca = '<div class="artigo-corpo">\n        '
assert h.count(marca) == 1
h = h.replace(marca, marca + bloco, 1)

velha_validade = "segundo a Defesa Civil de Santa Catarina. Depois de domingo (27), considere encerrado"
nova_validade = ("segundo a Defesa Civil de Santa Catarina, que atualizou o aviso de temporais às 10h45 "
                 "deste sábado (26), válido para sábado (26) e domingo (27). Depois de domingo (27), considere encerrado")
assert h.count(velha_validade) == 1
h = h.replace(velha_validade, nova_validade, 1)

fonte_li = ('<li><span class="pl-fonte-titulo">Defesa Civil de Santa Catarina — atualização de temporais '
            'de sábado (26) e domingo (27), 26/12/2026 às 10h45</span><br>'
            '<a href="https://fonte.livresom.com/TEMPO2026-15" target="_blank" rel="nofollow noopener">'
            'fonte.livresom.com/TEMPO2026-15</a></li>')
assert "TEMPO2026-15" not in h
assert h.count("</ul></section>") >= 1
h = h.replace("</ul></section>", fonte_li + "</ul></section>", 1)

velha_meta = f'<meta name="portal:audio" content="/audios/{SLUG}.mp3">'
nova_meta = f'<meta name="portal:audio" content="/audios/{SLUG}-v2.mp3">'
assert h.count(velha_meta) == 1
h = h.replace(velha_meta, nova_meta, 1)
html_path.write_text(h, encoding="utf-8")

noticias_path = BASE / "noticias.json"
items = json.loads(noticias_path.read_text(encoding="utf-8"))
for it in items:
    if it.get("slug") == SLUG:
        it["subtitulo"] = ("Atualização das 12h: Defesa Civil de Santa Catarina renova às 10h45 o aviso de "
                           "temporais do fim de semana, com fortes rajadas de vento e chuva pontualmente intensa "
                           "neste sábado (26) e chuvas intensas em curtos períodos no domingo (27); pico do calor "
                           "segue neste sábado, com até 43°C em áreas do Litoral")
        it["resumo"] = ("Defesa Civil SC atualiza às 10h45 o aviso de temporais para Sombrio, Balneário Gaivota e "
                        "AMESC: sábado (26) com fortes rajadas, chuva pontualmente intensa e granizo eventual, e "
                        "domingo (27) com chuvas intensas em curtos períodos e risco de alagamentos pontuais; "
                        "calor de até 43°C no Litoral neste sábado")
        it["fonte_nome"] = it["fonte_nome"] + "; Defesa Civil de Santa Catarina, atualização de temporais de 26/12 às 10h45"
        it.setdefault("fontes", []).append({
            "titulo": "Defesa Civil de Santa Catarina — atualização de temporais de sábado (26) e domingo (27), 26/12/2026 às 10h45",
            "slug_curto": "TEMPO2026-15",
        })
        break
else:
    raise SystemExit("slug não encontrado")
noticias_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
print("atualizado:", SLUG)
