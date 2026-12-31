#!/usr/bin/env python3
"""Edição 22h 30/12/2026 — executa o coletor 21:21, sem revarrer.
1047 cinema de Sombrio (nova, serviço); 1049 Defesa Civil nº 233/2026
atualizar mesma URL do tempo. 1046/1048/1042/1044 segurados apurar."""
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
assert len(dados) == 658, len(dados)

# ---------- 1049 tempo: atualizar mesma URL (Defesa Civil nº 233/2026) ----------
slug_t = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
item_t = next(d for d in dados if d["slug"] == slug_t)
upd = ("Atualização — 30/12/2026 hr22:00: a Defesa Civil de Santa Catarina prevê temporais isolados nas tardes e noites de quinta-feira (31) e de sexta-feira (1º), "
 "no boletim nº 233/2026, elaborado às 10h desta quarta-feira (30) pelos meteorologistas Augusto Pereira e Jéssica Silva. "
 "A combinação de calor, umidade e ventos em diferentes níveis da atmosfera mantém o tempo instável no estado, com risco moderado para alagamentos, danos na rede elétrica, "
 "queda de galhos e árvores e destelhamentos. Na quinta (31), o abafamento desde a manhã favorece temporais isolados à tarde, com raios, rajadas de vento, eventual granizo "
 "e chuva pontualmente intensa, especialmente no Vale do Itajaí, na Grande Florianópolis e no norte do estado. Na sexta (1º), as temperaturas sobem menos e os temporais "
 "tendem a vir principalmente com chuva intensa, com maior risco de alagamentos e enxurradas pontuais. Para Sombrio e Balneário Gaivota, vale acompanhar os boletins "
 "atualizados antes de sair para o Réveillon na praia. Em emergência, ligue para a Defesa Civil pelo 199 ou para os Bombeiros pelo 193.")
assert upd[:40] not in " ".join(item_t["corpo"])
item_t["corpo"] = [upd] + item_t["corpo"]
item_t["subtitulo"] = "Defesa Civil prevê temporais isolados nas tardes e noites de quinta (31) e sexta (1º), com risco moderado; quem vai ao Réveillon na praia deve acompanhar os boletins"
item_t["resumo"] = "Tempo na virada em Sombrio e Gaivota: Defesa Civil prevê temporais isolados nas tardes/noites de quinta (31) e sexta (1º), risco moderado — emergência: 199 e 193"
item_t["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 22:00 de 30/12", item_t["label"])
antigo = item_t["audio"]; item_t["audio"] = slug_t + "-v16.mp3"
fonte_t = {"titulo": "Defesa Civil SC — boletim nº 233/2026, 30/12/2026 às 10h: temporais isolados e chuva intensa nas tardes e noites de quinta (31/12) e sexta-feira (01/01)",
           "slug_curto": "TEMPO2026-50",
           "url": "https://defesacivil.sc.gov.br/temporais-isolados-e-chuva-intensa-entre-as-tardes-e-noites-de-quinta-31-12-e-sexta-feira-01-01/"}
if fonte_t["slug_curto"] not in {x["slug_curto"] for x in item_t.get("fontes", [])}:
    item_t.setdefault("fontes", []).append({"titulo": fonte_t["titulo"], "slug_curto": fonte_t["slug_curto"]})
audio(item_t["audio"],
 "Atualização do Portal LivreSom. A Defesa Civil de Santa Catarina prevê temporais isolados nas tardes e noites de quinta-feira, dia trinta e um, e de sexta-feira, dia primeiro, "
 "no boletim número duzentos e trinta e três de dois mil e vinte e seis, das dez horas desta quarta-feira. O risco é moderado para alagamentos, danos na rede elétrica, "
 "queda de galhos e árvores e destelhamentos. Na quinta, os temporais podem vir com raios, rajadas de vento, eventual granizo e chuva pontualmente intensa. "
 "Na sexta, a chuva intensa aumenta o risco de alagamentos e enxurradas pontuais. Quem vai ao Réveillon na praia em Sombrio e Balneário Gaivota deve acompanhar os boletins atualizados antes de sair. "
 "Em emergência, ligue para a Defesa Civil pelo um nove nove, ou para os Bombeiros pelo um nove três. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723")
