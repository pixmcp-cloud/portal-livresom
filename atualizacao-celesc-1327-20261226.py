#!/usr/bin/env python3
"""Atualização 26/12/2026 13h27 — CELESC: Regional Criciúma cai de
30.391 para 22.793 unidades consumidoras sem energia (-25% entre os
retratos das 12h57 e das 13h27), todas acidentais; Balneário Gaivota
continua com 14.844. Mesma URL da matéria urgente, balanços das
12h57, das 12h27 e das 11h57/12h00 preservados. Araranguá e Jacinto
Machado não constavam na tabela das 13h27, sem comprovar normalização
total nem horário de religamento. Sem causa nem previsão de retorno.
Unidades consumidoras, não moradores; só concessão Celesc."""
import importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"

slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-amesc-celesc-regional-criciuma-22793-gaivota-14844-sombrio-1367-20261226-1327.webp"
og = "energia-amesc-celesc-regional-criciuma-22793-gaivota-14844-sombrio-1367-20261226-1327-og.jpg"
audio = slug + "-v4.mp3"

# ---- capa 16:9 (infográfico anexo do Maikon) + OG 1200x630 sem cortar texto
src = Path.home() / "workspace/muse-mail/attachments/Energia_AMESC_26-12-2026_1327.jpg"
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

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
art = next(d for d in dados if d["slug"] == slug)
assert "22.793" not in json.dumps(art, ensure_ascii=False), "já atualizada"
corpo_anterior = list(art["corpo"])
# corpo_anterior[0]=validade 12h27, [1..6]=atualização 12h27+serviço,
# [7]=marcador do balanço original, [8..11]=original, [12]=assinatura

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste sábado, 26/12/2026, atualizado às 13h27. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 26/12/2026, às 13h27: a Regional Criciúma caiu 25% no número de unidades consumidoras sem energia entre os dois últimos retratos do painel Informa Celesc, passando de 30.391 às 12h57 para 22.793 às 13h27, todas em desligamentos acidentais. Balneário Gaivota, porém, continua com 14.844 unidades sem fornecimento, o maior número da região e igual ao dos balanços anteriores.",
 "Na sequência vêm Criciúma, com 4.382 unidades consumidoras sem energia, Sombrio, com 1.367 — abaixo das 1.972 das 12h57 —, Santa Rosa do Sul, com 1.196 — bem abaixo das 4.384 do retrato anterior —, Içara, com 724, Passo de Torres, com 147, Balneário Arroio do Silva, com 131, Morro da Fumaça, com 1, e Siderópolis, também com 1. Somados, os municípios fecham as 22.793 unidades da Regional Criciúma neste recorte das 13h27.",
 "Araranguá e Jacinto Machado, que tinham 3.793 e 12 unidades sem energia no balanço das 12h57, não constavam na tabela das 13h27. A ausência na tabela, por si só, não comprova a normalização total do fornecimento nos dois municípios nem informa horário de religamento.",
 "Em toda Santa Catarina, o painel das 13h27 mostrava 44.053 unidades consumidoras sem energia, sendo 44.031 por desligamentos acidentais e 22 programados. A Regional Criciúma concentra a maior parte do total estadual neste recorte.",
 "A comparação é entre dois retratos do painel, o das 12h57 e o das 13h27: ela mostra a redução dos registros na regional, mas não prova o horário individual de restabelecimento de cada unidade nem a normalização plena do fornecimento. A Celesc não informou, no painel, a causa dos desligamentos nem previsão de retorno da energia. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir cooperativas.",
 "Serviço — onde: Balneário Gaivota, Criciúma, Sombrio, Santa Rosa do Sul, Içara, Passo de Torres, Balneário Arroio do Silva, Morro da Fumaça e Siderópolis; quando: balanço deste sábado (26), atualizado às 13h27; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo aplicativo da companhia ou pela agência web. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]

