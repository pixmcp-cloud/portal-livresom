#!/usr/bin/env python3
"""Retorno 22/12/2026: homologação do Pregão 17/2026 da Gaivota (DOM/SC 08/12,
R$ 454.679,90) corrige a matéria de 16/12 na mesma URL; empenhos/pagamentos
das duas cidades separados de teto e homologado. Fontes: DOM/SC, PNCP e
portais da transparência (Betha) de Balneário Gaivota e Sombrio, consultas
de 22/12/2026."""
import html as H, json, subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
BASE = Path(__file__).resolve().parent
SLUG = "natal-sombrio-gaivota-contratos-decoracao-shows-brusque-capivara"
POLITICA = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
HORA = agora.strftime("%H:%M")
print("hora atualizacao", HORA)

TITULO = ("Natal de Sombrio e Gaivota: Gaivota homologou R$ 454,7 mil em enfeites; "
          "Sombrio já pagou R$ 58,6 mil da decoração e shows passam de R$ 573 mil")
SUB = ("O teto da Gaivota era R$ 515.501,76 e o valor homologado em 8 de dezembro ficou em "
       "R$ 454.679,90, ainda sem empenho localizado na transparência; em Sombrio, a decoração "
       "foi homologada por R$ 66.209,78, com R$ 58.589,78 já pagos")
RESUMO = ("Gaivota homologou R$ 454.679,90 em enfeites natalinos em 08/12, abaixo do teto de "
          "R$ 515.501,76 e ainda sem empenho localizado; Sombrio pagou R$ 58.589,78 da "
          "decoração homologada por R$ 66.209,78, além dos R$ 573.998 em shows e estrutura")

ATUALIZACAO = (
 f"Correção e atualização — 22/12/2026 hr{HORA}: a homologação dos enfeites de Balneário Gaivota "
 "já estava publicada quando esta matéria saiu, em 16 de dezembro, e a informação de que ela não "
 "havia sido localizada estava errada. O Termo de Homologação do Processo Licitatório 97/2026, do "
 "Pregão Eletrônico 17/2026, foi publicado no Diário Oficial dos Municípios de Santa Catarina em "
 "8 de dezembro, com valor total homologado de R$ 454.679,90 — abaixo do teto estimado de "
 "R$ 515.501,76. Venceram a Firenze Artes Ltda., com R$ 448.103,50, Daniel Kim, com R$ 5.424,40, "
 "e a BMH Materiais, com R$ 1.152,00. Homologado não é pago: no Portal da Transparência da "
 "Gaivota, atualizado em 21 de dezembro, ainda não aparece empenho, liquidação ou pagamento "
 "desse pregão, e também não foi localizada ata de registro de preços nem contrato dos enfeites. "
 "Para a programação do Natal Dunas Encantadas, a transparência mostra três empenhos de "
 "11 de dezembro — brinquedos, R$ 3.370,00; som e iluminação, R$ 20.793,58; e banda, "
 "R$ 2.000,00 — todos só empenhados, sem liquidação nem pagamento registrados na consulta. "
 "Em Sombrio, o Pregão Eletrônico 104/2026 da decoração foi homologado por R$ 66.209,78, abaixo "
 "do teto de R$ 75.775,17, com ata de registro de preços de 19 de outubro e a Firenze Artes como "
 "fornecedora: desse valor, R$ 58.589,78 já foram pagos e restam R$ 7.619,50 a pagar, segundo a "
 "transparência do município. Além dos cinco contratos de shows e estrutura que somam "
 "R$ 573.998, a transparência de Sombrio registra empenhos de 16 de dezembro para o show de "
 "encerramento do Natal Encantado, de Helinho Machado, R$ 3.000,00, e para estrutura de "
 "alaminuta, R$ 2.046,00, e empenho de tendas de R$ 34.189,50, liquidado e com R$ 1.033,93 "
 "pagos na consulta. O Portal LivreSom segue acompanhando os empenhos da Gaivota e a liquidação "
 "nas duas cidades e atualiza esta matéria quando os valores efetivamente pagos forem publicados.")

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

