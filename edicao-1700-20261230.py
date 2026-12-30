#!/usr/bin/env python3
"""Edição 17h 30/12/2026 — executa o coletor 16:21, sem revarrer.
1033 Torres CPSinos (nova, confirmada no site oficial da Prefeitura);
1032 tempo segurado (observação 15h37 não localizada na Defesa Civil);
1031/1027 seguem apurar."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
logo = Image.open(BASE / "images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w, h = im.size; lw = int(w * 0.26); lh = int(logo.height * lw / logo.width)
    lg = logo.resize((lw, lh)); pill = Image.new("RGBA", (lw + 28, lh + 20), (0, 0, 0, 150))
    d = ImageDraw.Draw(pill); d.rounded_rectangle([0, 0, lw + 27, lh + 19], 14, fill=(0, 0, 0, 150))
    im.paste(pill, (16, 16), pill); im.paste(lg, (30, 26), lg); return im
def inteiro_blur(src, W, Hh):
    esc = max(W / src.width, Hh / src.height)
    bg = src.resize((int(src.width * esc) + 2, int(src.height * esc) + 2)).filter(ImageFilter.GaussianBlur(40))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - Hh) // 2, (bg.width - W) // 2 + W, (bg.height - Hh) // 2 + Hh))
    fg = src.resize((W, int(W * src.height / src.width))) if src.width / src.height >= W / Hh else src.resize((int(Hh * src.width / src.height), Hh))
    bg.paste(fg, ((W - fg.width) // 2, (Hh - fg.height) // 2)); return bg
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#COR);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, lista, cor="14532d"):
    return CSS.replace("COR", cor) + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">' + ''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>' + '<br>'.join(l) + '</span></div>' for t, l in lista) + '</div>'
def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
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
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial", "Jorge Luiz"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 653, len(dados)

slug = "torres-prefeito-delci-dimer-recebe-comitiva-cpsinos-consorcio-vale-sinos"
capa = "torres-cpsinos-reuniao-gabinete-20261230-limpo.webp"; og = "torres-cpsinos-reuniao-gabinete-20261230-og-limpo.jpg"
im = Image.open(BASE / ".tmp-edicao-1700-20261230/media-generation-foto-jornal-stica-realista-hor-0-6c01be71-4a22-4e46-b27f-63b54c067859.webp").convert("RGB")
timbra(inteiro_blur(im, 1200, 800)).save(BASE / "images" / capa, quality=86)
timbra(inteiro_blur(im, 1200, 630)).save(BASE / "images" / og, quality=88)
corpo = [
 "O prefeito de Torres, Delci Dimer, recebeu na manhã desta quarta-feira (30), no gabinete, a comitiva do Consórcio Público do Vale do Sinos, o CPSinos. A visita, segundo a Prefeitura, tratou de troca de experiências, soluções conjuntas e fortalecimento de parcerias institucionais entre municípios.",
 "A comitiva foi representada pelo presidente do consórcio e prefeito de Estância Velha, Diego Francisco, e pela diretora executiva, Michele Recktenwald. De Torres, participaram também o secretário de Obras e Serviços Públicos, Mauro Marcelo Dias de Jesus, e o secretário de Planejamento e Participação Cidadã, Rubem Enedir Machado Silveira.",
 "Fundado em agosto de 2016, o CPSinos reúne hoje 18 municípios conveniados no Rio Grande do Sul, como ferramenta de cooperação regional para qualificar serviços e ampliar a capacidade de planejamento e execução de projetos. A Prefeitura não anunciou acordo, adesão de Torres ao consórcio, valor ou prazo; se houver desdobramento, esta matéria será atualizada.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]
art = {"slug": slug, "data": "2026-12-30", "hora": "17:00", "imagem": capa, "img_w": 1200, "img_h": 800,
 "imagem_tipo": "foto", "fonte_url": "", "destaque": False, "secao": "grid",
 "label": "Política · Torres · 30/12, 17:00", "data_cat": "", "data_city": "",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "", "audio": slug + ".mp3",
 "titulo": "Torres: prefeito Delci Dimer recebe comitiva do CPSinos para troca de experiências de gestão",
 "subtitulo": "Encontro no gabinete na manhã desta quarta (30) reuniu o presidente do consórcio, Diego Francisco, e a diretora executiva Michele Recktenwald, sem acordo anunciado",
 "resumo": "Prefeito de Torres, Delci Dimer, recebeu comitiva do CPSinos no gabinete nesta quarta (30) para troca de experiências; nenhum acordo ou adesão foi anunciado",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Política", "categoria_key": "politica",
 "imagem_credito": "Reunião institucional em gabinete de prefeitura. Imagem ilustrativa",
 "img_alt": "Quatro autoridades municipais genéricas conversando ao redor de mesa de madeira em gabinete, com papéis sobre a mesa",
 "fonte_nome": "Prefeitura de Torres, 30/12/2026",
 "fontes": [{"titulo": "Prefeitura de Torres — prefeito Delci Dimer recebe comitiva do Consórcio Público do Vale do Sinos no gabinete, 30/12/2026", "slug_curto": "TORRES2026-14"}],
 "corpo": corpo}
assert slug not in {d["slug"] for d in dados}
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
audio(art["audio"],
 "Torres: prefeito Delci Dimer recebe comitiva do CPSinos para troca de experiências de gestão. "
 "O encontro foi na manhã desta quarta-feira, dia trinta, no gabinete da Prefeitura. "
 "A comitiva do Consórcio Público do Vale do Sinos foi representada pelo presidente do consórcio e prefeito de Estância Velha, Diego Francisco, e pela diretora executiva, Michele Recktenwald. "
 "De Torres, participaram os secretários Mauro Marcelo Dias de Jesus, de Obras e Serviços Públicos, e Rubem Enedir Machado Silveira, de Planejamento e Participação Cidadã. "
 "Fundado em agosto de dois mil e dezesseis, o CPSinos reúne dezoito municípios conveniados. A Prefeitura não anunciou acordo, adesão, valor ou prazo. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k")
# depois da matéria de tempo Sombrio/Gaivota (prioridade das cidades da casa)
pos = next(i for i, d in enumerate(dados) if d["slug"] == "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo") + 1
dados[pos:pos] = [art]
pagina = gp.render_artigo(art, dados)
ancora = "<p>O prefeito de Torres"
assert ancora in pagina
bloco = cards("🤝 Reunião em Torres — quem participou", [
 ("📍 Onde e quando", ["Gabinete da Prefeitura de Torres", "Manhã desta quarta-feira (30)"]),
 ("🏛️ Por Torres", ["Prefeito Delci Dimer", "Mauro Marcelo Dias de Jesus (Obras)", "Rubem Enedir Machado Silveira (Planejamento)"]),
 ("🤝 Pelo CPSinos", ["Diego Francisco, presidente", "Michele Recktenwald, diretora executiva", "Consórcio de 18 municípios, desde 2016"])])
pagina = pagina.replace(ancora, bloco + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa}", f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="800">', '<meta property="og:image:height" content="630">')
travas(pagina); assert "TORRES2026-14" in pagina
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina nova", slug, len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:6]])
r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", "TORRES2026-14", art["fontes"][0]["titulo"],
                    "https://torres.rs.gov.br/2026/12/30/integracao-regional-prefeito-delci-dimer-recebe-comitiva-do-consorcio-publico-do-vale-do-sinos-no-gabinete/", slug],
                   cwd=BASE, capture_output=True, text=True)
print("fonte", r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
ha[slug] = {"seconds": dur(BASE / "audios" / art["audio"]), "src": f"/audios/{art['audio']}"}
print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
agora = datetime(2026, 12, 30, 17, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8"); sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T17:00:00-03:00</news:publication_date>\n"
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
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=10):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", len(removidos))
print("OK edicao 17h")
