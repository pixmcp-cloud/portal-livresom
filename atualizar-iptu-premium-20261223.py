#!/usr/bin/env python3
"""Atualiza IPTU 2027 Gaivota (Pimentel) premium publicitário + selo PUBLICIDADE, 23/12/2026.
Fonte: Decreto 094/2026 (DOM/SC ato 9025557) + arte oficial Prefeitura."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
S = "balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica"

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
art = next(d for d in dados if d["slug"] == S)
assert art["autor"] == "Jorge Pimentel"

corpo = [
 "Contribuinte de Balneário Gaivota, chegou a hora de se programar: a cobrança do IPTU 2027 começa em 1º de janeiro de 2027, e quem paga em cota única garante desconto de até 60%. O calendário fiscal foi estabelecido pelo Decreto nº 094/2026, de 7 de dezembro de 2026, assinado pelo prefeito em exercício Jonatã Coelho dos Santos.",
 "O maior desconto é para quem paga cedo: 50% na cota única até 29 de janeiro de 2027. Quem está em dia com o Fisco Municipal, sem débitos anteriores, amplia o desconto para 55% até a mesma data. E contribuintes com 100 imóveis ou mais chegam a 60% de desconto, também pagando a cota única até 29 de janeiro, conforme a Lei nº 1.158/2021.",
 "Perdeu o prazo de janeiro? Ainda dá tempo de economizar: a cota única tem 40% de desconto para pagamento até 26 de fevereiro de 2027 e 30% de desconto até 26 de março de 2027. Quanto antes pagar, maior o desconto.",
 "Prefere parcelar? O IPTU 2027 pode ser dividido conforme o valor do imposto: até R$ 100, parcela única até 31 de janeiro; de R$ 100,01 a R$ 200, em 2 parcelas; de R$ 200,01 a R$ 300, em 3; de R$ 300,01 a R$ 400, em 4; de R$ 400,01 a R$ 500, em 5; de R$ 500,01 a R$ 600, em 6; de R$ 600,01 a R$ 700, em 7; e acima de R$ 700, em até 8 parcelas. A primeira parcela vence em 28 de fevereiro de 2027 e as demais, mês a mês, até 30 de setembro de 2027 na opção de 8 vezes.",
 "A guia do IPTU estará disponível a partir de 1º de janeiro de 2027 no site oficial da Prefeitura, www.balneariogaivota.sc.gov.br. O atendimento presencial no setor de Tributos abre em 4 de janeiro, na Prefeitura, Avenida Guanabara, 452, bairro Turimar. O pagamento é feito nas agências credenciadas indicadas na própria guia de recolhimento, incluindo a agência lotérica do município.",
 "O calendário fiscal de 2027 também define a taxa de Limpeza e Coleta de Resíduos Sólidos: parcela única até 28 de fevereiro de 2027 ou parcelamento conforme o valor, em até 6 vezes. ISSQN fixo e taxas anuais de Licença e Localização e de Alvará Sanitário vencem em 31 de janeiro de 2027.",
 "Atenção aos prazos: o não pagamento nos vencimentos implica cobrança de multa e juros previstos em lei municipal. Programe-se, emita a guia a partir de 1º de janeiro e aproveite o desconto máximo da cota única. Informações: (48) 3583-1408 e (48) 3583-1443.",
 "Por Jorge Pimentel — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota (Decreto nº 094/2026, Calendário Fiscal 2027). Narração: repórter do Portal LivreSom.",
]
art.update({
 "titulo": "IPTU 2027 em Balneário Gaivota: até 60% de desconto na cota única; cobrança começa em 1º de janeiro",
 "subtitulo": "50% de desconto até 29 de janeiro, 55% para quem está em dia e 60% para quem tem 100 imóveis ou mais; guia pelo site da Prefeitura a partir de 1º de janeiro e atendimento presencial a partir do dia 4",
 "resumo": "IPTU 2027 de Balneário Gaivota com até 60% de desconto na cota única até 29 de janeiro, parcelamento em até 8 vezes e guia pelo site oficial a partir de 1º de janeiro",
 "imagem": S + "-20261223-v2.webp",
 "imagem_credito": "Passarela Central de Balneário Gaivota ao entardecer, com a logo oficial do Município de Balneário Gaivota. Foto: Balneário Imóveis/Divulgação; logo: Prefeitura de Balneário Gaivota",
 "img_alt": "IPTU 2027 de Balneário Gaivota: até 60% de desconto na cota única, com a Passarela Central iluminada ao entardecer e a logo oficial da Prefeitura",
 "audio": S + "-v2.mp3",
 "corpo": corpo,
 "label": "Serviço · Balneário Gaivota · 23/12, 11:50 · atualizado 23/12, 12:32",
})

# áudio novo
mp3 = BASE / "audios" / art["audio"]
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo[:-1]) + " " + corpo[-1]
    texto = texto.replace("(48) 3583-1408", "48, 3583, 1408").replace("(48) 3583-1443", "48, 3583, 1443")
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "avocado_v2:vdc_5723_pt_br_2324b424" in x.stdout
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3.name, mp3.stat().st_size)

CSS = ('<style>.pl-pub-selo{display:inline-block;font-size:.72rem;font-weight:700;letter-spacing:.14em;'
 'text-transform:uppercase;color:#5b6b7a;border:1px solid #c3ced8;border-radius:999px;padding:3px 12px;margin:2px 0 14px}'
 '.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0b3d5c,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(8,80,110,.25)}'
 '.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def cards(titulo, itens):
    c = f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

bloco = CSS + '<span class="pl-pub-selo">Publicidade</span>'
bloco += cards("🎟️ Cota única — desconto máximo", [
 ("60% de desconto", "100 imóveis ou mais, pagando até 29 de janeiro de 2027"),
 ("55% de desconto", "Contribuinte em dia com o Fisco Municipal, até 29 de janeiro"),
 ("50% de desconto", "Cota única para todos, até 29 de janeiro de 2027"),
 ("40% · 30%", "40% até 26 de fevereiro · 30% até 26 de março de 2027"),
])
bloco += cards("📅 Calendário e como pagar", [
 ("💻 1º de janeiro", "Cobrança começa e a guia sai no site oficial da Prefeitura"),
 ("🏛️ 4 de janeiro", "Atendimento presencial abre no setor de Tributos"),
 ("📍 Onde resolver", "Av. Guanabara, 452, Turimar · (48) 3583-1408 / 3583-1443"),
 ("🏦 Onde pagar", "Agências credenciadas indicadas na guia, incl. lotérica"),
])
bloco += cards("🧾 Parcelamento por valor do imposto", [
 ("Até R$ 100", "Parcela única até 31 de janeiro de 2027"),
 ("R$ 100,01 a R$ 300", "2 parcelas (até R$ 200) ou 3 parcelas (até R$ 300)"),
 ("R$ 300,01 a R$ 600", "4, 5 ou 6 parcelas, conforme a faixa de valor"),
 ("Acima de R$ 600", "7 parcelas até R$ 700 · 8 parcelas acima de R$ 700"),
 ("1ª parcela", "28 de fevereiro de 2027; demais mês a mês"),
 ("Última (8x)", "30 de setembro de 2027"),
])
bloco += cards("♻️ Calendário fiscal completo 2027", [
 ("Taxa de limpeza", "Parcela única até 28/02 ou parcelada em até 6 vezes"),
 ("ISSQN fixo", "Vencimento em 31 de janeiro de 2027"),
 ("Alvarás anuais", "Licença/Localização e Sanitário até 31 de janeiro"),
 ("⚠️ Atraso", "Multa e juros previstos em lei municipal"),
])

pagina = gp.render_artigo(art, dados)
ancora = "<p>Contribuinte de Balneário Gaivota"
assert ancora in pagina
pagina = pagina.replace(ancora, bloco + ancora, 1)
# arte oficial da Prefeitura na galeria (já existia -2.webp)
galeria = ('<h2 class="pl-servico-titulo">📢 Arte oficial da Prefeitura</h2>'
 '<figure style="margin:12px 0 20px"><img src="/images/' + S + '-20261223-2.webp" '
 'alt="Arte oficial da Prefeitura de Balneário Gaivota: Atenção Contribuinte, a cobrança do IPTU inicia em 01/01/2027" '
 'loading="lazy" style="width:100%;height:auto;border-radius:16px">'
 '<figcaption style="font-size:.9rem;opacity:.8;margin-top:6px">Arte oficial: Prefeitura de Balneário Gaivota/Divulgação</figcaption></figure>')
pagina = pagina.replace("<p>Por Jorge Pimentel", galeria + "<p>Por Jorge Pimentel", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{S}-20261223-v2.webp",
                        f"https://portal.livresom.com/images/{S}-20261223-v2-og.jpg")
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "Jorge Luiz"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert "Publicidade" in pagina and "Jorge Pimentel" in pagina
(BASE / "noticias" / f"{S}.html").write_text(pagina, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("pagina", len(pagina), "catalogo", len(dados))