p = BASE / "noticias" / (slug_t + ".html"); h = p.read_text(encoding="utf-8")
assert upd[:40] not in h and antigo in h
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T22:00:00-03:00"', h, count=1)
h = h.replace("/audios/" + antigo, "/audios/" + item_t["audio"])
ancora = '<div class="artigo-corpo">'; assert ancora in h
bloco_t = cards("⛈️ Tempo na virada — Sombrio e Balneário Gaivota", [
 ("🌩️ Quinta (31)", ["Temporais isolados à tarde e à noite", "Raios, rajadas, eventual granizo e chuva intensa"]),
 ("🌧️ Sexta (1º)", ["Temporais com chuva intensa", "Maior risco de alagamentos e enxurradas pontuais"]),
 ("⚠️ Risco moderado", ["Alagamentos e destelhamentos", "Queda de galhos e danos na rede elétrica"]),
 ("📞 Emergência", ["Defesa Civil: 199", "Bombeiros: 193"])], cor="1e3a5f")
h = h.replace(ancora, ancora + "\n        " + bloco_t + f"<p>{upd}</p>", 1)
li = (f'<li><span class="pl-fonte-titulo">{fonte_t["titulo"]}</span><br>'
      f'<a href="https://fonte.livresom.com/{fonte_t["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_t["slug_curto"]}</a></li>')
assert "</ul></section>" in h
h = h.replace("</ul></section>", li + "</ul></section>", 1)
travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug_t, item_t["label"])

# ---------- 1047 cinema de Sombrio: matéria nova ----------
slug = "sombrio-cinema-fecha-31-dezembro-1-janeiro-reabre-2-janeiro"
capa = "sombrio-cinema-virada-ano-20261230-limpo.webp"; og = "sombrio-cinema-virada-ano-20261230-og-limpo.jpg"
src = next((BASE / ".tmp-edicao-2200-20261230").glob("*.webp"))
im = Image.open(src).convert("RGB")
for nome, W, Hh in [(capa, 1200, 800), (og, 1200, 630)]:
    for q in (82, 74, 66, 58):
        timbra(inteiro_blur(im, W, Hh)).save(BASE / "images" / nome, quality=q)
        if (BASE / "images" / nome).stat().st_size <= 120000: break
    print("imagem", nome, (BASE / "images" / nome).stat().st_size)
corpo = [
 "⏳ Validade deste serviço: Cine Mais Arte Sombrio fechado na quinta-feira, 31 de dezembro de 2026, e na sexta-feira, 1º de janeiro de 2027; reabre no sábado, 2 de janeiro de 2027, com a programação da semana de 2 a 6 de janeiro divulgada nos canais oficiais do cinema.",
 "Quem pensava em fechar o ano com um filme em Sombrio precisa ajustar o plano: o Cine Mais Arte (Cine + Arte Sombrio), no Shopping Outlet Japonês, anunciou nesta quarta-feira (30) que estará fechado na quinta-feira (31) e na sexta-feira (1º), para a virada do ano, segundo os canais oficiais do cinema. O funcionamento volta no sábado, 2 de janeiro, já com a programação da semana de 2 a 6 de janeiro divulgada pela casa.",
 "Os títulos e horários das sessões da nova semana estão no carrossel oficial do @cinema.sombrio e no site de ingressos indicado pelo cinema no link da bio. A recomendação é conferir a sessão escolhida antes de sair de casa e garantir o ingresso com antecedência para o fim de semana, que costuma movimentar o shopping. O Portal LivreSom atualiza esta matéria no dia 2 de janeiro com a grade da semana seguinte.",
 "Serviço — onde: Cine Mais Arte Sombrio, no Shopping Outlet Japonês, em Sombrio. Quando: fechado em 31/12/2026 e 01/01/2027; reabre em 02/01/2027, com programação de 02 a 06/01/2027. Como o morador acessa: ingressos pelo site indicado no link da bio do @cinema.sombrio no Instagram ou na bilheteria, nos dias de funcionamento.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Cine Mais Arte Sombrio. Narração: repórter do Portal LivreSom."]
