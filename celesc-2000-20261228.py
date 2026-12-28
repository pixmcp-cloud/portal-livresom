#!/usr/bin/env python3
"""Celesc 28/12/2026 19h42 — boletim diário autorizado, edição das 20h.
Matéria NOVA do dia (a mais recente era a de 27/12), sem duplicar texto anterior.
Sem inferir causa, previsão de retorno ou situação de cooperativas."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_SERVICO = "avocado_v2:vdc_5723_pt_br_2324b424"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
print("agora BRT", agora.isoformat())

def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz.split(":")[-1].split("_")[0] in x.stdout or voz in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.4}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

# ---------- capa inédita: card de utilidade pública com os números das 19h42 ----------
capa = "energia-amesc-celesc-gaivota-139-sombrio-58-regional-1777-20261228-1942.webp"
og = capa.replace(".webp", "-og.jpg")
def fonte(sz, bold=True):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
if not (BASE / "images" / capa).exists():
    im = Image.new("RGB", (1200, 675), (7, 22, 43))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 24, 1176, 651], 28, fill=(13, 36, 64))
    d.text((56, 48), "PORTAL LIVRESOM  •  UTILIDADE PÚBLICA", font=fonte(25), fill=(255, 190, 60))
    d.text((56, 92), "Gaivota tem 139 unidades sem energia", font=fonte(46), fill=(255, 255, 255))
    d.text((56, 150), "Celesc • 28/12/2026 às 19h42  |  Regional Criciúma", font=fonte(27, False), fill=(178, 205, 230))
    caixas = [("REGIONAL", "1.777", (96, 180, 255)), ("SOMBRIO", "58", (255, 176, 66)), ("GAIVOTA", "139", (64, 224, 178))]
    for i, (rot, num, cor) in enumerate(caixas):
        x = 56 + i * 372
        d.rounded_rectangle([x, 205, x + 344, 315], 18, fill=(24, 56, 94))
        d.text((x + 26, 222), rot, font=fonte(24), fill=(196, 216, 238))
        d.text((x + 26, 250), num, font=fonte(52), fill=cor)
    d.text((56, 345), "Unidades consumidoras sem energia por município", font=fonte(29), fill=(255, 255, 255))
    linhas = [("Araranguá", 1446), ("Balneário Gaivota", 139), ("Maracajá", 99), ("Sombrio", 58), ("Criciúma", 35)]
    y = 395
    for nome, v in linhas:
        d.text((56, y), nome, font=fonte(24, False), fill=(220, 233, 247))
        largura = max(8, int(560 * v / 1446))
        d.rounded_rectangle([330, y + 4, 330 + largura, y + 26], 8, fill=(96, 160, 230))
        d.text((915, y), f"{v:,}".replace(",", "."), font=fonte(24), fill=(255, 255, 255))
        y += 40
    d.text((56, 600), "Gaivota: Praia Jardim Ultramar  •  Sombrio: Vila Boa Esperança", font=fonte(25), fill=(110, 231, 190))
    im.save(BASE / "images" / capa, "WEBP", quality=86, method=6)
    im.crop((0, 22, 1200, 652)).save(BASE / "images" / og, "JPEG", quality=88, optimize=True)
    print("capa", capa, (BASE / "images" / capa).stat().st_size, og, (BASE / "images" / og).stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 604, len(dados)
slug = "balneario-gaivota-sombrio-celesc-139-58-unidades-sem-energia-segunda-28-dezembro"
assert slug not in {d["slug"] for d in dados}
ordem_max = max(d.get("ordem", 0) for d in dados)

corpo = [
 "O painel oficial da Celesc, consultado às 19h42 desta segunda-feira (28), registra 139 unidades consumidoras sem energia em Balneário Gaivota, todas na Praia Jardim Ultramar, e 58 em Sombrio, todas na Vila Boa Esperança. Na Regional Criciúma, são 1.777 unidades sem energia, todas em desligamentos acidentais.",
 "O maior número da regional está em Araranguá, com 1.446 unidades consumidoras sem energia. Na sequência aparecem Balneário Gaivota, com 139; Maracajá, com 99; Sombrio, com 58; e Criciúma, com 35. Somados, os cinco municípios exibidos no detalhamento regional fecham as 1.777 unidades da Regional Criciúma nesta fotografia das 19h42.",
 "O quadro é bem diferente do boletim da noite de domingo (27), também consultado pelo Portal LivreSom: às 19h45 de domingo, a Regional Criciúma tinha 179 unidades sem energia, com 1 em Balneário Gaivota e 40 em Sombrio. De domingo para esta segunda-feira, o total regional passou de 179 para 1.777, Balneário Gaivota foi de 1 para 139 e Sombrio, de 40 para 58.",
 "Em toda a área de concessão da Celesc, o painel das 19h42 mostra 5.807 unidades consumidoras sem energia — 5.792 em desligamentos acidentais e 15 em desligamentos programados —, o equivalente a 0,15% das 3.912.511 unidades atendidas pela companhia. Os números são a fotografia do momento da consulta e mudam conforme o fornecimento é restabelecido ou novas ocorrências são registradas.",
 "Serviço — falta de energia ou fio caído: Celesc pelo 0800 048 0196. Em emergência, com risco de queda de árvore ou poste, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193. O Portal LivreSom atualizará o balanço no próximo boletim do painel oficial.",
 "Por Maikon Cristian — Portal LivreSom, com informações do painel oficial da Celesc. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": slug, "data": "2026-12-28", "hora": "20:00",
 "imagem": capa, "img_w": 1200, "img_h": 675,
 "imagem_tipo": "grafico", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Balneário Gaivota · 28/12, 20:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3",
 "titulo": "Celesc registra 139 unidades sem energia em Balneário Gaivota e 58 em Sombrio nesta segunda-feira",
 "subtitulo": "Painel das 19h42: Regional Criciúma tem 1.777 unidades sem energia, com Araranguá concentrando 1.446; na Gaivota, todas estão na Praia Jardim Ultramar, e em Sombrio, na Vila Boa Esperança",
 "resumo": "Celesc às 19h42 desta segunda (28): Balneário Gaivota tem 139 unidades sem energia na Praia Jardim Ultramar e Sombrio, 58 na Vila Boa Esperança; Regional Criciúma soma 1.777, com Araranguá em 1.446",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota",
 "cidades_keys": ["gaivota", "sombrio", "ararangua", "maracaja", "criciuma"],
 "categoria": "Serviço", "categoria_key": "servico",
 "imagem_credito": "Arte: Portal LivreSom, com dados do painel oficial da Celesc de 28/12/2026 às 19h42",
 "img_alt": "Card do Portal LivreSom com o balanço da Celesc das 19h42 de 28/12/2026: Regional Criciúma 1.777 unidades sem energia, Sombrio 58 e Balneário Gaivota 139; por município, Araranguá 1.446, Balneário Gaivota 139, Maracajá 99, Sombrio 58 e Criciúma 35",
 "fonte_nome": "Painel oficial da Celesc (Informa Celesc), consulta de 28/12/2026 às 19h42",
 "fontes": [{"titulo": "Informa Celesc — painel oficial de interrupções, Regional Criciúma, 28/12/2026 às 19h42",
             "slug_curto": "CELESC2026-24"}],
 "corpo": corpo,
}
texto_audio = (
 "Celesc registra cento e trinta e nove unidades sem energia em Balneário Gaivota e cinquenta e oito em Sombrio nesta segunda-feira. "
 "O painel oficial da Celesc, consultado às dezenove horas e quarenta e dois minutos desta segunda-feira, dia vinte e oito, registra cento e trinta e nove unidades consumidoras sem energia em Balneário Gaivota, todas na Praia Jardim Ultramar, e cinquenta e oito em Sombrio, todas na Vila Boa Esperança. "
 "Na Regional Criciúma, são mil, setecentas e setenta e sete unidades sem energia, todas em desligamentos acidentais. O maior número está em Araranguá, com mil, quatrocentas e quarenta e seis unidades. Depois vêm Balneário Gaivota, com cento e trinta e nove; Maracajá, com noventa e nove; Sombrio, com cinquenta e oito; e Criciúma, com trinta e cinco. "
 "No boletim da noite de domingo, a regional tinha cento e setenta e nove unidades sem energia, com uma na Gaivota e quarenta em Sombrio. "
 "Em toda a área de concessão da Celesc, são cinco mil, oitocentas e sete unidades sem energia, zero vírgula quinze por cento do total atendido. "
 "Serviço: falta de energia ou fio caído, Celesc pelo zero oitocentos, zero quarenta e oito, zero cento e noventa e seis. Emergência: Defesa Civil, cento e noventa e nove; Corpo de Bombeiros, cento e noventa e três. "
 "Por Máikon Cristian, Portal LivreSom, com informações do painel oficial da Celesc. Narração: repórter do Portal LivreSom.")
audio(art["audio"], texto_audio, VOZ_SERVICO)
dados.insert(1, art)
print("topo:", [(d["ordem"], d["slug"]) for d in dados[:4]])

pagina = gp.render_artigo(art, dados)
ancora = "<p>O painel oficial da Celesc"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("⚡ Celesc às 19h42 — unidades sem energia", [
   ("Balneário Gaivota: 139", "Todas na Praia Jardim Ultramar — domingo eram 1"),
   ("Sombrio: 58", "Todas na Vila Boa Esperança — domingo eram 40"),
   ("Araranguá: 1.446", "Maior número da Regional Criciúma nesta segunda-feira"),
   ("Regional Criciúma: 1.777", "Todas em desligamentos acidentais — domingo eram 179"),
   ("Maracajá: 99 · Criciúma: 35", "Completam os municípios exibidos no detalhamento regional"),
   ("☎️ Falta de energia: 0800 048 0196", "Celesc — emergência: Defesa Civil 199 e Bombeiros 193"),
 ]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert "CELESC2026-24" in pagina and "1.777" in pagina and "Jardim Ultramar" in pagina
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-28T20:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter, removidos = set(), [], []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=15):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", len(removidos))
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
mp3 = BASE / "audios" / art["audio"]
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[slug])
