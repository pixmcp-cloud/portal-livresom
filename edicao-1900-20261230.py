#!/usr/bin/env python3
"""Edição 18h 30/12/2026 — executa o coletor 17:21, sem revarrer.
1034 CDL já publicado às 17:44 com material do Maikon (mesma URL);
1035 Celesc regional (nova); 1036 Maracajá ponto facultativo já tinha
matéria de 23/12 com plantões — atualizar mesma URL como lembrete de
serviço, sem duplicar; 1037 Torres PPCI atualizar mesma URL."""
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
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial", "Jorge Luiz Pimentel"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 656, len(dados)
VOZ = "avocado_v2:vdc_5723"

def atualizar(slug, upd, subtitulo, resumo, audio_novo, texto_audio, fonte, bloco):
    item = next(d for d in dados if d["slug"] == slug)
    assert upd[:40] not in " ".join(item["corpo"])
    item["corpo"] = [upd] + item["corpo"]
    item["subtitulo"] = subtitulo; item["resumo"] = resumo
    if "atualizado" in item["label"]:
        item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 19:00 de 30/12", item["label"])
    else:
        item["label"] = item["label"] + " · atualizado às 19:00 de 30/12"
    antigo = item["audio"]; item["audio"] = audio_novo
    if fonte["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
        item.setdefault("fontes", []).append({"titulo": fonte["titulo"], "slug_curto": fonte["slug_curto"]})
    audio(audio_novo, texto_audio, VOZ)
    p = BASE / "noticias" / (slug + ".html"); h = p.read_text(encoding="utf-8")
    if upd[:40] in h:
        travas(h); print("ja atualizada", slug); return item
    assert antigo in h
    h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T19:00:00-03:00"', h, count=1)
    h = h.replace("/audios/" + antigo, "/audios/" + audio_novo)
    ancora = '<div class="artigo-corpo">'; assert ancora in h
    h = h.replace(ancora, ancora + "\n        " + bloco + f"<p>{upd}</p>", 1)
    li = (f'<li><span class="pl-fonte-titulo">{fonte["titulo"]}</span><br>'
          f'<a href="https://fonte.livresom.com/{fonte["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte["slug_curto"]}</a></li>')
    assert "</ul></section>" in h
    h = h.replace("</ul></section>", li + "</ul></section>", 1)
    travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug, item["label"])
    return item

# ---------- 1040 calor/idosos: atualizar mesma URL (Ministério confirmado no gov.br) ----------
slug_c = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
fonte_c = {"titulo": "Ministério da Saúde/Governo Federal — calor extremo: medidas de proteção para o Ano Novo, com cuidados redobrados para idosos, 28/12/2026",
           "slug_curto": "TEMPO2026-48",
           "url": "https://www.gov.br/secom/pt-br/acompanhe-a-secom/noticias/calor-extremo-governo-federal-reforca-medidas-de-protecao-para-o-ano-novo"}
