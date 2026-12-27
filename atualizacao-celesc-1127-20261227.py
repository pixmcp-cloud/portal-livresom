#!/usr/bin/env python3
"""Atualização 27/12/2026 11h27 — a pedido de Maikon por e-mail.
CELESC mesma URL: Regional Criciúma 1.761 (11h00) -> 284 (-83,9%),
todas acidentais; Criciúma 1.427 -> 1, Sombrio 182 estável (64,1% da
regional), Gaivota 1 -> 54, Arroio do Silva 137 -> 33, Araranguá 14;
SC 3.640 (3.638 acidentais, 2 programadas). Sem afirmar retorno
integral, causa ou horário individual; painel só cobre a área de
concessão da Celesc, sem cooperativas. Infográfico anexo original
Portal LivreSom / Informa CELESC. Histórico preservado por edição
cirúrgica do HTML."""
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
img = "energia-amesc-celesc-regional-criciuma-284-sombrio-182-gaivota-54-20261227-1127.webp"
og = "energia-amesc-celesc-regional-criciuma-284-sombrio-182-gaivota-54-20261227-1127-og.jpg"
audio = slug + "-v18.mp3"
src = Path.home() / "workspace/muse-mail/attachments/CELESC_2026-12-27_1127.png"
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
assert "às 11h27" not in json.dumps(art, ensure_ascii=False), "já atualizada"
titulo_antigo, subtitulo_antigo, label_antigo = art["titulo"], art["subtitulo"], art["label"]
img_antiga, alt_antigo, credito_antigo = art["imagem"], art["img_alt"], art["imagem_credito"]
corpo_anterior = list(art["corpo"]); fontes_anteriores = list(art["fontes"])
assert len(corpo_anterior) == 101 and fontes_anteriores[0]["slug_curto"] == "CELESC2026-19"
assert "11:00" in label_antigo and art["audio"].endswith("-v17.mp3")

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste domingo, 27/12/2026, atualizado às 11h27. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 27/12/2026, às 11h27: a Regional Criciúma recuou para 284 unidades consumidoras sem energia, uma queda de 1.477 unidades em 27 minutos. Às 11h00, eram 1.761 registros: a redução foi de 83,9%. Todos os 284 registros das 11h27 são de desligamentos acidentais.",
 "A maior queda foi em Criciúma: o município passou de 1.427 unidades consumidoras sem energia às 11h00 para apenas 1 às 11h27, redução de 1.426 registros. Com isso, o maior foco da regional passou a ser Sombrio, que segue com 182 unidades sem fornecimento, sem alteração em relação ao painel das 11h00, e concentra 64,1% de todos os registros da Regional Criciúma.",
 "Balneário Gaivota foi na direção contrária: subiu de 1 para 54 unidades consumidoras sem energia, alta de 53 registros no intervalo, e passou a ter o segundo maior total da regional. O Balneário Arroio do Silva recuou de 137 para 33 unidades, queda de 104 registros, ou 75,9%, e Araranguá permanece com 14. Somados Sombrio, Gaivota, Arroio do Silva, Araranguá e Criciúma, fecham-se as 284 unidades da regional.",
 "Em toda Santa Catarina, o painel das 11h27 mostrava 3.640 unidades consumidoras sem energia, sendo 3.638 por desligamentos acidentais e 2 programados. Às 11h00, o total estadual era de 5.026 unidades: a queda foi de 1.386 registros, ou 27,6%. A Regional Criciúma responde por 7,8% dos registros do estado neste balanço.",
 "A comparação é entre retratos do painel, o das 11h00 e o das 11h27: ela mostra a mudança dos registros, mas não confirma o retorno integral do fornecimento, a causa das interrupções, a duração de cada uma ou o horário individual de restabelecimento de cada unidade. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas.",
 "Serviço — onde: Sombrio, Balneário Gaivota, Balneário Arroio do Silva, Araranguá e Criciúma; quando: balanço deste domingo (27), atualizado às 11h27; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo WhatsApp oficial (48) 99860-0067, pelo aplicativo da companhia ou por SMS para 48196 com as palavras SEM LUZ e o número da unidade consumidora, guardando o número do protocolo. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]
corpo = atualizacao + [
 "Balanços anteriores — painéis das 11h00, das 10h24, das 09h27, das 08h27 e das 06h57 deste domingo, atualização das 06h00 e painéis de sábado, preservados abaixo:",
] + corpo_anterior[1:]
assert len(corpo) == 108, len(corpo)

