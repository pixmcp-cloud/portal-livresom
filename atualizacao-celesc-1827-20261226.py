#!/usr/bin/env python3
"""Atualização 26/12/2026 18h27 — CELESC: Regional Criciúma volta a
subir para 1.587 unidades consumidoras sem energia, todas acidentais
(eram 665 às 15h27); Balneário Gaivota volta a registrar 827 (eram 2),
Sombrio cai de 612 para 18, Criciúma registra 596, Araranguá 142,
Balneário Arroio do Silva 3 e Siderópolis 1 — soma fecha as 1.587 da
regional. Em Gaivota: Praia da Lagoinha 327, Lagoa de Fora 300,
Figueirinha 144, Palmeira 35, Capão do Jaques 19 e Fazenda São
Carlos 2. Santa Catarina: 63.400 unidades (63.379 acidentais e 21
programadas). Mesma URL da matéria urgente, balanços das 15h27, das
14h03, das 13h27, das 12h57, das 12h27 e das 11h57/12h00 preservados.
Sem afirmar causa do aumento, duração nem restabelecimento total.
Unidades consumidoras, não moradores; só concessão Celesc, sem
cooperativas."""
import importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"

slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-amesc-celesc-regional-criciuma-1587-gaivota-827-sombrio-18-20261226-1827.webp"
og = "energia-amesc-celesc-regional-criciuma-1587-gaivota-827-sombrio-18-20261226-1827-og.jpg"
audio = slug + "-v7.mp3"

# ---- capa 16:9 (infográfico anexo do Maikon) + OG 1200x630 sem cortar texto
src = Path.home() / "workspace/muse-mail/attachments/Energia_AMESC_26-12-2026_1827.jpg"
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

# ---- cards dos balanços anteriores, extraídos da página vigente
pagina_anterior = (BASE / "noticias" / f"{slug}.html").read_text(encoding="utf-8")
def segmento_cards(ancora):
    i = pagina_anterior.index(ancora)
    j = pagina_anterior.rfind("</p>", 0, i)
    assert j >= 0
    seg = pagina_anterior[j + 4:i]
    assert "pl-servico-cards" in seg, ancora
    return seg
ancoras_anteriores = [
    "<p>Atualização — 26/12/2026, às 15h27:",
    "<p>Atualização — 26/12/2026, às 14h03:",
    "<p>Atualização — 26/12/2026, às 13h27:",
    "<p>Atualização — 26/12/2026, às 12h57:",
    "<p>Atualização — 26/12/2026, às 12h27:",
    "<p>🔴 URGENTE — Sombrio tem 7.125",
]
cards_anteriores = {a: segmento_cards(a) for a in ancoras_anteriores}

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
art = next(d for d in dados if d["slug"] == slug)
assert "18h27" not in json.dumps(art, ensure_ascii=False), "já atualizada"
corpo_anterior = list(art["corpo"])
assert len(corpo_anterior) == 33, len(corpo_anterior)
assert corpo_anterior[1].startswith("Atualização — 26/12/2026, às 15h27:")

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste sábado, 26/12/2026, atualizado às 18h27. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 26/12/2026, às 18h27: Balneário Gaivota voltou a registrar interrupções no fornecimento de energia e passou a somar 827 unidades consumidoras sem energia, ante apenas 2 no balanço das 15h27. No mesmo intervalo, a Regional Criciúma subiu de 665 para 1.587 unidades sem fornecimento, todas em desligamentos acidentais.",
 "Em Balneário Gaivota, os maiores registros estão na Praia da Lagoinha, com 327 unidades consumidoras sem energia, seguida pela Lagoa de Fora, com 300, e pela Figueirinha, com 144. Na sequência vêm Palmeira, com 35 unidades, Capão do Jaques, com 19, e Fazenda São Carlos, com 2 — somadas, as seis localidades fecham as 827 unidades do município.",
 "Nos demais municípios da regional, Criciúma registra 596 unidades consumidoras sem energia e Araranguá, 142 — acima das 51 do balanço das 15h27. Sombrio caiu de 612 para 18 unidades, Balneário Arroio do Silva registra 3 e Siderópolis, 1. Somados aos de Balneário Gaivota, os registros fecham as 1.587 unidades da Regional Criciúma às 18h27. Os municípios que não aparecem na tabela, por si só, não têm a normalização total do fornecimento comprovada, nem horário individual de retorno informado.",
 "Em toda Santa Catarina, o painel das 18h27 mostrava 63.400 unidades consumidoras sem energia, sendo 63.379 por desligamentos acidentais e 21 programados — total estadual abaixo das 92.676 unidades registradas às 15h27, mesmo com a volta dos registros em Balneário Gaivota e a alta na Regional Criciúma.",
 "A comparação é entre dois retratos do painel, o das 15h27 e o das 18h27: ela mostra a mudança dos registros na regional, mas não informa a causa do aumento em Balneário Gaivota, a duração das interrupções nem o horário individual de restabelecimento de cada unidade. A Celesc não informou, no painel, previsão de retorno da energia. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir cooperativas.",
 "Serviço — onde: Balneário Gaivota, Criciúma, Araranguá, Sombrio, Balneário Arroio do Silva e Siderópolis; quando: balanço deste sábado (26), atualizado às 18h27; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo aplicativo da companhia ou pela agência web. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]

