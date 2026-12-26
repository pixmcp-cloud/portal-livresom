#!/usr/bin/env python3
"""Atualização 26/12/2026 19h57 — CELESC: Regional Criciúma cai de
1.587 (18h27) para 851 unidades consumidoras sem energia, todas
acidentais e zero programadas; Balneário Gaivota recua de 827 para 54
(-93,5%): Praia da Lagoinha 53 e Lagoa de Fora 1. Sombrio sobe de 18
para 56, Criciúma registra 598, Araranguá 142 e Siderópolis 1 — soma
fecha as 851 da regional. Santa Catarina: 44.538 unidades (44.517
acidentais e 21 programadas). Mesma URL da matéria urgente, balanços
das 18h27, das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e
das 11h57/12h00 preservados. Sem concluir normalização integral,
causa ou hora de retorno individual. Unidades consumidoras, não
moradores; só concessão Celesc, sem cooperativas."""
import importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"

slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-amesc-celesc-regional-criciuma-851-gaivota-54-sombrio-56-20261226-1957.webp"
og = "energia-amesc-celesc-regional-criciuma-851-gaivota-54-sombrio-56-20261226-1957-og.jpg"
audio = slug + "-v8.mp3"

# ---- capa 16:9 (infográfico anexo do Maikon) + OG 1200x630 sem cortar texto
src = Path.home() / "workspace/muse-mail/attachments/Energia_AMESC_26-12-2026_1957.jpg"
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
    "<p>Atualização — 26/12/2026, às 18h27:",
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
assert "19h57" not in json.dumps(art, ensure_ascii=False), "já atualizada"
corpo_anterior = list(art["corpo"])
assert len(corpo_anterior) == 38, len(corpo_anterior)
assert corpo_anterior[1].startswith("Atualização — 26/12/2026, às 18h27:")

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste sábado, 26/12/2026, atualizado às 19h57. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 26/12/2026, às 19h57: Balneário Gaivota recuou de 827 para 54 unidades consumidoras sem energia, queda de 93,5% desde o balanço das 18h27. No mesmo intervalo, a Regional Criciúma caiu de 1.587 para 851 unidades sem fornecimento, todas em desligamentos acidentais e nenhuma programada.",
 "Em Balneário Gaivota, restam 53 unidades consumidoras sem energia na Praia da Lagoinha e 1 na Lagoa de Fora, que somadas fecham as 54 do município. As demais localidades que apareciam às 18h27 — Figueirinha, Palmeira, Capão do Jaques e Fazenda São Carlos — não constam mais na tabela das 19h57, o que, por si só, não comprova a normalização integral do fornecimento nem informa horário individual de retorno.",
 "Nos demais municípios da regional, Criciúma concentra o maior registro, com 598 unidades consumidoras sem energia, seguida por Araranguá, com 142. Sombrio subiu de 18 para 56 unidades e Siderópolis registra 1. Somados aos de Balneário Gaivota, os registros fecham as 851 unidades da Regional Criciúma às 19h57.",
 "Em toda Santa Catarina, o painel das 19h57 mostrava 44.538 unidades consumidoras sem energia, sendo 44.517 por desligamentos acidentais e 21 programados — total estadual abaixo das 63.400 unidades registradas às 18h27.",
 "A comparação é entre dois retratos do painel, o das 18h27 e o das 19h57: ela mostra a mudança dos registros na regional, mas não informa a causa das interrupções, a duração de cada uma nem o horário individual de restabelecimento de cada unidade. A Celesc não informou, no painel, previsão de retorno da energia. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir cooperativas.",
 "Serviço — onde: Balneário Gaivota, Sombrio, Criciúma, Araranguá e Siderópolis; quando: balanço deste sábado (26), atualizado às 19h57; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo aplicativo da companhia ou pela agência web. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]

corpo = atualizacao + [
 "Balanço anterior — painel das 18h27, preservado abaixo:",
] + corpo_anterior[1:7] + corpo_anterior[7:37] + [
 "Por Maikon Cristian — Portal LivreSom, com informações do painel Informa Celesc. Narração: repórter do Portal LivreSom.",
]
assert len(corpo) == 45, len(corpo)

