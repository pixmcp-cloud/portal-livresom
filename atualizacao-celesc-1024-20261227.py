#!/usr/bin/env python3
"""Atualização 27/12/2026 10h24 — a pedido de Maikon por e-mail.
CELESC mesma URL: Regional Criciúma 234 (09h27) -> 6.801, todas
acidentais; Criciúma 1 -> 6.571 (96,6% da regional), Sombrio 182,
Arroio do Silva 33, Araranguá 14, Gaivota 1; SC 10.925 (10.706
acidentais, 219 programadas). Sem causa nem prazo de retorno; painel
só cobre a área de concessão da Celesc. Infográfico anexo original
Portal LivreSom. Histórico preservado por edição cirúrgica do HTML."""
import html as H, json, re, subprocess, urllib.parse
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent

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
def paras(textos):
    return ''.join(f'<p>{H.escape(t)}</p>' for t in textos)
def audio_novo(audio, texto, voz):
    mp3 = BASE / "audios" / audio
    if not mp3.exists():
        bruto = mp3.with_name(".bruto-" + mp3.name)
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", voz],
                           input=texto, capture_output=True, text=True, timeout=900)
        print("tts", audio, x.stdout[:300])
        assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
        assert "vdc_5723" in x.stdout, x.stdout[:300]
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:400]
        bruto.unlink()
    print("audio", audio, mp3.stat().st_size)
    return mp3
def falado_num(texto):
    def f(m):
        inteiro, resto = m.group(1), m.group(2)
        return f"{inteiro} mil {int(resto)}" if int(resto) else f"{inteiro} mil"
    texto = re.sub(r"\b(\d{1,3})\.(\d{3})\b", f, texto)
    return texto.replace("%", " por cento").replace("Maikon", "Máikon")

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert len(dados) == 576 and dados[0]["slug"].startswith("telemensagem-alpha")

slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-amesc-celesc-regional-criciuma-6801-criciuma-6571-20261227-1024.webp"
og = "energia-amesc-celesc-regional-criciuma-6801-criciuma-6571-20261227-1024-og.jpg"
audio = slug + "-v16.mp3"
src = Path.home() / "workspace/muse-mail/attachments/celesc_regional_1024.png"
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
    fundo.paste(arte.resize((1120, 630), Image.LANCZOS), (40, 0))
    fundo.save(og_path, "JPEG", quality=86, optimize=True)
    print("og", og, og_path.stat().st_size)

art = next(d for d in dados if d["slug"] == slug)
assert "10h24" not in json.dumps(art, ensure_ascii=False), "já atualizada"
titulo_antigo, subtitulo_antigo, label_antigo = art["titulo"], art["subtitulo"], art["label"]
img_antiga, alt_antigo, credito_antigo = art["imagem"], art["img_alt"], art["imagem_credito"]
corpo_anterior = list(art["corpo"]); fontes_anteriores = list(art["fontes"])
assert len(corpo_anterior) == 87 and fontes_anteriores[0]["slug_curto"] == "CELESC2026-17"

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste domingo, 27/12/2026, atualizado às 10h24. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 27/12/2026, às 10h24: a Regional Criciúma saltou para 6.801 unidades consumidoras sem energia, um agravamento substancial em menos de uma hora. Às 09h27, eram apenas 234 registros: a alta foi de 6.567 unidades em 57 minutos, mais de 29 vezes o total do painel anterior. Todos os 6.801 registros das 10h24 são de desligamentos acidentais.",
 "Criciúma concentra praticamente todo o agravamento: o município saiu de apenas 1 unidade consumidora sem energia às 09h27 para 6.571 às 10h24, o equivalente a 96,6% de todos os registros da Regional Criciúma.",
 "Nos demais municípios da regional, os números são bem menores: Sombrio tem 182 unidades consumidoras sem energia (eram 199 às 09h27), o Balneário Arroio do Silva segue com 33, Araranguá aparece com 14 — o município não constava na tabela das 09h27 — e Balneário Gaivota continua com apenas 1. Somados os registros de Criciúma, Sombrio, Arroio do Silva, Araranguá e Gaivota, fecham-se as 6.801 unidades da regional.",
 "Em toda Santa Catarina, o painel das 10h24 mostrava 10.925 unidades consumidoras sem energia, sendo 10.706 por desligamentos acidentais e 219 programados. Às 09h27, o total estadual era de 3.900 unidades. Só a Regional Criciúma responde por 62,3% de todos os registros do estado neste balanço.",
 "A comparação é entre retratos do painel, o das 09h27 e o das 10h24: ela mostra a mudança dos registros, mas não informa a causa das interrupções, a duração de cada uma ou o horário individual de restabelecimento de cada unidade. A Celesc não informou, no painel, previsão de retorno da energia. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas.",
 "Serviço — onde: Criciúma, Sombrio, Balneário Arroio do Silva, Araranguá e Balneário Gaivota; quando: balanço deste domingo (27), atualizado às 10h24; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo WhatsApp oficial (48) 99860-0067, pelo aplicativo da companhia ou por SMS para 48196 com as palavras SEM LUZ e o número da unidade consumidora, guardando o número do protocolo. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]