item_c = atualizar(slug_c,
 "Atualização — 30/12/2026 hr19:00: com o calor forte desta quarta-feira (30) em Sombrio e Balneário Gaivota, o Ministério da Saúde orienta reforçar os cuidados com as pessoas idosas, especialmente as acamadas, que vivem sozinhas ou têm doenças crônicas. As altas temperaturas podem provocar desidratação, exaustão pelo calor e agravamento de doenças do coração, respiratórias e dos rins. A orientação é oferecer líquidos regularmente, mesmo sem manifestação de sede, manter o ambiente fresco e ventilado, observar sonolência, fraqueza, confusão mental ou mudança de comportamento e visitar ou telefonar para quem mora sozinho. Confusão mental, sonolência intensa, convulsões, perda de consciência ou temperatura corporal muito elevada podem indicar golpe de calor, emergência médica: ligue imediatamente para o SAMU, pelo 192.",
 "Calor forte nesta quarta (30): Ministério da Saúde orienta líquidos regulares, ambiente ventilado e atenção redobrada a idosos que vivem sozinhos ou têm doenças crônicas",
 "Calor extremo em Sombrio e Gaivota: Ministério da Saúde orienta cuidados redobrados com idosos; em sinais de golpe de calor, ligue 192",
 slug_c + "-v14.mp3",
 "Atualização do Portal LivreSom. Com o calor forte desta quarta-feira, dia trinta, em Sombrio e Balneário Gaivota, o Ministério da Saúde orienta reforçar os cuidados com as pessoas idosas, especialmente as acamadas, que vivem sozinhas ou têm doenças crônicas. "
 "Ofereça líquidos regularmente, mesmo sem sede, mantenha o ambiente fresco e ventilado e observe sonolência, fraqueza, confusão mental ou mudança de comportamento. "
 "Confusão mental, sonolência intensa, convulsões ou perda de consciência podem indicar golpe de calor, uma emergência: ligue imediatamente para o SAMU, pelo um nove dois. Narração: repórter do Portal LivreSom.",
 fonte_c,
 cards("🌡️ Calor extremo — cuidados com idosos", [
  ("💧 Hidratação", ["Ofereça líquidos regularmente", "Mesmo sem manifestação de sede"]),
  ("🏠 Ambiente", ["Quarto fresco e ventilado", "Roupas leves e claras"]),
  ("👀 Sinais de alerta", ["Sonolência, fraqueza, confusão mental", "Mudança de comportamento"]),
  ("🚑 Emergência", ["Golpe de calor: ligue 192", "SAMU, atendimento imediato"])], cor="9a3412"))

# ---------- 1041 Hugo e Guilherme na Gaivota: matéria nova ----------
slug = "hugo-guilherme-mailing-lagoa-balneario-gaivota-23-janeiro-2027"
capa = "hugo-guilherme-mailing-lagoa-gaivota-20261230-limpo.webp"; og = "hugo-guilherme-mailing-lagoa-gaivota-20261230-og-limpo.jpg"
im = Image.open(BASE / ".tmp-edicao-1900-20261230/media-generation-foto-jornal-stica-realista-hor-0-dd6bf48f-9d43-4896-8695-2909c3c91056.webp").convert("RGB")
timbra(inteiro_blur(im, 1200, 800)).save(BASE / "images" / capa, quality=86)
timbra(inteiro_blur(im, 1200, 630)).save(BASE / "images" / og, quality=88)
corpo = [
 "A dupla Hugo e Guilherme se apresenta no Mailing Lagoa, em Balneário Gaivota, no sábado, 23 de janeiro de 2027. O anúncio foi feito pela casa de shows nesta quarta-feira (30), e os ingressos já estão à venda pelo Guichê Web.",
 "Segundo a divulgação oficial do Mailing Lagoa, a abertura dos portões está marcada para as 15h, com classificação de 16 anos. Para camarotes, a casa informa o telefone (48) 99951-1111. O preço dos ingressos varia conforme o lote e o setor na plataforma de venda; o Portal LivreSom atualiza esta matéria na véspera, com as informações de trânsito e acesso.",
 "O show entra na programação de verão de Balneário Gaivota, que recebe moradores e turistas durante toda a temporada. Quem for de Sombrio e das cidades vizinhas deve se programar para chegar com antecedência, já que a abertura dos portões é no meio da tarde.",
 "Redação do Portal LivreSom, com informações do Mailing Lagoa. Narração: repórter do Portal LivreSom."]