art.update({
 "titulo": "Regional Criciúma recua 83,9% para 284 unidades sem energia; Sombrio tem 182 e Gaivota volta a 54",
 "subtitulo": "Painel Informa Celesc das 11h27 mostra a Regional Criciúma caindo de 1.761 para 284 unidades consumidoras sem energia em 27 minutos, todas acidentais; Criciúma recuou de 1.427 para 1 registro, Sombrio segue com 182 e concentra 64,1% do total regional, Gaivota subiu de 1 para 54, Arroio do Silva tem 33 e Araranguá, 14",
 "resumo": "A Regional Criciúma recuou de 1.761 para 284 unidades consumidoras sem energia às 11h27 deste domingo (27), queda de 83,9%, segundo o painel Informa Celesc; Sombrio concentra 182 registros e Balneário Gaivota voltou a 54",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Regional Criciúma recua de 1.761 para 284 unidades sem energia às 11h27, 27/12/2026 — Portal LivreSom / Informa CELESC",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 11h27 de 27/12/2026: Regional Criciúma recua 83,9%, de 1.761 para 284 unidades sem energia, todas acidentais; Sombrio 182, Balneário Gaivota 54, Balneário Arroio do Silva 33, Araranguá 14 e Criciúma 1",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 11h27 de 27/12/2026 (comparação com as 11h00 e balanços anteriores das 10h24, das 09h27, das 08h27, das 06h57, das 06h27, das 21h57, das 20h57, das 20h27, das 19h57, das 18h27, das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e das 11h57 de 26/12/2026)",
 "fontes": [{"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 11h27",
             "slug_curto": "CELESC2026-20"}] + fontes_anteriores,
 "label": "Serviço · Sombrio · 26/12, 12:00 · atualizado 27/12, 11:27",
 "audio": audio, "corpo": corpo,
})
texto_audio = falado_num(art["titulo"] + ". " + " ".join(atualizacao[1:]) +
    " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
texto_audio = texto_audio.replace("193", "um nove três").replace("199", "um nove nove")
mp3 = audio_novo(audio, texto_audio, "avocado_v2:vdc_5723_pt_br_2324b424")

bloco = (
 cards("⚡ Regional recua para 284 — 11h27", [
  ("Regional Criciúma: 284", "Eram 1.761 às 11h00; queda de 1.477 unidades, 83,9% em 27 minutos, todas acidentais"),
  ("Sombrio: 182", "Sem alteração em relação às 11h00; concentra 64,1% dos registros da regional"),
  ("Gaivota: 1 → 54", "Alta de 53 registros; segundo maior total da regional neste balanço"),
  ("Criciúma: 1.427 → 1", "Queda de 1.426 registros; Arroio do Silva recuou de 137 para 33 e Araranguá segue com 14"),
 ]) +
 cards("📍 Santa Catarina e serviço — 11h27", [
  ("SC: 3.640 unidades", "3.638 acidentais e 2 programadas; eram 5.026 às 11h00"),
  ("Regional = 7,8% do estado", "284 das 3.640 unidades sem energia de Santa Catarina"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou WhatsApp (48) 99860-0067"),
  ("⚠️ Emergência", "Fio caído ou rompido: não se aproxime. Bombeiros 193 · Defesa Civil 199"),
 ]) + paras(atualizacao))

# página: edição cirúrgica preservando histórico
p = BASE / "noticias" / f"{slug}.html"
pagina = p.read_text(encoding="utf-8")
assert art["titulo"] not in pagina and "às 11h27" not in pagina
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
pagina = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-27T11:27:00-03:00"', pagina, count=1)
assert '"dateModified": "2026-12-27T11:27:00-03:00"' in pagina
pagina = re.sub(r'(<meta name="portal:audio" content=")[^"]+(")',
                lambda m: m.group(1) + "/audios/" + audio + m.group(2), pagina, count=1)
url = f"https://portal.livresom.com/noticias/{slug}.html"
share = urllib.parse.quote(f'{art["titulo"]} — Portal LivreSom {url}')
pagina = re.sub(r'https://wa\.me/\?text=[^"]+', "https://wa.me/?text=" + share, pagina, count=1)
ancora_fontes = '<ul class="pl-fontes-lista">'
assert ancora_fontes in pagina
fonte_html = ('<li><span class="pl-fonte-titulo">Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 11h27</span><br>'
 '<a href="https://fonte.livresom.com/CELESC2026-20" target="_blank" rel="nofollow noopener">fonte.livresom.com/CELESC2026-20</a></li>')
pagina = pagina.replace(ancora_fontes, ancora_fontes + fonte_html, 1)
# bloco mais recente no topo do corpo, antes dos cards históricos
ancora = "<style>.pl-servico-cards"
j = pagina.index(ancora)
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
assert all(f"CELESC2026-{n:02d}" in pagina for n in range(3, 21))
assert "284" in pagina and "83,9%" in pagina and "3.640" in pagina and "64,1%" in pagina
assert pagina.index("Regional recua para 284") < pagina.index("Regional recua para 1.761")
p.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina.encode()))

# catálogos
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
assert "CELESC2026-20" not in links
links["CELESC2026-20"] = {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 11h27",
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