corpo = atualizacao + [
 "Balanço anterior — painel das 12h57, preservado abaixo:",
 corpo_anterior[1], corpo_anterior[2], corpo_anterior[3], corpo_anterior[4],
 corpo_anterior[7],
 corpo_anterior[8], corpo_anterior[9], corpo_anterior[10], corpo_anterior[11],
 corpo_anterior[12],
 corpo_anterior[13], corpo_anterior[14], corpo_anterior[15], corpo_anterior[16],
 "Por Maikon Cristian — Portal LivreSom, com informações do painel Informa Celesc. Narração: repórter do Portal LivreSom.",
]

art.update({
 "titulo": "🔴 URGENTE: Regional Criciúma cai 25% e vai a 22.793 unidades sem energia; Gaivota segue com 14.844 neste sábado (26), diz Celesc",
 "subtitulo": "Painel Informa Celesc das 13h27 mostra a Regional Criciúma com 22.793 unidades consumidoras sem energia, ante 30.391 às 12h57; Criciúma tem 4.382, Sombrio cai para 1.367 e Santa Rosa do Sul, para 1.196. Causa e previsão de retorno não foram informadas",
 "resumo": "A Regional Criciúma caiu de 30.391 para 22.793 unidades consumidoras sem energia entre 12h57 e 13h27 deste sábado (26); Balneário Gaivota segue com 14.844, segundo o painel Informa Celesc",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "cidades_keys": ["sombrio", "gaivota", "santa-rosa-do-sul", "ararangua",
                  "criciuma", "passo-de-torres", "arroio-do-silva",
                  "jacinto-machado"],
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Arte Portal LivreSom / fonte Informa Celesc",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 13h27 de 26/12/2026: Regional Criciúma com 22.793 unidades consumidoras sem energia, Balneário Gaivota 14.844, Criciúma 4.382, Sombrio 1.367 e Santa Rosa do Sul 1.196, queda de 25% na regional",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 13h27 de 26/12/2026 (balanços anteriores das 12h57, das 12h27 e das 11h57 reconferido às 12h00)",
 "fontes": [
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 13h27",
    "slug_curto": "CELESC2026-06"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 12h57",
    "slug_curto": "CELESC2026-05"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 12h27",
    "slug_curto": "CELESC2026-04"},
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma e Sombrio, 26/12/2026 às 11h57, reconferido às 12h00",
    "slug_curto": "CELESC2026-03"},
 ],
 "label": "Serviço · Sombrio · 26/12, 12:00 · atualizado às 13:27",
 "audio": audio, "corpo": corpo,
})

# ---- áudio novo v4: sino + narração 1.15x, voz de Serviço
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