corpo = atualizacao + [
 "Balanço anterior — painel das 15h27, preservado abaixo:",
 corpo_anterior[1], corpo_anterior[2], corpo_anterior[3], corpo_anterior[4],
] + corpo_anterior[7:32] + [
 "Por Maikon Cristian — Portal LivreSom, com informações do painel Informa Celesc. Narração: repórter do Portal LivreSom.",
]
assert len(corpo) == 38, len(corpo)

art.update({
 "titulo": "🔴 URGENTE: Gaivota volta a 827 unidades sem energia e Sombrio cai para 18; Regional Criciúma sobe para 1.587 neste sábado (26), diz Celesc",
 "subtitulo": "Painel Informa Celesc das 18h27 mostra Balneário Gaivota com 827 unidades consumidoras sem energia, ante apenas 2 às 15h27; Sombrio cai de 612 para 18, Criciúma registra 596 e Araranguá, 142. Causa e previsão de retorno não foram informadas",
 "resumo": "Balneário Gaivota voltou a registrar 827 unidades consumidoras sem energia às 18h27 deste sábado (26), ante 2 às 15h27; Sombrio caiu de 612 para 18 e a Regional Criciúma subiu para 1.587, segundo o painel Informa Celesc",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota",
 "cidades_keys": ["gaivota", "sombrio", "ararangua", "criciuma",
                  "arroio-do-silva", "santa-rosa-do-sul", "passo-de-torres",
                  "jacinto-machado"],
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Arte Portal LivreSom / fonte Informa Celesc",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 18h27 de 26/12/2026: Regional Criciúma com 1.587 unidades consumidoras sem energia, Balneário Gaivota com 827 e Sombrio com 18; em Gaivota, Praia da Lagoinha com 327, Lagoa de Fora com 300, Figueirinha com 144, Palmeira com 35, Capão do Jaques com 19 e Fazenda São Carlos com 2",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 18h27 de 26/12/2026 (balanços anteriores das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e das 11h57 reconferido às 12h00)",
 "fontes": [
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 18h27",
    "slug_curto": "CELESC2026-09"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 15h27",
    "slug_curto": "CELESC2026-08"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 14h03",
    "slug_curto": "CELESC2026-07"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 13h27",
    "slug_curto": "CELESC2026-06"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 12h57",
    "slug_curto": "CELESC2026-05"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 12h27",
    "slug_curto": "CELESC2026-04"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma e Sombrio, 26/12/2026 às 11h57, reconferido às 12h00",
    "slug_curto": "CELESC2026-03"},
 ],
 "label": "Serviço · Balneário Gaivota · 26/12, 12:00 · atualizado às 18:27",
 "audio": audio, "corpo": corpo,
})

