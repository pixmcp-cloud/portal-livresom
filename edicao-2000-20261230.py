#!/usr/bin/env python3
"""Edição 20h 30/12/2026 — executa o coletor, sem revarrer.
Item 1043: boletim Celesc 19h42 (35 Regional Criciúma, 4 Sombrio/Morro do Cipó)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
logo = Image.open(BASE / "images/logo-portal-branco.png").convert("RGBA")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def capa_utilidade(W, Hh):
    im = Image.new("RGB", (W, Hh), (6, 24, 54)); d = ImageDraw.Draw(im, "RGBA")
    for y in range(Hh):
        t = y / Hh; d.line([(0, y), (W, y)], fill=(int(6+14*t), int(24+30*t), int(54+60*t)))
    for x in range(0, W, 60): d.line([(x, 0), (x-200, Hh)], fill=(255, 255, 255, 14), width=1)
    lw = int(W * 0.30); lh = int(logo.height * lw / logo.width)
    im.paste(logo.resize((lw, lh)), (40, 30), logo.resize((lw, lh)))
    d.rounded_rectangle([W-330, 36, W-40, 96], 16, fill=(200, 30, 30))
    d.text((W-185, 66), "UTILIDADE", font=ImageFont.truetype(FB, 34), fill="white", anchor="mm")
    d.text((44, 150), "ENERGIA NA REGIÃO", font=ImageFont.truetype(FB, 44), fill=(245, 214, 123))
    d.text((44, 205), "Celesc — quarta (30), às 19h42", font=ImageFont.truetype(FR, 34), fill="white")
    cards = [("35", "unidades sem energia\nRegional Criciúma"), ("4", "em Sombrio\nMorro do Cipó"),
             ("31", "em Criciúma\ntodas acidentais")]
    cw = (W - 88 - 24) // 3; y0 = 285; ch = Hh - y0 - 90
    for i, (num, txt) in enumerate(cards):
        x = 44 + i * (cw + 12)
        d.rounded_rectangle([x, y0, x+cw, y0+ch], 22, fill=(255, 255, 255, 26), outline=(212, 175, 55, 200), width=3)
        d.text((x+cw//2, y0+ch//2-55), num, font=ImageFont.truetype(FB, 120), fill="white", anchor="mm")
        d.multiline_text((x+cw//2, y0+ch//2+55), txt, font=ImageFont.truetype(FR, 30),
                         fill=(220, 232, 255), anchor="mm", align="center", spacing=6)
    d.text((44, Hh-52), "Fonte: painel oficial Informa Celesc · retrato das 19h42, pode mudar",
           font=ImageFont.truetype(FR, 27), fill=(190, 205, 230))
    return im
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#14532d);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, lista):
    return CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">' + ''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>' + '<br>'.join(l) + '</span></div>' for t, l in lista) + '</div>'
def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists(): print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:400]); assert x.returncode == 0 and bruto.exists(), x.stderr[:500]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(mp3)],
                       capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]; bruto.unlink(); print("audio", nome, mp3.stat().st_size)
def dur(mp3):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                         capture_output=True, text=True)
    vol = subprocess.run(["ffmpeg", "-i", str(mp3), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    print(mp3.name, [l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()), 3)
def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial", "Jorge Luiz Pimentel"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 657, len(dados)

slug = "celesc-regional-criciuma-35-unidades-sem-energia-sombrio-4-morro-cipo-30-dezembro-1942"
capa = "energia-celesc-regional-criciuma-35-sombrio-4-20261230-1942-limpo.webp"
og = "energia-celesc-regional-criciuma-35-sombrio-4-20261230-1942-og-limpo.jpg"
capa_utilidade(1200, 800).save(BASE / "images" / capa, quality=88)
capa_utilidade(1200, 630).save(BASE / "images" / og, quality=90)
print("capas", (BASE/"images"/capa).stat().st_size, (BASE/"images"/og).stat().st_size)
corpo = [
 "O painel oficial Informa Celesc registrou, às 19h42 desta quarta-feira (30), 35 unidades consumidoras sem energia na Regional Criciúma, todas em interrupções acidentais e nenhuma programada. No detalhamento por município, são 31 unidades em Criciúma e 4 em Sombrio, todas no bairro Morro do Cipó.",
 "Balneário Gaivota e os demais municípios da AMESC não aparecem na tabela regional nesta consulta, feita entre 19h44 e 19h45. Isso não comprova ausência de interrupções de outras distribuidoras ou cooperativas, e município não exibido no painel não é zero.",
 "Em toda a área de concessão da Celesc em Santa Catarina, o painel marcava 21.703 unidades sem energia no mesmo horário — 21.628 em interrupções acidentais e 75 programadas — de um total de 3.912.780 unidades consumidoras. A maior concentração era em Lages, com 14.352 unidades, todas acidentais.",
 "Ontem (29), também às 19h42, a Regional Criciúma tinha 4 unidades sem energia, todas em Sombrio. Hoje o número de Sombrio permanece 4, mas não é possível afirmar que sejam as mesmas unidades ou interrupções contínuas. O retrato é do horário da consulta e pode mudar a cada atualização do painel; causa e prazo de retorno não foram informados.",
 "Redação do Portal LivreSom, com informações do painel oficial Informa Celesc. Narração: repórter do Portal LivreSom."]
art = {"slug": slug, "data": "2026-12-30", "hora": "20:00", "imagem": capa, "img_w": 1200, "img_h": 800,
 "imagem_tipo": "foto", "fonte_url": "", "destaque": False, "secao": "grid",
 "label": "Cidade · Sombrio · 30/12, 20:00", "data_cat": "", "data_city": "",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "", "audio": slug + ".mp3",
 "titulo": "Celesc registra 35 unidades sem energia na Regional Criciúma; quatro em Sombrio, no Morro do Cipó",
 "subtitulo": "Painel oficial das 19h42 desta quarta (30) mostra 31 unidades sem luz em Criciúma e 4 em Sombrio, todas em interrupções acidentais",
 "resumo": "Às 19h42 desta quarta (30), a Celesc registrava 35 unidades sem energia na Regional Criciúma: 31 em Criciúma e 4 em Sombrio, no Morro do Cipó, todas acidentais",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "criciuma"],
 "categoria": "Cidade", "categoria_key": "cidade",
 "imagem_credito": "Card de utilidade pública com os números do painel Informa Celesc das 19h42 de 30/12/2026",
 "img_alt": "Card azul de utilidade pública: 35 unidades sem energia na Regional Criciúma, 4 em Sombrio no Morro do Cipó e 31 em Criciúma, às 19h42",
 "fonte_nome": "Painel oficial Informa Celesc, dados das 19h42 de 30/12/2026",
 "fontes": [{"titulo": "Informa Celesc — painel oficial de unidades sem energia, Regional Criciúma, 30/12/2026 às 19h42", "slug_curto": "CELESC2026-27"}],
 "corpo": corpo}
assert slug not in {d["slug"] for d in dados}
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
audio(art["audio"],
 "Celesc registra trinta e cinco unidades sem energia na Regional Criciúma; quatro em Sombrio, no Morro do Cipó. "
 "O painel oficial Informa Celesc, às dezenove horas e quarenta e dois minutos desta quarta-feira, dia trinta, mostrava trinta e uma unidades sem luz em Criciúma e quatro em Sombrio, todas em interrupções acidentais e nenhuma programada. "
 "Balneário Gaivota e os demais municípios da AMESC não apareciam na tabela regional nesta consulta. "
 "Em todo o estado, eram vinte e uma mil setecentas e três unidades sem energia, com a maior concentração em Lages. "
 "O retrato é do horário da consulta e pode mudar. Redação do Portal LivreSom, com informações do painel oficial Informa Celesc. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados[1:1] = [art]
pagina = gp.render_artigo(art, dados)
ancora = "<p>O painel oficial Informa Celesc"
assert ancora in pagina
bloco = cards("⚡ Energia — painel Celesc das 19h42 de quarta (30)", [
 ("35 unidades", ["Regional Criciúma", "Todas acidentais, nenhuma programada"]),
 ("📍 Sombrio: 4", ["Todas no bairro Morro do Cipó"]),
 ("📍 Criciúma: 31", ["Maior parte da regional nesta consulta"]),
 ("🕖 Validade", ["Retrato das 19h42 de 30/12/2026", "Número pode mudar a cada consulta"])])
pagina = pagina.replace(ancora, bloco + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa}", f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="800">', '<meta property="og:image:height" content="630">')
travas(pagina); assert "CELESC2026-27" in pagina
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina nova", slug, len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:5]])
r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", "CELESC2026-27",
                    art["fontes"][0]["titulo"], "https://celgeoweb.celesc.com.br/desktop.html", slug],
                   cwd=BASE, capture_output=True, text=True)
print("fonte", r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
ha[slug] = {"seconds": dur(BASE / "audios" / art["audio"]), "src": f"/audios/{art['audio']}"}
print("home-audio", ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
agora = datetime(2026, 12, 30, 20, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8"); sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T20:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn: sn = sn[:idx] + entrada + sn[idx:]
limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter, removidos = set(), [], []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=10):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", len(removidos))
print("OK edicao 20h")
