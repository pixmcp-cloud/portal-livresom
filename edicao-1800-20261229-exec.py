#!/usr/bin/env python3
"""Edicao 18h 29/12/2026: coletor 985 (tempo+festa), 988 Torres, 989 PRF Ano Novo."""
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
    lg = logo.resize((lw, lh))
    pill = Image.new("RGBA", (lw + 28, lh + 20), (0, 0, 0, 150))
    ImageDraw.Draw(pill).rounded_rectangle([0, 0, lw + 27, lh + 19], 14, fill=(0, 0, 0, 150))
    im.paste(pill, (16, 16), pill); im.paste(lg, (30, 26), lg); return im

def inteiro_blur(src, W, Hh):
    esc = max(W / src.width, Hh / src.height)
    bg = src.resize((int(src.width * esc) + 2, int(src.height * esc) + 2)).filter(ImageFilter.GaussianBlur(40))
    bg = bg.crop(((bg.width - W) // 2, (bg.height - Hh) // 2, (bg.width - W) // 2 + W, (bg.height - Hh) // 2 + Hh))
    fg = src.resize((W, int(W * src.height / src.width))) if src.width / src.height >= W / Hh else src.resize((int(Hh * src.width / src.height), Hh))
    bg.paste(fg, ((W - fg.width) // 2, (Hh - fg.height) // 2)); return bg

CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#9a3412);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def cards(titulo, lista):
    return CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">' + ''.join(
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

def capa_og(src_path, capa, og):
    im = Image.open(src_path).convert("RGB")
    for q in (82, 74, 66, 58, 50):
        timbra(inteiro_blur(im, 1200, 800)).save(BASE / "images" / capa, quality=q)
        if (BASE / "images" / capa).stat().st_size <= 120000: break
    print(capa, (BASE / "images" / capa).stat().st_size)
    timbra(inteiro_blur(im, 1200, 630)).save(BASE / "images" / og, quality=82)
    print(og, (BASE / "images" / og).stat().st_size)

def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial", "Jorge Luiz"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 635, len(dados)
ordem_max = max(d.get("ordem", 0) for d in dados)
IMG = Path.home() / "workspace/imagine_media"
exec(open(BASE / "artigos-1800-20261229-dados.py").read())

arts = []
for i, a in enumerate(ARTS):
    capa_og(IMG / a["raw"], a["capa"], a["og"])
    art = {"slug": a["slug"], "data": "2026-12-29", "hora": "18:00",
     "imagem": a["capa"], "img_w": 1200, "img_h": 800, "imagem_tipo": "foto", "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem_max + 1 - i,
     "label": a["label"], "data_cat": "", "data_city": "",
     "autor": "Maikon Cristian", "autor_url": "/", "autor_foto": "",
     "audio": a["slug"] + ".mp3",
     "titulo": a["titulo"], "subtitulo": a["subtitulo"], "resumo": a["resumo"],
     "cidade": a["cidade"], "cidade_key": a["cidade_key"],
     "cidades_keys": a.get("cidades_keys", [a["cidade_key"]]),
     "categoria": a["categoria"], "categoria_key": a["categoria_key"],
     "imagem_credito": a["credito"], "img_alt": a["alt"],
     "fonte_nome": a["fonte_nome"], "fontes": a["fontes"], "corpo": a["corpo"]}
    assert art["slug"] not in {d["slug"] for d in dados}, art["slug"]
    audio(art["audio"], a["tts"], a["voz"])
    arts.append((art, a))

for i, (art, a) in enumerate(arts):
    dados.insert(1 + i, art)

for art, a in arts:
    pagina = gp.render_artigo(art, dados)
    ancora = "<p>" + art["corpo"][1][:40]
    assert ancora in pagina, ancora
    pagina = pagina.replace(ancora, cards(a["cards_titulo"], a["cards"]) + ancora, 1)
    if art["slug"].startswith("sombrio-balneario-gaivota-br-101"):
        pagina = pagina.replace("cobertura anterior da Operação Natal na BR-101 Sul",
            '<a href="/noticias/prf-operacao-natal-2026-br-101-sul-fluxo-restricao-carga.html">cobertura anterior da Operação Natal na BR-101 Sul</a>', 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",
                            f"https://portal.livresom.com/images/{a['og']}")
    pagina = pagina.replace('<meta property="og:image:height" content="800">',
                            '<meta property="og:image:height" content="630">')
    travas(pagina)
    for f in art["fontes"]: assert f["slug_curto"] in pagina
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))

# ---- Item 985: atualiza tempo (v8) e festa Gaivota (v4), mesmas URLs ----
FONTE_TEMPO = {"titulo": "Defesa Civil de Santa Catarina — alerta nº 206415/2026, enviado em 29/12/2026 às 16h24, válido até as 20h30: temporais isolados no Litoral Sul",
               "slug_curto": "TEMPO2026-40"}
UPD_TEMPO = ("Atualização — 29/12 às 18h: a Defesa Civil de Santa Catarina enviou às 16h24 desta terça-feira (29) o alerta nº 206415/2026, "
 "válido até as 20h30, de temporais isolados com raios, rajadas de vento, granizo e alagamentos pontuais no Litoral Sul — incluindo Sombrio e Balneário Gaivota —, "
 "no Planalto Sul, na Grande Florianópolis e no Médio e Alto Vale do Itajaí. Quem for sair nesta noite deve acompanhar os boletins antes de sair de casa. "
 "Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.")
UPD_FESTA = ("Atualização — 29/12 às 18h: a festa dos 31 anos de Balneário Gaivota começa às 19h30 desta terça-feira (29), com o bolo de 31 metros e show da banda GDO, "
 "gratuito. O local segue com divergência nas divulgações: a Prefeitura anuncia o palco da Terceira Avenida, enquanto divulgações anteriores citavam a Avenida Beira-Mar — "
 "o Portal LivreSom não crava um dos dois e atualizará esta matéria com a confirmação. Atenção ao tempo: a Defesa Civil de Santa Catarina enviou às 16h24 o alerta nº 206415/2026, "
 "válido até as 20h30, de temporais isolados com raios, rajadas de vento, granizo e alagamentos pontuais no Litoral Sul, incluindo Balneário Gaivota. "
 "Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.")
CARDS_ALERTA = cards("⛈️ Alerta nº 206415/2026 da Defesa Civil — terça-feira (29), 16h24",
    [("⏰ Validade", ["Até as 20h30 desta terça-feira (29)"]),
     ("📍 Áreas", ["Litoral Sul (Sombrio e Balneário Gaivota)", "Planalto Sul, Grande Florianópolis", "Médio e Alto Vale do Itajaí"]),
     ("⚠️ Riscos", ["Temporais isolados com raios", "Rajadas de vento, granizo", "Alagamentos pontuais"]),
     ("📞 Emergência", ["Defesa Civil: 199", "Corpo de Bombeiros: 193"])])

atualizadas = [
 dict(slug="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo", upd=UPD_TEMPO,
      audio_novo="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo-v8.mp3",
      subtitulo="Defesa Civil (alerta nº 206415/2026, 16h24) alerta para temporais isolados no Litoral Sul até as 20h30 desta terça (29); calor forte na quarta (30) e virada com tempo seco predominante",
      resumo="Sombrio e Balneário Gaivota: Defesa Civil alerta para temporais isolados no Litoral Sul até as 20h30 desta terça (29), com raios, rajadas, granizo e alagamentos pontuais",
      ancora='<h2 class="pl-servico-titulo">⛈️ Aviso nº 231/2026',
      tts=("Atualização do Portal LivreSom. A Defesa Civil de Santa Catarina enviou às dezesseis horas e vinte e quatro minutos desta terça-feira, dia vinte e nove, "
           "o alerta número duzentos e seis mil quatrocentos e quinze de dois mil e vinte e seis, válido até as vinte horas e trinta minutos, de temporais isolados com raios, "
           "rajadas de vento, granizo e alagamentos pontuais no Litoral Sul, incluindo Sombrio e Balneário Gaivota, no Planalto Sul, na Grande Florianópolis e no Médio e Alto Vale do Itajaí. "
           "Em emergência, ligue para a Defesa Civil pelo um nove nove ou para o Corpo de Bombeiros pelo um nove três. Narração: repórter do Portal LivreSom.")),
 dict(slug="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro", upd=UPD_FESTA,
      audio_novo="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro-v4.mp3",
      subtitulo="Festa gratuita às 19h30 desta terça (29), com bolo de 31 metros e GDO; local segue com divergência Terceira Avenida (Prefeitura) × Beira-Mar e Defesa Civil alerta para temporais até as 20h30",
      resumo="Balneário Gaivota 31 anos hoje (29) às 19h30: bolo de 31 metros e GDO, local com divergência Terceira Avenida × Beira-Mar; alerta de temporais até as 20h30",
      ancora='<h2 class="pl-servico-titulo">🎂 É hoje',
      tts=("Atualização do Portal LivreSom. A festa dos trinta e um anos de Balneário Gaivota começa às dezenove horas e trinta minutos desta terça-feira, dia vinte e nove, "
           "com o bolo de trinta e um metros e show da banda G D O, gratuito. O local segue com divergência nas divulgações: a Prefeitura anuncia o palco da Terceira Avenida, "
           "enquanto divulgações anteriores citavam a Avenida Beira-Mar. Atenção ao tempo: a Defesa Civil de Santa Catarina enviou às dezesseis horas e vinte e quatro minutos "
           "o alerta de temporais isolados válido até as vinte horas e trinta minutos no Litoral Sul, incluindo Balneário Gaivota. "
           "Em emergência, ligue para a Defesa Civil pelo um nove nove ou para o Corpo de Bombeiros pelo um nove três. Narração: repórter do Portal LivreSom.")),
]

for u in atualizadas:
    item = next(d for d in dados if d["slug"] == u["slug"])
    assert "206415/2026" not in " ".join(item["corpo"]), u["slug"]
    item["corpo"] = [u["upd"]] + item["corpo"]
    item["subtitulo"] = u["subtitulo"]; item["resumo"] = u["resumo"]
    item["label"] = re.sub(r"atualizado às [^·]+de 29/12", "atualizado às 18:00 de 29/12", item["label"])
    if "atualizado às 18:00" not in item["label"]:
        item["label"] = item["label"] + " · atualizado às 18:00 de 29/12"
    audio_antigo = item["audio"]; item["audio"] = u["audio_novo"]
    if FONTE_TEMPO["slug_curto"] not in {f["slug_curto"] for f in item.get("fontes", [])}:
        item.setdefault("fontes", []).append(FONTE_TEMPO)
    audio(u["audio_novo"], u["tts"], "avocado_v2:vdc_5723")
    p = BASE / "noticias" / (u["slug"] + ".html"); h = p.read_text(encoding="utf-8")
    assert "206415/2026" not in h
    h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-29T18:00:00-03:00"', h, count=1)
    assert audio_antigo in h, audio_antigo
    h = h.replace("/audios/" + audio_antigo, "/audios/" + u["audio_novo"])
    assert u["ancora"] in h, u["ancora"]
    h = h.replace(u["ancora"], CARDS_ALERTA + f"<p>{u['upd']}</p>\n        " + u["ancora"], 1)
    assert "</ul></section>" in h
    h = h.replace("</ul></section>",
        f'<li><span class="pl-fonte-titulo">{FONTE_TEMPO["titulo"]}</span><br>'
        f'<a href="https://fonte.livresom.com/TEMPO2026-40" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-40</a></li></ul></section>', 1)
    travas(h)
    p.write_text(h, encoding="utf-8")
    print("atualizada", u["slug"], item["label"])

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
todos_audios = [(art["slug"], art["audio"]) for art, a in arts] + [(u["slug"], u["audio_novo"]) for u in atualizadas]
for slug, nome in todos_audios:
    mp3 = BASE / "audios" / nome
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                         capture_output=True, text=True)
    ha[slug] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{nome}"}
    vol = subprocess.run(["ffmpeg", "-i", str(mp3), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    print("home-audio", slug, ha[slug],
          [l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), dados[0]["slug"], dados[1]["slug"], dados[2]["slug"])

for art, a in arts:
    for f in art["fontes"]:
        r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", f["slug_curto"], f["titulo"],
                            a["fonte_url"], art["slug"]], cwd=BASE, capture_output=True, text=True)
        print("fonte", f["slug_curto"], r.stdout, r.stderr); assert r.returncode == 0
r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", "TEMPO2026-40", FONTE_TEMPO["titulo"],
                    "https://recebiumalerta.uape.com.br/sc/alerta-moderado-de-tempestade-local-convectiva-206415-2026",
                    atualizadas[0]["slug"]], cwd=BASE, capture_output=True, text=True)
print("fonte TEMPO2026-40", r.stdout, r.stderr); assert r.returncode == 0

agora = datetime(2026, 12, 29, 18, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for u in atualizadas:
    sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + u["slug"] + r'\.html</loc>\s*<lastmod>)[^<]+',
                r'\g<1>2026-12-29', sm)
for art, a in reversed(arts):
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>",
            f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-29</lastmod>\n"
            "    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-29T18:00:00-03:00</news:publication_date>\n"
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
print("OK edicao 18h")