ancora_1327 = "<p>Atualização — 26/12/2026, às 13h27:"
assert ancora_1327 in pagina
bloco_1327 = (
 cards("⚡ Unidades sem energia por município — Regional Criciúma, 13h27", [
  ("🔴 Balneário Gaivota: 14.844", "Segue com o maior número da região, igual aos balanços anteriores"),
  ("Criciúma: 4.382", "Sombrio: 1.367, abaixo das 1.972 das 12h57"),
  ("Santa Rosa do Sul: 1.196", "Bem abaixo das 4.384 do retrato das 12h57"),
  ("Regional Criciúma: 22.793", "Queda de 25% desde as 12h57 · Içara: 724 · Passo de Torres: 147"),
 ]) +
 cards("📍 Santa Catarina e serviço — 13h27", [
  ("SC: 44.053 unidades", "44.031 acidentais e 22 programadas em todo o estado"),
  ("Arroio do Silva: 131", "Morro da Fumaça: 1 · Siderópolis: 1 unidade sem energia"),
  ("Araranguá e Jacinto Machado", "Não constavam na tabela das 13h27; sem comprovar normalização total"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou pelo aplicativo"),
 ]))
pagina = pagina.replace(ancora_1327, bloco_1327 + ancora_1327, 1)

ancora = "<p>Atualização — 26/12/2026, às 12h57:"
assert ancora in pagina
bloco_novo = (
 cards("⚡ Balanço anterior por município — Regional Criciúma, 12h57", [
  ("🔴 Balneário Gaivota: 14.844", "Mantém o maior número da região, igual ao retrato das 12h27"),
  ("Santa Rosa do Sul: 4.384", "Criciúma: 4.382, acima das 1.426 das 12h27"),
  ("Araranguá: 3.793", "Sombrio: 1.972, queda de 75,0% desde as 12h27"),
  ("Regional Criciúma: 30.391", "Içara: 724 · Passo de Torres: 147 · Arroio do Silva: 131"),
 ]) +
 cards("📍 Em Sombrio, por localidade — 12h57", [
  ("Centro-Sombrio: 568", "Maior registro restante do município no painel"),
  ("Morro do Cipó: 214", "Cotovelo: 154 unidades sem energia"),
  ("Garuva: 133", "Nova Brasília: 133 · Retiro da União: 131 unidades"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou pelo aplicativo"),
 ]))
pagina = pagina.replace(ancora, bloco_novo + ancora, 1)

ancora_1227 = "<p>Atualização — 26/12/2026, às 12h27:"
assert ancora_1227 in pagina
bloco_1227 = (
 cards("⚡ Balanço anterior por município — Regional Criciúma, 12h27", [
  ("🔴 Balneário Gaivota: 14.844", "Unidades consumidoras sem energia; às 11h57 eram apenas 2"),
  ("🔴 Sombrio: 7.880", "Santa Rosa do Sul: 4.769 unidades sem energia"),
  ("Araranguá: 3.793", "Criciúma: 1.426 · Içara: 724 unidades sem energia"),
  ("Regional Criciúma: 33.726", "Passo de Torres: 147 · Arroio do Silva: 131 · Jacinto Machado: 12"),
 ]) +
 cards("📍 Em Balneário Gaivota, por bairro — 12h27", [
  ("Centro: 4.027", "Soma das duas linhas do painel: 1.872 + 2.155 unidades"),
  ("Jardim Ultramar: 1.905", "Village Dunas: 1.129 · Turimar: 1.105 unidades"),
  ("Lagoa de Fora: 1.055", "Conrado: 893 · Sulmar: 769 unidades sem energia"),
  ("Areias Claras: 672", "Rio Novo: 270 · Celesc 0800 048 0196, gratuito e 24 horas"),
 ]))
pagina = pagina.replace(ancora_1227, bloco_1227 + ancora_1227, 1)

ancora_original = "<p>🔴 URGENTE — Sombrio tem 7.125"
assert ancora_original in pagina
bloco_original = (
 cards("⚡ Balanço original por município — Regional Criciúma, 11h57/12h00", [
  ("🔴 Sombrio: 7.125", "Unidades consumidoras sem energia, todas em desligamentos acidentais"),
  ("🔴 Santa Rosa do Sul: 4.769", "Segundo município mais afetado da regional naquele recorte"),
  ("Jacinto Machado: 12", "Araranguá: 2 · Balneário Gaivota: 2 unidades sem energia"),
  ("Regional Criciúma: 11.910", "Às 10h57 eram 71 unidades; nenhum desligamento programado na regional"),
 ]) +
 cards("📍 Em Sombrio, por bairro — balanço original", [
  ("Januária: 1.937", "Maior número do município no painel das 11h57/12h00"),
  ("Centro: 1.259", "Vila Boa Esperança: 752 unidades sem energia"),
  ("São José: 627", "Nova Brasília: 343 · Raizeira: 334 unidades"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou pelo aplicativo"),
 ]))
pagina = pagina.replace(ancora_original, bloco_original + ancora_original, 1)

pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
pagina = pagina.replace('"dateModified": "2026-12-26T12:00:00-03:00"',
                        '"dateModified": "2026-12-26T13:27:00-03:00"', 1)
assert '"dateModified": "2026-12-26T13:27:00-03:00"' in pagina
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert audio in pagina
assert all(x in pagina for x in ("CELESC2026-06","CELESC2026-05","CELESC2026-04","CELESC2026-03"))
assert og in pagina and "22.793" in pagina and "1.367" in pagina and "14.844" in pagina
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
assert "CELESC2026-06" not in links
links["CELESC2026-06"] = {
    "titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 26/12/2026 às 13h27",
    "url": "https://celgeoweb.celesc.com.br/desktop.html",
    "materia": slug, "criado": "2026-12-26"}
(BASE / "fontes-links.json").write_text(
    json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links CELESC2026-06 ok")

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