# ---- áudio novo v7: sino + narração 1.15x, voz de Serviço
mp3 = BASE / "audios" / audio
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    def falado(m):
        inteiro, resto = m.group(1), m.group(2)
        return f"{inteiro} mil {int(resto)}" if int(resto) else f"{inteiro} mil"
    texto = re.sub(r"\b(\d{1,3})\.(\d{3})\b", falado, texto)
    texto = texto.replace("Maikon", "Máikon")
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
print("audio", audio, mp3.stat().st_size)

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

pagina = gp.render_artigo(art, dados)

ancora_1827 = "<p>Atualização — 26/12/2026, às 18h27:"
assert ancora_1827 in pagina
bloco_1827 = (
 cards("⚡ Unidades sem energia por município — Regional Criciúma, 18h27", [
  ("🔴 Balneário Gaivota: 827", "Voltou a registrar interrupções; às 15h27 eram apenas 2"),
  ("Criciúma: 596", "Araranguá: 142, acima das 51 do balanço das 15h27"),
  ("Sombrio: 18", "Queda desde as 612 unidades das 15h27 · Arroio do Silva: 3"),
  ("Regional Criciúma: 1.587", "Todas acidentais · Siderópolis: 1 unidade sem energia"),
 ]) +
 cards("📍 Em Balneário Gaivota, por bairro — 18h27", [
  ("Praia da Lagoinha: 327", "Maior registro do município no painel das 18h27"),
  ("Lagoa de Fora: 300", "Figueirinha: 144 unidades sem energia"),
  ("Palmeira: 35", "Capão do Jaques: 19 · Fazenda São Carlos: 2 unidades"),
  ("SC: 63.400 unidades", "63.379 acidentais e 21 programadas em todo o estado"),
  ("Sem causa nem previsão", "Painel não informa motivo do aumento nem horário de retorno"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou pelo aplicativo"),
 ]))
pagina = pagina.replace(ancora_1827, bloco_1827 + ancora_1827, 1)

for ancora, seg in cards_anteriores.items():
    assert ancora in pagina, ancora
    pagina = pagina.replace(ancora, seg + ancora, 1)

pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
pagina = pagina.replace('"dateModified": "2026-12-26T12:00:00-03:00"',
                        '"dateModified": "2026-12-26T18:27:00-03:00"', 1)
assert '"dateModified": "2026-12-26T18:27:00-03:00"' in pagina
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert audio in pagina
assert all(x in pagina for x in ("CELESC2026-09","CELESC2026-08","CELESC2026-07","CELESC2026-06","CELESC2026-05","CELESC2026-04","CELESC2026-03"))
assert og in pagina and "1.587" in pagina and "827" in pagina and "63.400" in pagina
assert "665" in pagina and "17.086" in pagina and "22.793" in pagina
assert "30.391" in pagina and "33.726" in pagina and "11.910" in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

# ---- catálogos locais (base = main sincronizada; push reconcilia)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
assert "CELESC2026-09" not in links
links["CELESC2026-09"] = {
    "titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 18h27",
    "url": "https://celgeoweb.celesc.com.br/desktop.html",
    "materia": slug, "criado": "2026-12-26"}
(BASE / "fontes-links.json").write_text(
    json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links CELESC2026-09 ok")

# sitemap-news: título novo, publication_date original preservada
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
import html as H
sn = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + re.escape(slug) +
            r"\.html</loc>.*?<news:title>).*?(</news:title>)",
            lambda m: m.group(1) + H.escape(art["titulo"]) + m.group(2),
            sn, count=1, flags=re.S)
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemap-news titulo ok")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{audio}"}
(BASE / "home-audio.json").write_text(
    json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[slug])

subprocess.run(["python3", "tools/gerar-feed.py"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
print("feed + editorial_municipal ok")
