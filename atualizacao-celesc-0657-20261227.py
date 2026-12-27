#!/usr/bin/env python3
"""Atualização 27/12/2026 06h57 — CELESC: Regional Criciúma recua de
1.058 (06h27) para 462 unidades consumidoras sem energia (-596,
-56,3%, todas acidentais). Criciúma 670 -> 75; Sombrio 161 e
Balneário Gaivota 54 sem alteração em relação às 06h27; Araranguá
124, Balneário Arroio do Silva 33 e Forquilhinha 15. Siderópolis
deixou de aparecer na tabela (não prova restabelecimento integral).
SC: 4.919 unidades (4.918 acidentais, 1 programada). Mesma URL,
balanços anteriores preservados. Sem presumir causa nem hora de
retorno; só concessão Celesc, sem outras distribuidoras/cooperativas.
Fonte: painel Informa Celesc verificado por Maikon, e-mail 07h02."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"

slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-amesc-celesc-regional-criciuma-462-sombrio-161-gaivota-54-20261227-0657.webp"
og = "energia-amesc-celesc-regional-criciuma-462-sombrio-161-gaivota-54-20261227-0657-og.jpg"
audio = slug + "-v13.mp3"

# ---- capa 16:9 (infográfico anexo do Maikon) + OG 1200x630 sem cortar texto
src = Path.home() / "workspace/muse-mail/attachments/CELESC_2026-12-27_0657.png"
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

# ---- cards da atualização das 06h00, extraídos da página vigente
pagina_anterior = (BASE / "noticias" / f"{slug}.html").read_text(encoding="utf-8")
def segmento_cards(ancora):
    i = pagina_anterior.index(ancora)
    j = pagina_anterior.rfind("</p>", 0, i)
    assert j >= 0
    seg = pagina_anterior[j + 4:i]
    assert "pl-servico-cards" in seg, ancora
    return seg
ancora_0600 = "<p>Atualização — 27/12/2026 hr06:00"
cards_0600 = segmento_cards(ancora_0600)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
art = next(d for d in dados if d["slug"] == slug)
assert "06h57" not in json.dumps(art, ensure_ascii=False), "já atualizada"
corpo_anterior = list(art["corpo"])
fontes_anteriores = list(art["fontes"])
assert len(corpo_anterior) == 66, len(corpo_anterior)
assert corpo_anterior[1].startswith("Atualização — 27/12/2026 hr06:00")
assert fontes_anteriores[0]["slug_curto"] == "CELESC2026-14"

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste domingo, 27/12/2026, atualizado às 06h57. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 27/12/2026, às 06h57: a Regional Criciúma recuou para 462 unidades consumidoras sem energia, uma queda de 596 unidades em meia hora — às 06h27 eram 1.058, uma redução de 56,3%. Todos os 462 registros das 06h57 são de desligamentos acidentais. A maior queda foi em Criciúma, que passou de 670 para 75 unidades sem fornecimento no mesmo intervalo.",
 "Sombrio e Balneário Gaivota seguem nos mesmos totais do painel das 06h27: Sombrio com 161 unidades consumidoras sem energia, agora o maior registro da Regional Criciúma, e Balneário Gaivota com 54. Na noite de sábado, no balanço das 21h57, a Gaivota tinha 234 unidades sem energia, 180 delas na Praia Sulmar, e Sombrio tinha 78.",
 "Completam o balanço regional das 06h57 Araranguá, com 124 unidades consumidoras sem energia, o Balneário Arroio do Silva, com 33, e Forquilhinha, com 15. Somados aos de Sombrio, Criciúma e Balneário Gaivota, os registros fecham as 462 unidades da Regional Criciúma. Siderópolis deixou de aparecer na tabela do painel das 06h57, o que por si só não confirma o restabelecimento integral no município.",
 "Em toda Santa Catarina, o painel das 06h57 mostrava 4.919 unidades consumidoras sem energia, sendo 4.918 por desligamentos acidentais e 1 programado.",
 "A comparação é entre retratos do painel, o das 06h27 e o das 06h57: ela mostra a mudança dos registros, mas não informa a causa das interrupções, a duração de cada uma nem o horário individual de restabelecimento de cada unidade, e ainda há 161 unidades sem energia em Sombrio, 54 na Gaivota e 462 na regional. A Celesc não informou, no painel, previsão de retorno da energia. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas.",
 "Serviço — onde: Sombrio, Balneário Gaivota, Criciúma, Araranguá, Balneário Arroio do Silva e Forquilhinha; quando: balanço deste domingo (27), atualizado às 06h57; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo WhatsApp oficial (48) 99860-0067, pelo aplicativo da companhia ou por SMS para 48196 com as palavras SEM LUZ e o número da unidade consumidora, guardando o número do protocolo. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]

corpo = atualizacao + [
 "Balanços anteriores — atualização das 06h00 deste domingo e painel das 21h57 de sábado, preservados abaixo:",
] + corpo_anterior[1:]
assert len(corpo) == 73, len(corpo)

art.update({
 "titulo": "Sombrio segue com 161 unidades sem energia e Gaivota com 54 neste domingo (27); Regional Criciúma recua para 462, diz Celesc",
 "subtitulo": "Painel Informa Celesc das 06h57 mostra a Regional Criciúma caindo de 1.058 para 462 unidades consumidoras sem energia em meia hora, com Criciúma recuando de 670 para 75; Sombrio, com 161, e Balneário Gaivota, com 54, seguem sem alteração. Causa e previsão de retorno não foram informadas",
 "resumo": "Regional Criciúma recuou para 462 unidades consumidoras sem energia às 06h57 deste domingo (27), queda de 56,3% em meia hora; Sombrio segue com 161 unidades e Balneário Gaivota com 54, segundo o painel Informa Celesc",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "cidades_keys": ["sombrio", "gaivota", "criciuma", "ararangua",
                  "arroio-do-silva", "santa-rosa-do-sul", "passo-de-torres",
                  "jacinto-machado"],
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Interrupções na Regional Criciúma às 06h57 e comparação com 06h27, 27/12/2026 — Portal LivreSom, fonte Informa Celesc",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 06h57 de 27/12/2026: interrupções caem 56,3% na Regional Criciúma, de 1.058 às 06h27 para 462 às 06h57; Sombrio 161, Araranguá 124, Criciúma 75, Balneário Gaivota 54, Balneário Arroio do Silva 33 e Forquilhinha 15",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 06h57 de 27/12/2026 (comparação com as 06h27 e balanços anteriores das 21h57, das 20h57, das 20h27, das 19h57, das 18h27, das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e das 11h57 de 26/12/2026)",
 "fontes": [
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 06h57",
    "slug_curto": "CELESC2026-15"},
 ] + fontes_anteriores,
 "label": "Serviço · Sombrio · 26/12, 12:00 · atualizado 27/12, 06:57",
 "audio": audio, "corpo": corpo,
})

# ---- áudio novo v13: só o balanço novo, sino + narração 1.15x, voz de Serviço
mp3 = BASE / "audios" / audio
if not mp3.exists():
    texto = (art["titulo"] + ". " + " ".join(atualizacao[1:]) +
             " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
    def falado(m):
        inteiro, resto = m.group(1), m.group(2)
        return f"{inteiro} mil {int(resto)}" if int(resto) else f"{inteiro} mil"
    texto = re.sub(r"\b(\d{1,3})\.(\d{3})\b", falado, texto)
    texto = texto.replace("56,3%", "56,3 por cento").replace("Maikon", "Máikon")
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

ancora_0657 = "<p>Atualização — 27/12/2026, às 06h57:"
assert ancora_0657 in pagina
bloco_0657 = (
 cards("⚡ Regional Criciúma recua — 06h57", [
  ("Regional Criciúma: 462", "Eram 1.058 às 06h27; queda de 596 unidades, 56,3% em meia hora, todas acidentais"),
  ("Criciúma: 75", "Maior queda do intervalo: eram 670 unidades às 06h27"),
  ("Sombrio: 161", "Sem alteração em relação às 06h27; maior registro da regional"),
  ("Balneário Gaivota: 54", "Sem alteração em relação às 06h27; eram 234 às 21h57 de sábado"),
 ]) +
 cards("⚡ Unidades sem energia por município — 06h57", [
  ("Sombrio: 161 · Araranguá: 124", "Registros do painel Informa Celesc das 06h57"),
  ("Criciúma: 75 · Balneário Gaivota: 54", "Criciúma recuou de 670; Gaivota sem alteração"),
  ("Arroio do Silva: 33 · Forquilhinha: 15", "Fecham as 462 unidades da Regional Criciúma"),
 ]) +
 cards("📍 Santa Catarina e serviço — 06h57", [
  ("SC: 4.919 unidades", "4.918 acidentais e 1 programada em todo o estado"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou WhatsApp (48) 99860-0067"),
  ("⚠️ Emergência", "Fio caído ou rompido: não se aproxime. Bombeiros 193 · Defesa Civil 199"),
 ]))
pagina = pagina.replace(ancora_0657, bloco_0657 + ancora_0657, 1)

assert ancora_0600 in pagina
pagina = pagina.replace(ancora_0600, cards_0600 + ancora_0600, 1)

pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
if '"dateModified": "2026-12-27T06:57:00-03:00"' not in pagina:
    pagina = re.sub(r'"dateModified": "[^"]+"',
                    '"dateModified": "2026-12-27T06:57:00-03:00"', pagina, count=1)
assert '"dateModified": "2026-12-27T06:57:00-03:00"' in pagina
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert audio in pagina
assert all(f"CELESC2026-{n:02d}" in pagina for n in range(3, 16))
assert og in pagina and "462" in pagina and "1.058" in pagina and "56,3%" in pagina
assert "Sombrio" in pagina and "161" in pagina and "Gaivota" in pagina and "54" in pagina
assert "4.919" in pagina and "4.918" in pagina and "234" in pagina and "1.180" in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina.encode()))

# ---- catálogos locais (base = main sincronizada; push reconcilia)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
assert "CELESC2026-15" not in links
links["CELESC2026-15"] = {
    "titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 06h57",
    "url": "https://celgeoweb.celesc.com.br/desktop.html",
    "materia": slug, "criado": "2026-12-27"}
(BASE / "fontes-links.json").write_text(
    json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links CELESC2026-15 ok")

# sitemap-news: título novo, publication_date original preservada
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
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