CARDS = cards("🎄 Natal 2026 — teto, homologado, empenhado e pago", [
 ("🎁 Gaivota · homologado R$ 454.679,90", "Pregão 17/2026 homologado em 08/12, abaixo do teto de R$ 515.501,76"),
 ("🧾 Gaivota · empenho não localizado", "Transparência atualizada em 21/12 sem empenho, liquidação ou pagamento dos enfeites"),
 ("🎪 Gaivota · Natal Dunas empenhado", "Brinquedos R$ 3.370, som e iluminação R$ 20.793,58 e banda R$ 2.000, empenhos de 11/12"),
 ("🏠 Sombrio · decoração paga R$ 58.589,78", "Homologado R$ 66.209,78 no Pregão 104/2026; restam R$ 7.619,50 a pagar"),
 ("🎤 Sombrio · shows R$ 573.998", "Cinco contratos de shows e estrutura, fora os empenhos novos de encerramento e tendas"),
])

# ---- noticias.json ----
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
art = next(d for d in dados if d["slug"] == SLUG)
assert not any(p.startswith("Correção e atualização — 22/12/2026") for p in art["corpo"]), "ja atualizado"
art["titulo"] = TITULO
art["subtitulo"] = SUB
art["resumo"] = RESUMO
art["audio"] = SLUG + "-v2.mp3"
art["fonte_nome"] = ("Diário Oficial dos Municípios de SC (homologação da Gaivota em 08/12/2026), "
                     "Portal Nacional de Contratações Públicas e portais da transparência de "
                     "Balneário Gaivota e Sombrio (consultas em 22/12/2026); contexto de Brusque "
                     "pelo Olhar do Vale e de Maricá pelo Jornal de Maricá")
corpo = art["corpo"]
# parágrafo Sombrio decoração: acrescenta homologado/pago
for i, p in enumerate(corpo):
    if p.startswith("Em Sombrio, a decoração da Rua Coberta"):
        corpo[i] = p.replace(
            "Registro de preços é um teto para compras eventuais: o valor estimado não prova que tudo foi comprado.",
            "Registro de preços é um teto para compras eventuais: o valor estimado não prova que tudo foi comprado. "
            "Nesse pregão, o valor homologado foi de R$ 66.209,78, com ata de 19 de outubro, e a transparência "
            "do município registra R$ 58.589,78 já pagos e R$ 7.619,50 a pagar.")
    if p.startswith("Para os enfeites, a Prefeitura abriu"):
        corpo[i] = (
            "Para os enfeites, a Prefeitura abriu o Pregão Eletrônico 17/2026, também de registro de preços, "
            "para futura e eventual aquisição parcelada de enfeites natalinos para a Secretaria de Cultura. "
            "O valor estimado era de R$ 515.501,76, com propostas recebidas até 2 de dezembro, e a homologação "
            "saiu em 8 de dezembro no Diário Oficial dos Municípios: R$ 454.679,90 no total, sendo "
            "R$ 448.103,50 da Firenze Artes Ltda., R$ 5.424,40 de Daniel Kim e R$ 1.152,00 da BMH Materiais. "
            "É importante separar as coisas: teto, homologado e pago são valores diferentes. Até a consulta "
            "de 22 de dezembro ao Portal da Transparência da Gaivota, atualizado em 21 de dezembro, não "
            "aparecia empenho, liquidação ou pagamento desse pregão. Se as peças forem compradas, elas ficam "
            "para o município e podem voltar nos próximos natais.")
    if p.startswith("O Portal LivreSom vai seguir acompanhando"):
        corpo[i] = ("O Portal LivreSom segue acompanhando os empenhos do registro de preços da Gaivota e a "
                    "liquidação dos gastos de Natal nas duas cidades. Assim que as prefeituras publicarem os "
                    "valores efetivamente pagos, esta matéria será atualizada com o total fechado do Natal "
                    "em Sombrio e Balneário Gaivota.")
corpo.insert(1, ATUALIZACAO)
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json ok", len(dados))

