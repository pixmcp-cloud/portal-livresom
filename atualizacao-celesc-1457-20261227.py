#!/usr/bin/env python3
"""Atualização 27/12/2026 14h57 — a pedido de Maikon por e-mail.
CELESC mesma URL: Regional Criciúma 299, todas acidentais (eram 284
às 11h27); Gaivota 54 -> 1 (Lagoa de Fora), Sombrio 182 -> 122,
Araranguá 92, Arroio do Silva 33, Santa Rosa do Sul 26, Maracajá 24,
Criciúma 1; SC 8.935 (8.704 acidentais, 231 programadas). Sem afirmar
normalização completa, causa ou horário de retorno; painel só cobre a
área de concessão da Celesc, sem cooperativas. Infográfico anexo
original Portal LivreSom. Histórico preservado, edição cirúrgica."""
import hashlib, html as H, json, re, subprocess, urllib.parse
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

# snapshot p/ listar arquivos alterados pelo finalizador
snap = {}
for f in ["index.html","sitemap.xml","sitemap-news.xml","feed.xml"] + [f"cidades/{p.name}" for p in sorted((BASE/"cidades").glob("*.html"))]:
    snap[f] = hashlib.md5((BASE/f).read_bytes()).hexdigest()

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"].startswith("telemensagem-alpha")
slug = "sombrio-7125-unidades-sem-energia-regional-criciuma-11910-celesc-26-dezembro"
img = "energia-amesc-celesc-gaivota-1-sombrio-122-regional-299-20261227-1457.webp"
og = "energia-amesc-celesc-gaivota-1-sombrio-122-regional-299-20261227-1457-og.jpg"
audio = slug + "-v19.mp3"
src = Path.home() / "workspace/muse-mail/attachments/CELESC_2026-12-27_1457.png"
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
assert "14h57" not in json.dumps(art, ensure_ascii=False), "já atualizada"
titulo_antigo, subtitulo_antigo, label_antigo = art["titulo"], art["subtitulo"], art["label"]
img_antiga, alt_antigo, credito_antigo = art["imagem"], art["img_alt"], art["imagem_credito"]
corpo_anterior = list(art["corpo"]); fontes_anteriores = list(art["fontes"])
assert fontes_anteriores[0]["slug_curto"] == "CELESC2026-20"
assert "11:27" in label_antigo and art["audio"].endswith("-v18.mp3")

atualizacao = [
 "⏳ Validade deste balanço: painel Informa Celesc deste domingo, 27/12/2026, atualizado às 14h57. O painel é dinâmico e restrito à área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas: depois disso, confira a atualização mais recente no Portal LivreSom.",
 "Atualização — 27/12/2026, às 14h57: Balneário Gaivota voltou a ter apenas 1 unidade consumidora sem energia, na Lagoa de Fora. Às 11h27, eram 54 registros no município: a queda foi de 53 unidades. Sombrio também recuou, de 182 para 122 unidades sem fornecimento, redução de 60 registros, e segue com o maior total da Regional Criciúma, concentrando 40,8% dos registros regionais.",
 "A Regional Criciúma soma 299 unidades consumidoras sem energia neste balanço, todas por desligamentos acidentais. Às 11h27, eram 284: mesmo com as quedas em Gaivota e Sombrio, o total regional subiu 15 registros, porque Araranguá passou de 14 para 92 unidades, Santa Rosa do Sul aparece com 26 e Maracajá, com 24. O Balneário Arroio do Silva segue com 33 e Criciúma, com 1. Somados Sombrio, Araranguá, Arroio do Silva, Santa Rosa do Sul, Maracajá, Criciúma e Gaivota, fecham-se as 299 unidades da regional.",
 "Em toda Santa Catarina, o painel das 14h57 mostrava 8.935 unidades consumidoras sem energia, sendo 8.704 por desligamentos acidentais e 231 programados. Às 11h27, o total estadual era de 3.640 unidades. A Regional Criciúma responde por 3,3% dos registros do estado neste balanço.",
 "A comparação é entre retratos do painel, o das 11h27 e o das 14h57: a queda dos registros em Gaivota e Sombrio não confirma a normalização completa do fornecimento, a causa das interrupções ou o horário de retorno de cada unidade. Os números são de unidades consumidoras, não de moradores, e o painel cobre somente a área de concessão da Celesc, sem incluir outras distribuidoras ou cooperativas.",
 "Serviço — onde: Sombrio, Araranguá, Balneário Arroio do Silva, Santa Rosa do Sul, Maracajá, Criciúma e Balneário Gaivota; quando: balanço deste domingo (27), atualizado às 14h57; como o morador registra a falta de energia: Celesc pelo 0800 048 0196, ligação gratuita e atendimento 24 horas, pelo WhatsApp oficial (48) 99860-0067, pelo aplicativo da companhia ou por SMS para 48196 com as palavras SEM LUZ e o número da unidade consumidora, guardando o número do protocolo. Nunca se aproxime de fio caído ou rompido: em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
]
corpo = atualizacao + [
 "Balanços anteriores — painéis das 11h27, das 11h00, das 10h24, das 09h27, das 08h27 e das 06h57 deste domingo, atualização das 06h00 e painéis de sábado, preservados abaixo:",
] + corpo_anterior[1:]