art.update({
 "titulo": "🔴 URGENTE: Gaivota recua de 827 para 54 unidades sem energia e Regional Criciúma cai para 851 neste sábado (26), diz Celesc",
 "subtitulo": "Painel Informa Celesc das 19h57 mostra Balneário Gaivota com 54 unidades consumidoras sem energia, queda de 93,5% desde as 18h27; Sombrio sobe de 18 para 56, Criciúma concentra 598 e Araranguá, 142. Normalização integral, causa e previsão de retorno não foram informadas",
 "resumo": "Balneário Gaivota recuou de 827 para 54 unidades consumidoras sem energia às 19h57 deste sábado (26), queda de 93,5%; Sombrio subiu de 18 para 56 e a Regional Criciúma caiu para 851, segundo o painel Informa Celesc",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota",
 "cidades_keys": ["gaivota", "sombrio", "ararangua", "criciuma",
                  "arroio-do-silva", "santa-rosa-do-sul", "passo-de-torres",
                  "jacinto-machado"],
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Quadro comparativo da energia, 26/12 às 19h57 — arte Portal LivreSom / fonte Informa Celesc",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 19h57 de 26/12/2026: Balneário Gaivota recua de 827 para 54 unidades consumidoras sem energia, queda de 93,5% desde as 18h27; Regional Criciúma com 851 e Sombrio com 56; em Gaivota, Praia da Lagoinha com 53 e Lagoa de Fora com 1; demais municípios: Criciúma 598, Araranguá 142 e Siderópolis 1",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 19h57 de 26/12/2026 (balanços anteriores das 18h27, das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e das 11h57 reconferido às 12h00)",
 "fontes": [
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 19h57",
    "slug_curto": "CELESC2026-10"},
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
 "label": "Serviço · Balneário Gaivota · 26/12, 12:00 · atualizado às 19:57",
 "audio": audio, "corpo": corpo,
})

# ---- áudio novo v8: sino + narração 1.15x, voz de Serviço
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

ancora_1957 = "<p>Atualização — 26/12/2026, às 19h57:"
assert ancora_1957 in pagina
bloco_1957 = (
 cards("⚡ Unidades sem energia por município — Regional Criciúma, 19h57", [
  ("Balneário Gaivota: 54", "Recuo de 93,5% desde as 827 unidades das 18h27"),
  ("Criciúma: 598", "Maior registro da regional · Araranguá: 142 unidades"),
  ("Sombrio: 56", "Alta desde as 18 unidades das 18h27 · Siderópolis: 1"),
  ("Regional Criciúma: 851", "Todas acidentais e nenhuma programada; eram 1.587 às 18h27"),
 ]) +
 cards("📍 Em Balneário Gaivota, por bairro — 19h57", [
  ("Praia da Lagoinha: 53", "Quase todo o registro restante do município"),
  ("Lagoa de Fora: 1", "Figueirinha, Palmeira, Capão do Jaques e Fazenda São Carlos fora da tabela"),
  ("SC: 44.538 unidades", "44.517 acidentais e 21 programadas em todo o estado"),
  ("Sem normalização integral", "Painel não comprova retorno total, causa nem horário individual"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou pelo aplicativo"),
 ]))
pagina = pagina.replace(ancora_1957, bloco_1957 + ancora_1957, 1)

for ancora, seg in cards_anteriores.items():
    assert ancora in pagina, ancora
    pagina = pagina.replace(ancora, seg + ancora, 1)

pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
pagina = pagina.replace('"dateModified": "2026-12-26T12:00:00-03:00"',
                        '"dateModified": "2026-12-26T19:57:00-03:00"', 1)
assert '"dateModified": "2026-12-26T19:57:00-03:00"' in pagina
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert audio in pagina
assert all(x in pagina for x in ("CELESC2026-10","CELESC2026-09","CELESC2026-08","CELESC2026-07","CELESC2026-06","CELESC2026-05","CELESC2026-04","CELESC2026-03"))
assert og in pagina and "851" in pagina and "54" in pagina and "44.538" in pagina
assert "1.587" in pagina and "827" in pagina and "665" in pagina and "17.086" in pagina
assert "22.793" in pagina and "30.391" in pagina and "33.726" in pagina and "11.910" in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

# ---- catálogos locais (base = main sincronizada; push reconcilia)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
assert "CELESC2026-10" not in links
links["CELESC2026-10"] = {
    "titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 19h57",
    "url": "https://celgeoweb.celesc.com.br/desktop.html",
    "materia": slug, "criado": "2026-12-26"}
(BASE / "fontes-links.json").write_text(
    json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links CELESC2026-10 ok")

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
