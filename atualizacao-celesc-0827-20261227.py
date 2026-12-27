#!/usr/bin/env python3
"""Atualização 27/12/2026 08h27 — CELESC: Balneário Gaivota recua de
54 (06h57) para 1 unidade consumidora sem energia (-98,1%), único
registro no bairro Lagoa de Fora. Regional Criciúma: 447 unidades,
todas acidentais (eram 462 às 06h57); Sombrio sobe de 161 para 199,
Araranguá 124, Criciúma 75, Balneário Arroio do Silva 33 e
Forquilhinha 15, sem alteração nesses quatro. SC: 6.046 unidades
(5.844 acidentais, 202 programadas). Mesma URL, balanços anteriores
preservados. Sem presumir normalização total, causa nem hora de
retorno; só concessão Celesc, sem outras distribuidoras/cooperativas.
Fonte: painel Informa Celesc verificado por Maikon, e-mail 08h32."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"

slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-amesc-celesc-gaivota-1-sombrio-199-regional-criciuma-447-20261227-0827.webp"
og = "energia-amesc-celesc-gaivota-1-sombrio-199-regional-criciuma-447-20261227-0827-og.jpg"
audio = slug + "-v14.mp3"

# ---- capa 16:9 (infográfico anexo do Maikon) + OG 1200x630 sem cortar texto
src = Path.home() / "workspace/muse-mail/attachments/celesc_gaivota_0827.png"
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
ancora_0657 = "<p>Atualização — 27/12/2026, às 06h57:"
ancora_0600 = "<p>Atualização — 27/12/2026 hr06:00"
cards_0657 = segmento_cards(ancora_0657)
cards_0600 = segmento_cards(ancora_0600)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
art = next(d for d in dados if d["slug"] == slug)
assert "08h27" not in json.dumps(art, ensure_ascii=False), "já atualizada"
corpo_anterior = list(art["corpo"])
fontes_anteriores = list(art["fontes"])
assert len(corpo_anterior) == 73, len(corpo_anterior)
assert corpo_anterior[1].startswith("Atualização — 27/12/2026, às 06h57")
assert fontes_anteriores[0]["slug_curto"] == "CELESC2026-15"

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste domingo, 27/12/2026, atualizado às 08h27. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 27/12/2026, às 08h27: Balneário Gaivota recuou para apenas 1 unidade consumidora sem energia, uma queda de 53 unidades em relação ao painel das 06h57, quando eram 54 — uma redução de 98,1%. O único registro do município está no bairro Lagoa de Fora. Na noite de sábado, no balanço das 21h57, a Gaivota tinha 234 unidades sem energia, 180 delas na Praia Sulmar.",
 "A Regional Criciúma passou de 462 unidades consumidoras sem energia às 06h57 para 447 às 08h27, uma queda de 15 unidades, ou 3,2%. Todos os 447 registros das 08h27 são de desligamentos acidentais. Sombrio foi na direção contrária: subiu de 161 para 199 unidades sem fornecimento e segue como o maior registro da regional.",
 "Araranguá, com 124 unidades consumidoras sem energia, Criciúma, com 75, o Balneário Arroio do Silva, com 33, e Forquilhinha, com 15, mantiveram os mesmos totais do painel das 06h57. Somados aos de Sombrio e Balneário Gaivota, os registros fecham as 447 unidades da Regional Criciúma.",
 "Em toda Santa Catarina, o painel das 08h27 mostrava 6.046 unidades consumidoras sem energia, sendo 5.844 por desligamentos acidentais e 202 programados — total estadual acima das 4.919 unidades registradas às 06h57, mesmo com o recuo da Regional Criciúma no mesmo intervalo.",
 "A comparação é entre retratos do painel, o das 06h57 e o das 08h27: ela mostra a mudança dos registros, mas não confirma a normalização total do fornecimento — ainda há 199 unidades sem energia em Sombrio, 447 na regional e 1 na Gaivota — nem informa a causa das interrupções, a duração de cada uma ou o horário individual de restabelecimento de cada unidade. A Celesc não informou, no painel, previsão de retorno da energia. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas.",
 "Serviço — onde: Balneário Gaivota, Sombrio, Araranguá, Criciúma, Balneário Arroio do Silva e Forquilhinha; quando: balanço deste domingo (27), atualizado às 08h27; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo WhatsApp oficial (48) 99860-0067, pelo aplicativo da companhia ou por SMS para 48196 com as palavras SEM LUZ e o número da unidade consumidora, guardando o número do protocolo. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]

corpo = atualizacao + [
 "Balanços anteriores — painel das 06h57 deste domingo, atualização das 06h00 e painel das 21h57 de sábado, preservados abaixo:",
] + corpo_anterior[1:]
assert len(corpo) == 80, len(corpo)

art.update({
 "titulo": "Gaivota recua para 1 unidade sem energia neste domingo (27); Sombrio sobe para 199 e Regional Criciúma tem 447, diz Celesc",
 "subtitulo": "Painel Informa Celesc das 08h27 mostra Balneário Gaivota caindo de 54 para 1 unidade consumidora sem energia, queda de 98,1% desde as 06h57, com o único registro na Lagoa de Fora; Sombrio sobe de 161 para 199 e a Regional Criciúma recua para 447, todas acidentais. Causa e previsão de retorno não foram informadas",
 "resumo": "Balneário Gaivota recuou de 54 para 1 unidade consumidora sem energia às 08h27 deste domingo (27), queda de 98,1% desde as 06h57; Sombrio subiu para 199 e a Regional Criciúma tem 447, segundo o painel Informa Celesc",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "cidades_keys": ["sombrio", "gaivota", "criciuma", "ararangua",
                  "arroio-do-silva", "santa-rosa-do-sul", "passo-de-torres",
                  "jacinto-machado"],
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Balneário Gaivota recua de 54 para 1 unidade sem energia às 08h27, 27/12/2026 — Portal LivreSom, fonte Informa Celesc",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 08h27 de 27/12/2026: Balneário Gaivota recua de 54 para 1 unidade sem energia, queda de 98,1% desde as 06h57, único registro na Lagoa de Fora; Regional Criciúma com 447 unidades, Sombrio 199, Araranguá 124, Criciúma 75, Balneário Arroio do Silva 33 e Forquilhinha 15",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 08h27 de 27/12/2026 (comparação com as 06h57 e balanços anteriores das 06h27, das 21h57, das 20h57, das 20h27, das 19h57, das 18h27, das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e das 11h57 de 26/12/2026)",
 "fontes": [
   {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 08h27",
    "slug_curto": "CELESC2026-16"},
 ] + fontes_anteriores,
 "label": "Serviço · Sombrio · 26/12, 12:00 · atualizado 27/12, 08:27",
 "audio": audio, "corpo": corpo,
})

# ---- áudio novo v14: só o balanço novo, sino + narração 1.15x, voz de Serviço
mp3 = BASE / "audios" / audio
if not mp3.exists():
    texto = (art["titulo"] + ". " + " ".join(atualizacao[1:]) +
             " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
    def falado(m):
        inteiro, resto = m.group(1), m.group(2)
        return f"{inteiro} mil {int(resto)}" if int(resto) else f"{inteiro} mil"
    texto = re.sub(r"\b(\d{1,3})\.(\d{3})\b", falado, texto)
    texto = texto.replace("98,1%", "98,1 por cento").replace("3,2%", "3,2 por cento")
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

ancora_0827 = "<p>Atualização — 27/12/2026, às 08h27:"
assert ancora_0827 in pagina
bloco_0827 = (
 cards("⚡ Gaivota recua para 1 — 08h27", [
  ("Balneário Gaivota: 1", "Eram 54 às 06h57; queda de 53 unidades, 98,1% em uma hora e meia"),
  ("Lagoa de Fora: 1", "Único registro do município no painel das 08h27"),
  ("Regional Criciúma: 447", "Eram 462 às 06h57; queda de 3,2%, todas acidentais"),
  ("Sombrio: 199", "Subiu de 161 às 06h57; maior registro da regional"),
 ]) +
 cards("⚡ Unidades sem energia por município — 08h27", [
  ("Sombrio: 199 · Araranguá: 124", "Sombrio subiu; Araranguá sem alteração desde as 06h57"),
  ("Criciúma: 75 · Arroio do Silva: 33", "Mesmos totais do painel das 06h57"),
  ("Forquilhinha: 15 · Gaivota: 1", "Fecham as 447 unidades da Regional Criciúma"),
 ]) +
 cards("📍 Santa Catarina e serviço — 08h27", [
  ("SC: 6.046 unidades", "5.844 acidentais e 202 programadas em todo o estado"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou WhatsApp (48) 99860-0067"),
  ("⚠️ Emergência", "Fio caído ou rompido: não se aproxime. Bombeiros 193 · Defesa Civil 199"),
 ]))
pagina = pagina.replace(ancora_0827, bloco_0827 + ancora_0827, 1)

assert ancora_0657 in pagina
pagina = pagina.replace(ancora_0657, cards_0657 + ancora_0657, 1)
assert ancora_0600 in pagina
pagina = pagina.replace(ancora_0600, cards_0600 + ancora_0600, 1)

pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
if '"dateModified": "2026-12-27T08:27:00-03:00"' not in pagina:
    pagina = re.sub(r'"dateModified": "[^"]+"',
                    '"dateModified": "2026-12-27T08:27:00-03:00"', pagina, count=1)
assert '"dateModified": "2026-12-27T08:27:00-03:00"' in pagina
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert audio in pagina
assert all(f"CELESC2026-{n:02d}" in pagina for n in range(3, 17))
assert og in pagina and "447" in pagina and "98,1%" in pagina and "Lagoa de Fora" in pagina
assert "Sombrio" in pagina and "199" in pagina and "Gaivota" in pagina
assert "6.046" in pagina and "5.844" in pagina and "462" in pagina and "54" in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina.encode()))

# ---- catálogos locais (base = main sincronizada; push reconcilia)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
assert "CELESC2026-16" not in links
links["CELESC2026-16"] = {
    "titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 08h27",
    "url": "https://celgeoweb.celesc.com.br/desktop.html",
    "materia": slug, "criado": "2026-12-27"}
(BASE / "fontes-links.json").write_text(
    json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links CELESC2026-16 ok")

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