cidades = list(art["cidades_keys"])
if "maracaja" not in cidades:
    cidades.append("maracaja")
art.update({
 "titulo": "Gaivota volta a 1 unidade sem energia; Sombrio recua para 122 e Regional Criciúma tem 299",
 "subtitulo": "Painel Informa Celesc das 14h57 mostra Balneário Gaivota caindo de 54 para 1 unidade consumidora sem energia, na Lagoa de Fora, e Sombrio recuando de 182 para 122; a Regional Criciúma soma 299 registros, todos acidentais, com Araranguá em 92, Arroio do Silva em 33, Santa Rosa do Sul em 26, Maracajá em 24 e Criciúma em 1",
 "resumo": "Balneário Gaivota voltou a 1 unidade consumidora sem energia às 14h57 deste domingo (27), na Lagoa de Fora, e Sombrio recuou de 182 para 122, segundo o painel Informa Celesc; a Regional Criciúma soma 299 registros, todos acidentais",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": cidades,
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Gaivota volta a 1 unidade sem energia e Sombrio recua para 122 às 14h57, 27/12/2026 — Portal LivreSom / Informa CELESC",
 "imagem_tipo": "original",
 "img_alt": "Infográfico do Portal LivreSom com dados do painel Informa Celesc das 14h57 de 27/12/2026: Gaivota volta a 1 unidade sem energia, na Lagoa de Fora, Sombrio tem 122 e a Regional Criciúma soma 299 unidades, todas acidentais; Araranguá 92, Arroio do Silva 33, Santa Rosa do Sul 26, Maracajá 24 e Criciúma 1",
 "fonte_nome": "Painel Informa Celesc, Regional Criciúma, atualizado às 14h57 de 27/12/2026 (comparação com as 11h27 e balanços anteriores das 11h00, das 10h24, das 09h27, das 08h27, das 06h57, das 06h27, das 21h57, das 20h57, das 20h27, das 19h57, das 18h27, das 15h27, das 14h03, das 13h27, das 12h57, das 12h27 e das 11h57 de 26/12/2026)",
 "fontes": [{"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 14h57",
             "slug_curto": "CELESC2026-22"}] + fontes_anteriores,
 "label": "Serviço · Sombrio · 26/12, 12:00 · atualizado 27/12, 14:57",
 "audio": audio, "corpo": corpo,
})
texto_audio = falado_num(art["titulo"] + ". " + " ".join(atualizacao[1:]) +
    " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
texto_audio = texto_audio.replace("193", "um nove três").replace("199", "um nove nove")
mp3 = audio_novo(audio, texto_audio, "avocado_v2:vdc_5723_pt_br_2324b424")

bloco = (
 cards("⚡ Gaivota volta a 1; Sombrio recua para 122 — 14h57", [
  ("Gaivota: 54 → 1", "Apenas 1 unidade consumidora sem energia, na Lagoa de Fora; queda de 53 registros desde as 11h27"),
  ("Sombrio: 182 → 122", "Queda de 60 registros; segue com o maior total da regional, 40,8% dos registros"),
  ("Regional Criciúma: 299", "Todas acidentais; eram 284 às 11h27, alta de 15 registros no total regional"),
  ("Araranguá: 14 → 92", "Santa Rosa do Sul tem 26, Maracajá 24, Arroio do Silva segue com 33 e Criciúma, com 1"),
 ]) +
 cards("📍 Santa Catarina e serviço — 14h57", [
  ("SC: 8.935 unidades", "8.704 acidentais e 231 programadas; eram 3.640 às 11h27"),
  ("Regional = 3,3% do estado", "299 das 8.935 unidades sem energia de Santa Catarina"),
  ("☎️ Registrar falta de energia", "Celesc 0800 048 0196, gratuito e 24 horas, ou WhatsApp (48) 99860-0067"),
  ("⚠️ Emergência", "Fio caído ou rompido: não se aproxime. Bombeiros 193 · Defesa Civil 199"),
 ]) + paras(atualizacao))

p = BASE / "noticias" / f"{slug}.html"
pagina = p.read_text(encoding="utf-8")
assert art["titulo"] not in pagina and "14h57" not in pagina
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
pagina = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-27T14:57:00-03:00"', pagina, count=1)
assert '"dateModified": "2026-12-27T14:57:00-03:00"' in pagina
assert '"datePublished": "2026-12-26T12:00:00-03:00"' in pagina
pagina = re.sub(r'(<meta name="portal:audio" content=")[^"]+(")',
                lambda m: m.group(1) + "/audios/" + audio + m.group(2), pagina, count=1)
url = f"https://portal.livresom.com/noticias/{slug}.html"
share = urllib.parse.quote(f'{art["titulo"]} — Portal LivreSom {url}')
pagina = re.sub(r'https://wa\.me/\?text=[^"]+', "https://wa.me/?text=" + share, pagina, count=1)
ancora_fontes = '<ul class="pl-fontes-lista">'
assert ancora_fontes in pagina
fonte_html = ('<li><span class="pl-fonte-titulo">Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 14h57</span><br>'
 '<a href="https://fonte.livresom.com/CELESC2026-22" target="_blank" rel="nofollow noopener">fonte.livresom.com/CELESC2026-22</a></li>')
pagina = pagina.replace(ancora_fontes, ancora_fontes + fonte_html, 1)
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
assert pagina.index("Gaivota volta a 1; Sombrio") < pagina.index("Regional recua para 284")
p.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina.encode()))

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
links = fl.setdefault("links", {})
assert "CELESC2026-22" not in links
links["CELESC2026-22"] = {"titulo": "Informa Celesc — painel de interrupções, Regional Criciúma, 27/12/2026 às 14h57",
                          "url": "https://celgeoweb.celesc.com.br/desktop.html",
                          "materia": slug, "criado": "2026-12-27"}
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("fontes-links ok")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{audio}"}
print("home-audio", ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

subprocess.run(["python3", "tools/gerar-feed.py"], cwd=BASE, check=True)
subprocess.run(["python3", "tools/editorial_municipal.py"], cwd=BASE, check=True)
print("feed + editorial_municipal ok")
alterados = [f for f, h in snap.items() if hashlib.md5((BASE/f).read_bytes()).hexdigest() != h]
print("ALTERADOS", json.dumps(alterados))
(BASE/".tmp-celesc-1457-20261227/alterados.json").write_text(json.dumps(alterados))
