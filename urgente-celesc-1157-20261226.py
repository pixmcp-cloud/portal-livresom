#!/usr/bin/env python3
"""URGENTE 26/12/2026 12h00 — CELESC: Regional Criciúma 11.910 unidades
consumidoras sem energia (Sombrio 7.125), painel Informa Celesc das 11h57
reconferido às 12h00. Matéria nova; matéria anterior da Raizeira mantida,
sem afirmar continuidade. Sem causa/previsão sem confirmação.
Gera capa/OG/áudio/página e grava o registro em staging; catálogos
compartilhados são reconciliados no push sobre a main vigente."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"

slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-celesc-regional-criciuma-11910-sombrio-7125-20261226.webp"
og = "energia-celesc-regional-criciuma-11910-sombrio-7125-20261226-og.jpg"

# ---- capa 16:9 (infográfico anexo do Maikon) + OG 1200x630 sem cortar texto
src = Path.home() / "workspace/muse-mail/attachments/Energia_AMESC_26-12-2026_1157.jpg"
arte = Image.open(src).convert("RGB")
assert arte.size == (1200, 675), arte.size
webp = BASE / "images" / img
if not webp.exists():
    for q in (82, 76, 70, 64, 58):
        arte.save(webp, "WEBP", quality=q, method=6)
        if webp.stat().st_size <= 140000:
            break
    print("capa", img, webp.stat().st_size)
og_path = BASE / "images" / og
if not og_path.exists():
    fundo = Image.new("RGB", (1200, 630), (7, 26, 52))
    redim = arte.resize((1120, 630), Image.LANCZOS)
    fundo.paste(redim, (40, 0))
    fundo.save(og_path, "JPEG", quality=86, optimize=True)
    print("og", og, og_path.stat().st_size)

corpo = [
 "⏳ Validade deste balanço: painel Informa Celesc deste sábado, 26/12/2026, atualizado às 11h57 e reconferido às 12h00, com os mesmos números na Regional Criciúma e nos municípios. O painel é dinâmico: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "🔴 URGENTE — Sombrio tem 7.125 unidades consumidoras sem energia neste sábado (26), e a Regional Criciúma da Celesc soma 11.910 unidades sem fornecimento, segundo o painel oficial Informa Celesc atualizado às 11h57 e reconferido às 12h00. Todos os desligamentos da regional são acidentais, sem nenhum programado. Uma hora antes, às 10h57, a regional registrava 71 unidades sem energia.",
 "Santa Rosa do Sul é o segundo município mais afetado, com 4.769 unidades consumidoras sem energia. Os demais municípios da regional na lista do painel são Jacinto Machado, com 12 unidades, Araranguá, com 2, e Balneário Gaivota, também com 2. Sombrio e Santa Rosa do Sul concentram 11.894 das 11.910 unidades da regional.",
 "Em Sombrio, os maiores números estão na Januária, com 1.937 unidades sem energia, seguida pelo Centro, com 1.259, pela Vila Boa Esperança, com 752, pela São José, com 627, pela Nova Brasília, com 343, e pela Raizeira, com 334. O painel detalha ainda outras localidades do município, como Vila São Camilo, Morro do Cipó, Cotovelo e Garuva, todas com desligamentos acidentais e nenhum programado.",
 "Em toda Santa Catarina, o painel das 12h00 mostrava 15.051 unidades consumidoras sem energia, sendo 15.030 por desligamentos acidentais e 21 programados, com 99,62% das unidades do estado com fornecimento normal. A Regional Criciúma responde pela maior parte do total estadual neste recorte.",
 "A Celesc não informou, no painel, a causa dos desligamentos nem previsão de retorno da energia. O Portal LivreSom atualiza esta matéria assim que a companhia confirmar a causa e o prazo de restabelecimento em Sombrio, Santa Rosa do Sul e nos demais municípios afetados.",
 "Serviço — onde: Sombrio, Santa Rosa do Sul, Jacinto Machado, Araranguá e Balneário Gaivota; quando: balanço deste sábado (26), atualizado às 11h57 e reconferido às 12h00; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo aplicativo da companhia ou pela agência web. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
 "Por Maikon Cristian — Portal LivreSom, com informações do painel Informa Celesc. Narração: repórter do Portal LivreSom.",
]

art = {
 "slug": slug,
 "titulo": "🔴 URGENTE: Sombrio tem 7.125 unidades sem energia e Regional Criciúma soma 11.910 neste sábado (26), diz Celesc",
 "subtitulo": "Painel Informa Celesc das 11h57, reconferido às 12h00, mostra Santa Rosa do Sul com 4.769 unidades consumidoras sem energia; na Januária são 1.937 e no Centro, 1.259. Causa e previsão de retorno não foram informadas",
 "resumo": "Sombrio tem 7.125 unidades consumidoras sem energia e a Regional Criciúma soma 11.910 neste sábado (26), segundo o painel Informa Celesc das 11h57 reconferido às 12h00; Santa Rosa do Sul tem 4.769",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "cidades_keys": ["sombrio", "santa-rosa-do-sul", "jacinto-machado", "ararangua", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-26", "hora": "12:00",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Arte Portal LivreSom / fonte Informa Celesc",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 11h57 de 26/12/2026: Regional Criciúma com 11.910 unidades consumidoras sem energia, Sombrio 7.125, Santa Rosa do Sul 4.769, Jacinto Machado 12, Araranguá 2 e Balneário Gaivota 2",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma e Sombrio, atualizado às 11h57 e reconferido às 12h00 de 26/12/2026",
 "fontes": [{"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma e Sombrio, 26/12/2026 às 11h57, reconferido às 12h00",
             "slug_curto": "CELESC2026-03"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": 0,  # ordem definida na reconciliação
 "label": "Serviço · Sombrio · 26/12, 12:00",
 "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}

# ---- áudio: sino + narração 1.15x, voz de Serviço
mp3 = BASE / "audios" / art["audio"]
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    for escrito, falado in [("11.910", "11 mil 910"), ("11.894", "11 mil 894"),
                            ("7.125", "7 mil 125"), ("4.769", "4 mil 769"),
                            ("1.937", "1 mil 937"), ("1.259", "1 mil 259"),
                            ("15.051", "15 mil 51"), ("15.030", "15 mil 30"),
                            ("99,62%", "99,62 por cento"),
                            ("Maikon", "Máikon")]:
        texto = texto.replace(escrito, falado)
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ_SERVICO],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", art["audio"], mp3.stat().st_size)

# ---- página pelo renderizador oficial, cards premium separados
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

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
pagina = gp.render_artigo(art, [art] + dados)
ancora = "<p>🔴 URGENTE"
assert ancora in pagina
bloco_cards = (
 cards("⚡ Unidades sem energia por município — Regional Criciúma, 11h57/12h00", [
  ("🔴 Sombrio: 7.125", "Unidades consumidoras sem energia, todas em desligamentos acidentais"),
  ("🔴 Santa Rosa do Sul: 4.769", "Segundo município mais afetado da regional neste sábado (26)"),
  ("Jacinto Machado: 12", "Araranguá: 2 · Balneário Gaivota: 2 unidades sem energia"),
  ("Regional Criciúma: 11.910", "Às 10h57 eram 71 unidades; nenhum desligamento programado na regional"),
 ]) +
 cards("📍 Em Sombrio, por bairro", [
  ("Januária: 1.937", "Maior número do município no painel das 11h57/12h00"),
  ("Centro: 1.259", "Vila Boa Esperança: 752 unidades sem energia"),
  ("São José: 627", "Nova Brasília: 343 · Raizeira: 334 unidades"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou pelo aplicativo"),
 ]))
pagina = pagina.replace(ancora, bloco_cards + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert "CELESC2026-03" in pagina and og in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

staging = BASE / ".tmp-celesc-urgente-20261226"
staging.mkdir(exist_ok=True)
(staging / "registro.json").write_text(json.dumps(art, ensure_ascii=False, indent=2), encoding="utf-8")
print("registro staging ok")