corpo = atualizacao + [
 "Balanços anteriores — painéis das 09h27, das 08h27 e das 06h57 deste domingo, atualização das 06h00 e painéis de sábado, preservados abaixo:",
] + corpo_anterior[1:]
assert len(corpo) == 94, len(corpo)

art.update({
 "titulo": "Criciúma concentra 6.571 das 6.801 unidades sem energia da Regional neste domingo (27), diz Celesc",
 "subtitulo": "Painel Informa Celesc das 10h24 mostra a Regional Criciúma saltando de 234 para 6.801 unidades consumidoras sem energia em 57 minutos, todas acidentais; Criciúma saiu de 1 para 6.571 registros, 96,6% da regional, enquanto Sombrio tem 182, Arroio do Silva 33, Araranguá 14 e Gaivota 1. Causa e previsão de retorno não foram informadas",
 "resumo": "A Regional Criciúma saltou de 234 para 6.801 unidades consumidoras sem energia às 10h24 deste domingo (27); Criciúma concentra 6.571 dos registros, segundo o painel Informa Celesc",
 "cidade": "Criciúma", "cidade_key": "criciuma",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Regional Criciúma salta de 234 para 6.801 unidades sem energia às 10h24, 27/12/2026 — Portal LivreSom, fonte Informa Celesc",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 10h24 de 27/12/2026: Regional Criciúma salta de 234 para 6.801 unidades sem energia, todas acidentais; Criciúma 6.571, 96,6% dos registros regionais, Sombrio 182, Balneário Arroio do Silva 33, Araranguá 14 e Balneário Gaivota 1",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 10h24 de 27/12/2026 (comparação com as 09h27 e balanços anteriores das 08h27, das 06h57, das 06h27, das 21h57, das 20h57, das 20h27, das 19h57, das 18h27, das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e das 11h57 de 26/12/2026)",
 "fontes": [{"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 10h24",
             "slug_curto": "CELESC2026-18"}] + fontes_anteriores,
 "label": "Serviço · Criciúma · 26/12, 12:00 · atualizado 27/12, 10:24",
 "audio": audio, "corpo": corpo,
})
texto_audio = falado_num(art["titulo"] + ". " + " ".join(atualizacao[1:]) +
    " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
texto_audio = texto_audio.replace("193", "um nove três").replace("199", "um nove nove")
mp3 = audio_novo(audio, texto_audio, "avocado_v2:vdc_5723_pt_br_2324b424")

bloco = (
 cards("⚡ Regional salta para 6.801 — 10h24", [
  ("Regional Criciúma: 6.801", "Eram 234 às 09h27; alta de 6.567 unidades em 57 minutos, todas acidentais"),
  ("Criciúma: 1 → 6.571", "96,6% de todos os registros da regional neste balanço"),
  ("Sombrio: 182", "Eram 199 às 09h27; segundo maior registro da regional"),
  ("Arroio do Silva: 33 · Araranguá: 14 · Gaivota: 1", "Araranguá não constava na tabela das 09h27"),
 ]) +
 cards("📍 Santa Catarina e serviço — 10h24", [
  ("SC: 10.925 unidades", "10.706 acidentais e 219 programadas; eram 3.900 às 09h27"),
  ("Regional = 62,3% do estado", "6.801 das 10.925 unidades sem energia de Santa Catarina"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou WhatsApp (48) 99860-0067"),
  ("⚠️ Emergência", "Fio caído ou rompido: não se aproxime. Bombeiros 193 · Defesa Civil 199"),
 ]) + paras(atualizacao))

# página: edição cirúrgica preservando histórico
p = BASE / "noticias" / f"{slug}.html"
pagina = p.read_text(encoding="utf-8")
assert art["titulo"] not in pagina
pagina = pagina.replace(titulo_antigo, art["titulo"])
pagina = pagina.replace(subtitulo_antigo, art["subtitulo"])
resumo_meta = art["resumo"][:137].rstrip() + "…" if len(art["resumo"]) > 140 else art["resumo"]
for meta in ('<meta name="description" content="', '<meta property="og:description" content="',
             '<meta name="twitter:description" content="'):
    i = pagina.find(meta)
    if i >= 0:
        j = pagina.index('"', i + len(meta))
        pagina = pagina[:i + len(meta)] + H.escape(resumo_meta, quote=True) + pagina[j:]
assert label_antigo in pagina, label_antigo
pagina = pagina.replace(label_antigo, art["label"], 1)
pagina = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-27T10:24:00-03:00"', pagina, count=1)
assert '"dateModified": "2026-12-27T10:24:00-03:00"' in pagina
pagina = re.sub(r'(<meta name="portal:audio" content=")[^"]+(")',
                lambda m: m.group(1) + "/audios/" + audio + m.group(2), pagina, count=1)
url = f"https://portal.livresom.com/noticias/{slug}.html"
share = urllib.parse.quote(f'{art["titulo"]} — Portal LivreSom {url}')
pagina = re.sub(r'https://wa\.me/\?text=[^"]+', "https://wa.me/?text=" + share, pagina, count=1)
ancora_fontes = '<ul class="pl-fontes-lista">'
assert ancora_fontes in pagina
fonte_html = ('<li><span class="pl-fonte-titulo">Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 10h24</span><br>'
 '<a href="https://fonte.livresom.com/CELESC2026-18" target="_blank" rel="nofollow noopener">fonte.livresom.com/CELESC2026-18</a></li>')
pagina = pagina.replace(ancora_fontes, ancora_fontes + fonte_html, 1)
ancora = "<p>⏳ Validade deste balanço:"
i = pagina.index(ancora)
# inserir antes dos cards do balanço das 09h27 (style que os precede)
j = pagina.rfind("<style>.pl-servico-cards", 0, i)
assert j > 0
pagina = pagina[:j] + bloco + pagina[j:]
pagina = pagina.replace(f"../images/{img_antiga}", f"../images/{img}")
pagina = pagina.replace(H.escape(alt_antigo, quote=True), H.escape(art["img_alt"], quote=True))
pagina = pagina.replace(credito_antigo, art["imagem_credito"])
pagina = re.sub(r'https://portal\.livresom\.com/images/energia-amesc-celesc-[^"]+-og\.jpg',
                f"https://portal.livresom.com/images/{og}", pagina)
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert img in pagina and og in pagina and audio in pagina and art["titulo"] in pagina
assert all(f"CELESC2026-{n:02d}" in pagina for n in range(3, 19))
assert "6.801" in pagina and "6.571" in pagina and "96,6%" in pagina and "10.925" in pagina
p.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina.encode()))

# catálogos
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
assert "CELESC2026-18" not in links
links["CELESC2026-18"] = {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 10h24",
                          "url": "https://celgeoweb.celesc.com.br/desktop.html",
                          "materia": slug, "criado": "2026-12-27"}
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links ok")

sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
sn = re.sub(r"(<loc>https://portal\.livresom\.com/noticias/" + re.escape(slug) +
            r"\.html</loc>.*?<news:title>).*?(</news:title>)",
            lambda m: m.group(1) + H.escape(art["titulo"]) + m.group(2), sn, count=1, flags=re.S)
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemap-news ok")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{audio}"}
print("home-audio", ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

subprocess.run(["python3", "tools/gerar-feed.py"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
print("feed + editorial_municipal ok")