art = {"slug": slug, "data": "2026-12-30", "hora": "19:00", "imagem": capa, "img_w": 1200, "img_h": 800,
 "imagem_tipo": "foto", "fonte_url": "", "destaque": False, "secao": "grid",
 "label": "Evento · Balneário Gaivota · 30/12, 19:00", "data_cat": "", "data_city": "",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "", "audio": slug + ".mp3",
 "titulo": "Hugo e Guilherme em Balneário Gaivota: show no Mailing Lagoa dia 23 de janeiro, portões às 15h",
 "subtitulo": "Dupla sertaneja se apresenta no sábado, 23/01/2027, no Mailing Lagoa; ingressos já estão à venda pelo Guichê Web, com classificação de 16 anos",
 "resumo": "Hugo e Guilherme tocam no Mailing Lagoa, em Balneário Gaivota, no sábado, 23 de janeiro de 2027, com portões às 15h; ingressos pelo Guichê Web e camarotes pelo (48) 99951-1111",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Evento", "categoria_key": "evento",
 "imagem_credito": "Show sertanejo ao ar livre à beira de lagoa, com público de costas. Imagem ilustrativa",
 "img_alt": "Palco de show sertanejo ao pôr do sol à beira de lagoa, com dupla em silhueta e público de mãos levantadas",
 "fonte_nome": "Mailing Lagoa, anúncio oficial do show, 30/12/2026",
 "fontes": [{"titulo": "Mailing Lagoa — Hugo e Guilherme em Balneário Gaivota, sábado, 23/01/2027, portões às 15h, ingressos pelo Guichê Web", "slug_curto": "SHOW2026-02"}],
 "corpo": corpo}
assert slug not in {d["slug"] for d in dados}
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
audio(art["audio"],
 "Hugo e Guilherme em Balneário Gaivota: show no Mailing Lagoa dia vinte e três de janeiro, com portões às quinze horas. "
 "A dupla sertaneja se apresenta no sábado, vinte e três de janeiro de dois mil e vinte e sete, e os ingressos já estão à venda pelo Guichê Web, com classificação de dezesseis anos. "
 "Para camarotes, a casa informa o telefone: quatro oito, nove nove nove cinco um, um um um um. "
 "Quem for de Sombrio e das cidades vizinhas deve se programar para chegar com antecedência. "
 "Redação do Portal LivreSom, com informações do Mailing Lagoa. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
# ordem do feed: Alpha, Hugo (Gaivota, 19h), calor atualizado, lixo Araranguá, CDL, resto
dados.remove(item_c)
dados[1:1] = [art, item_c]
pagina = gp.render_artigo(art, dados)
ancora = "<p>A dupla Hugo e Guilherme"
assert ancora in pagina
bloco = cards("🎤 Hugo e Guilherme — Mailing Lagoa, Balneário Gaivota", [
 ("📅 Quando", ["Sábado, 23 de janeiro de 2027", "Abertura dos portões às 15h"]),
 ("📍 Onde", ["Mailing Lagoa", "Balneário Gaivota/SC"]),
 ("🎟️ Ingressos", ["À venda pelo Guichê Web", "Classificação: 16 anos"]),
 ("🥂 Camarotes", ["(48) 99951-1111"])], cor="7c2d12")
pagina = pagina.replace(ancora, bloco + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa}", f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="800">', '<meta property="og:image:height" content="630">')
travas(pagina); assert "SHOW2026-02" in pagina
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina nova", slug, len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:7]])
for f, s in [(fonte_c, slug_c),
             ({"titulo": art["fontes"][0]["titulo"], "slug_curto": "SHOW2026-02",
               "url": "https://www.instagram.com/p/DhlkU4zHbK1/"}, slug)]:
    r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", f["slug_curto"], f["titulo"], f["url"], s],
                       cwd=BASE, capture_output=True, text=True)
    print("fonte", f["slug_curto"], r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for s, nome in [(slug_c, item_c["audio"]), (slug, art["audio"])]:
    ha[s] = {"seconds": dur(BASE / "audios" / nome), "src": f"/audios/{nome}"}
    print("home-audio", s, ha[s])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
agora = datetime(2026, 12, 30, 19, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8"); sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug_c + r'\.html</loc>\s*<lastmod>)[^<]+',
            r'\g<1>2026-12-30', sm)
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T19:00:00-03:00</news:publication_date>\n"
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
print("OK edicao 19h")