art = {"slug": slug, "data": "2026-12-30", "hora": "22:00", "imagem": capa, "img_w": 1200, "img_h": 800,
 "imagem_tipo": "ilustrativa", "fonte_url": "", "destaque": False, "secao": "grid",
 "label": "Cultura · Sombrio · 30/12, 22:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp", "audio": slug + ".mp3",
 "titulo": "Cinema de Sombrio fecha dias 31 de dezembro e 1º de janeiro e reabre dia 2; veja como fica a programação",
 "subtitulo": "Cine Mais Arte, no Shopping Outlet Japonês, não funciona na quinta (31) nem na sexta (1º) e volta no sábado, 2 de janeiro, com a programação da semana de 2 a 6 de janeiro",
 "resumo": "Cinema de Sombrio fechado em 31/12 e 01/01 para a virada do ano; Cine Mais Arte reabre sábado, 2 de janeiro, com programação de 2 a 6 de janeiro — ingressos pelo link da bio do @cinema.sombrio",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "imagem_credito": "Imagem ilustrativa",
 "img_alt": "Sala de cinema vazia com poltronas vermelhas e tela grande acesa em azul e dourado, com decoração de fim de ano",
 "fonte_nome": "Cine Mais Arte Sombrio, anúncios oficiais de 30/12/2026",
 "fontes": [{"titulo": "Cine Mais Arte Sombrio — fechamento na virada do ano (31/12/2026 e 01/01/2027) e reabertura em 02/01/2027, anúncio oficial de 30/12/2026", "slug_curto": "CINEMASOMBRIO2026-03"},
            {"titulo": "Cine Mais Arte Sombrio — programação da semana de 02 a 06/01/2027, divulgada nos canais oficiais em 30/12/2026", "slug_curto": "CINEMASOMBRIO2026-04"}],
 "corpo": corpo}
assert slug not in {d["slug"] for d in dados}
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
audio(art["audio"],
 "Cinema de Sombrio fecha dias trinta e um de dezembro e primeiro de janeiro, e reabre dia dois. "
 "O Cine Mais Arte, no Shopping Outlet Japonês, anunciou nesta quarta-feira, dia trinta, que estará fechado na quinta-feira, dia trinta e um, e na sexta-feira, dia primeiro, para a virada do ano. "
 "O funcionamento volta no sábado, dois de janeiro, já com a programação da semana de dois a seis de janeiro divulgada nos canais oficiais do cinema. "
 "Os títulos e horários das sessões estão no perfil oficial do cinema e no site de ingressos indicado no link da bio. "
 "Por Máikon Cristian, Portal LivreSom, com informações do Cine Mais Arte Sombrio. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vd3_qvd_04433")
dados.remove(item_t)
dados[1:1] = [art, item_t]
pagina = gp.render_artigo(art, dados)
ancora2 = "<p>⏳ Validade deste serviço"
assert ancora2 in pagina
bloco = cards("🎬 Cinema de Sombrio na virada do ano", [
 ("🚪 Fechado", ["Quinta-feira, 31 de dezembro de 2026", "Sexta-feira, 1º de janeiro de 2027"]),
 ("🎟️ Reabre", ["Sábado, 2 de janeiro de 2027", "Programação da semana de 2 a 6 de janeiro"]),
 ("📍 Onde", ["Cine Mais Arte Sombrio", "Shopping Outlet Japonês, Sombrio"]),
 ("📱 Ingressos", ["Site no link da bio do @cinema.sombrio", "Confira a sessão antes de sair de casa"])], cor="4a044e")
pagina = pagina.replace(ancora2, bloco + ancora2, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa}", f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="800">', '<meta property="og:image:height" content="630">')
travas(pagina); assert "CINEMASOMBRIO2026-03" in pagina and "CINEMASOMBRIO2026-04" in pagina
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina nova", slug, len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:5]])
for f, s, u in [(fonte_t, slug_t, fonte_t["url"]),
                (art["fontes"][0], slug, "https://www.instagram.com/p/Dhl4_CTFlJt/"),
                (art["fontes"][1], slug, "https://www.instagram.com/p/Dhl1ocJlhO1/")]:
    r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", f["slug_curto"], f["titulo"], u, s],
                       cwd=BASE, capture_output=True, text=True)
    print("fonte", f["slug_curto"], r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for s, nome in [(slug_t, item_t["audio"]), (slug, art["audio"])]:
    ha[s] = {"seconds": dur(BASE / "audios" / nome), "src": f"/audios/{nome}"}
    print("home-audio", s, ha[s])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
agora = datetime(2026, 12, 30, 22, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8"); sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug_t + r'\.html</loc>\s*<lastmod>)[^<]+',
            r'\g<1>2026-12-30', sm)
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T22:00:00-03:00</news:publication_date>\n"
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
print("OK edicao 22h")