# ---- áudio novo ----
mp3 = BASE / "audios" / art["audio"]
if not mp3.exists():
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (TITULO + ". " + ATUALIZACAO +
             " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
    texto = texto.replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", POLITICA],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert POLITICA in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", mp3.name, mp3.stat().st_size)

# ---- página (edição cirúrgica, identidade preservada) ----
pg_path = BASE / "noticias" / f"{SLUG}.html"
pg = pg_path.read_text(encoding="utf-8")
velho_titulo = ("Natal de Sombrio e Gaivota: contratos de shows passam de R$ 573 mil em Sombrio; "
                "Gaivota registrou teto de R$ 515 mil para enfeites")
assert velho_titulo in pg
pg = pg.replace(velho_titulo, TITULO)
# descrições truncadas antigas (meta/og/twitter/JSON-LD) -> resumo novo
import re
pg = re.sub(r'(<meta name="description" content=")[^"]*(")', r"\g<1>" + H.escape(RESUMO, quote=True) + r"\g<2>", pg, count=1)
pg = re.sub(r'(<meta property="og:description" content=")[^"]*(")', r"\g<1>" + H.escape(SUB, quote=True) + r"\g<2>", pg, count=1)
pg = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', r"\g<1>" + H.escape(SUB, quote=True) + r"\g<2>", pg, count=1)
pg = re.sub(r'("description": ")[^"]*(")', r"\g<1>" + SUB.replace('"', "'") + r"\g<2>", pg, count=1)
pg = pg.replace('"dateModified": "2026-12-16T20:20:00-03:00"',
                f'"dateModified": "2026-12-22T{HORA}:00-03:00"', 1)
pg = pg.replace(f'content="/audios/{SLUG}.mp3"', f'content="/audios/{SLUG}-v2.mp3"', 1)
# subtítulo visível: troca o texto antigo onde aparecer
velho_sub_ini = "Documentos oficiais mostram reaproveitamento de enfeites nas duas cidades"
assert velho_sub_ini in pg
pg = re.sub(r"Documentos oficiais mostram reaproveitamento[^<]*", H.escape(SUB), pg)
# cards + bloco de correção depois do primeiro parágrafo do corpo
primeiro = "A capivara de bambu de Brusque"
idx = pg.index(primeiro)
fim = pg.index("</p>", idx) + len("</p>")
pg = pg[:fim] + "\n" + CARDS + f"\n<p>{H.escape(ATUALIZACAO)}</p>" + pg[fim:]
# parágrafos corrigidos no corpo da página
pg = pg.replace(
 "Registro de preços é um teto para compras eventuais: o valor estimado não prova que tudo foi comprado.",
 "Registro de preços é um teto para compras eventuais: o valor estimado não prova que tudo foi comprado. "
 "Nesse pregão, o valor homologado foi de R$ 66.209,78, com ata de 19 de outubro, e a transparência "
 "do município registra R$ 58.589,78 já pagos e R$ 7.619,50 a pagar.", 1)
ini = pg.index("Para os enfeites, a Prefeitura abriu")
fim = pg.index("</p>", ini)
novo_par = next(p for p in corpo if p.startswith("Para os enfeites, a Prefeitura abriu"))
pg = pg[:ini] + H.escape(novo_par) + pg[fim:]
ini = pg.index("O Portal LivreSom vai seguir acompanhando")
fim = pg.index("</p>", ini)
novo_fim = next(p for p in corpo if p.startswith("O Portal LivreSom segue acompanhando"))
pg = pg[:ini] + H.escape(novo_fim) + pg[fim:]
# fonte
pg = re.sub(r"Fonte: Diários Oficiais[^<]*", "Fonte: " + H.escape(art["fonte_nome"]), pg, count=1)
# travas mecânicas
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
    assert marca not in pg, marca
assert "/portal-leitor-compacto.css?v=4" in pg and "/portal-leitor-compacto.js?v=4" in pg
assert pg.count('name="portal:audio"') == 1
assert "sem a homologação, a ata e os empenhos publicados, não dá para afirmar" not in pg.lower()
pg_path.write_text(pg, encoding="utf-8")
print("pagina ok", len(pg))
