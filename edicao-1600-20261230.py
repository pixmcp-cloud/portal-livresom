#!/usr/bin/env python3
"""Edição 16h 30/12/2026 — executa o coletor 15:21, sem revarrer.
1028 Arroio aulão (nova); 1029 Torres horários (atualizar mesma URL);
1030 tempo INMET 01/01 (atualizar mesma URL); 1027 Gaivota segue apurar."""
import html as H, importlib.util, json, re, subprocess, sys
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
def cards(titulo, lista, cor="7c2d12"):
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
assert len(dados) == 651, len(dados)

# ---------- 1030 tempo: atualizar mesma URL ----------
slug_t = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
item_t = next(d for d in dados if d["slug"] == slug_t)
UPD_T = ("Atualização — 30/12/2026 hr16:00: o Instituto Nacional de Meteorologia (INMET) também mantém alerta amarelo "
 "(perigo potencial) de tempestade para sexta-feira, 1º de janeiro de 2027, incluindo Sombrio e Balneário Gaivota. "
 "O aviso, publicado na noite de terça-feira (29), vale até as 23h59 do dia 1º e alcança 1.033 municípios do Paraná, "
 "Santa Catarina, Rio Grande do Sul, Mato Grosso do Sul e São Paulo, com chuva de 20 a 30 milímetros por hora ou até "
 "50 milímetros no dia, vento de 40 a 60 quilômetros por hora e queda de granizo. Ele se soma aos avisos desta "
 "quarta-feira (30) já informados nesta matéria — laranja em sete cidades da região e amarelo em Sombrio e na Gaivota "
 "até as 23h59 de hoje. ⏳ Validade do novo aviso: sexta-feira, 01/01/2027, até as 23h59 (INMET); depois disso, "
 "considere encerrado e confira a atualização mais recente. Em rajadas de vento, não se abrigue debaixo de árvores "
 "nem perto de fiação caída e não atravesse áreas alagadas. Em emergência, Defesa Civil pelo 199 e Bombeiros pelo 193.")
assert UPD_T[:40] not in " ".join(item_t["corpo"])
item_t["corpo"] = [UPD_T] + item_t["corpo"]
item_t["subtitulo"] = ("INMET mantém alerta amarelo de tempestade também para sexta-feira (01/01), incluindo Sombrio e "
 "Balneário Gaivota; nesta quarta (30), sete cidades da região seguem no laranja até as 23h59")
item_t["resumo"] = ("INMET mantém alerta amarelo de tempestade para 01/01/2027 em Sombrio e Balneário Gaivota, até as "
 "23h59; hoje (30) sete cidades da AMESC estão no laranja")
item_t["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 16:00 de 30/12", item_t["label"])
audio_antigo_t = item_t["audio"]; item_t["audio"] = slug_t + "-v13.mp3"
fonte_t = {"titulo": "INMET — alerta amarelo (perigo potencial) de tempestade para sexta-feira, 01/01/2027, até as 23h59, incluindo Sombrio e Balneário Gaivota",
           "slug_curto": "TEMPO2026-47",
           "url": "https://radaralerta.com.br/clima/aviso-tempestade-perigo-potencial-ms-pr-rs-sc-01-01-2027-56933/"}
if fonte_t["slug_curto"] not in {x["slug_curto"] for x in item_t.get("fontes", [])}:
    item_t.setdefault("fontes", []).append({"titulo": fonte_t["titulo"], "slug_curto": fonte_t["slug_curto"]})
audio(item_t["audio"],
 "Atualização do Portal LivreSom. O INMET também mantém alerta amarelo, de perigo potencial, de tempestade para sexta-feira, primeiro de janeiro, incluindo Sombrio e Balneário Gaivota. "
 "O aviso vale até as vinte e três horas e cinquenta e nove minutos do dia primeiro, com chuva de vinte a trinta milímetros por hora ou até cinquenta milímetros no dia, vento de quarenta a sessenta quilômetros por hora e queda de granizo. "
 "Ele se soma aos avisos desta quarta-feira, dia trinta, já informados: laranja em sete cidades da região e amarelo em Sombrio e na Gaivota até as vinte e três e cinquenta e nove de hoje. "
 "Em rajadas de vento, não se abrigue debaixo de árvores nem perto de fiação caída e não atravesse áreas alagadas. Em emergência, Defesa Civil pelo um nove nove e Bombeiros pelo um nove três. "
 "Narração: repórter do Portal LivreSom.", "avocado_v2:vdc_5723")
p = BASE / "noticias" / (slug_t + ".html"); h = p.read_text(encoding="utf-8")
assert UPD_T[:40] not in h and audio_antigo_t in h
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T16:00:00-03:00"', h, count=1)
h = h.replace("/audios/" + audio_antigo_t, "/audios/" + item_t["audio"])
bloco = cards("⛈️ Alerta amarelo do INMET também na sexta (01/01) — Sombrio e Gaivota", [
 ("🟡 Sexta-feira, 01/01/2027", ["Alerta amarelo (perigo potencial)", "Inclui Sombrio e Balneário Gaivota"]),
 ("🌧️ O que prevê", ["Chuva de 20 a 30 mm/h", "ou até 50 mm no dia", "Vento de 40 a 60 km/h e granizo"]),
 ("⏳ Validade", ["Até as 23h59 de 01/01/2027", "Emergência: 199 e 193"])], cor="9a3412")
ancora = '<div class="artigo-corpo">'; assert ancora in h
h = h.replace(ancora, ancora + "\n        " + bloco + f"<p>{UPD_T}</p>", 1)
li = (f'<li><span class="pl-fonte-titulo">{fonte_t["titulo"]}</span><br>'
      f'<a href="https://fonte.livresom.com/{fonte_t["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_t["slug_curto"]}</a></li>')
assert "</ul></section>" in h
h = h.replace("</ul></section>", li + "</ul></section>", 1)
travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug_t, item_t["label"])

# ---------- 1029 Torres: atualizar mesma URL ----------
slug_r = "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
item_r = next(d for d in dados if d["slug"] == slug_r)
UPD_R = ("Atualização — 30/12/2026 hr16:00: a Prefeitura de Torres divulgou nesta quarta-feira (30) os horários "
 "completos do Réveillon Torres 2027, gratuito, na Praia Grande. Hoje (30): DJ Rômulo Guedes às 19h, Go Back às 20h, "
 "Claus e Vanessa às 21h, Indústria Nacional às 22h30 e encerramento com DJ Jeff Dubs. Na quinta-feira (31): Cardoso "
 "DJ às 20h, Night Glow com Balões às 21h, Banda dos 80 às 22h, Os Paralamas do Sucesso às 00h15 e encerramento com "
 "DJ Henrique Matos. A Prefeitura avisa que os horários podem sofrer alterações e orienta acompanhar os canais "
 "oficiais, também por causa dos avisos de temporais desta tarde e noite já informados pelo Portal LivreSom.")
assert UPD_R[:40] not in " ".join(item_r["corpo"])
item_r["corpo"] = [UPD_R] + item_r["corpo"]
item_r["subtitulo"] = ("Hoje (30) na Praia Grande: DJ Rômulo Guedes às 19h, Go Back às 20h, Claus e Vanessa às 21h e "
 "Indústria Nacional às 22h30; na virada (31), Os Paralamas do Sucesso às 00h15, com entrada gratuita")
item_r["resumo"] = ("Réveillon de Torres: horários de hoje (30) e da virada (31) na Praia Grande, com Claus e Vanessa "
 "às 21h de hoje e Os Paralamas do Sucesso às 00h15; entrada gratuita")
item_r["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 16:00 de 30/12", item_r["label"])
if "atualizado" not in item_r["label"]:
    item_r["label"] = item_r["label"] + " · atualizado às 16:00 de 30/12"
audio_antigo_r = item_r["audio"]; item_r["audio"] = slug_r + "-v6.mp3"
fonte_r = {"titulo": "Prefeitura de Torres — Réveillon Torres 2027: programação completa de shows à beira-mar, 30/12/2026",
           "slug_curto": "REVEILLON2026-09",
           "url": "https://torres.rs.gov.br/2026/12/30/reveillon-torres-2027-confira-a-programacao-completa-de-shows-a-beira-mar-para-celebrar-a-chegada-do-novo-ano/"}
if fonte_r["slug_curto"] not in {x["slug_curto"] for x in item_r.get("fontes", [])}:
    item_r.setdefault("fontes", []).append({"titulo": fonte_r["titulo"], "slug_curto": fonte_r["slug_curto"]})
audio(item_r["audio"],
 "Atualização do Portal LivreSom. A Prefeitura de Torres divulgou os horários completos do Réveillon, gratuito, na Praia Grande. "
 "Hoje, quarta-feira, dia trinta: DJ Rômulo Guedes às dezenove horas, Go Back às vinte, Claus e Vanessa às vinte e uma, Indústria Nacional às vinte e duas e trinta e encerramento com DJ Jeff Dubs. "
 "Na quinta-feira, dia trinta e um: Cardoso DJ às vinte horas, Night Glow com Balões às vinte e uma, Banda dos Oitenta às vinte e duas, Os Paralamas do Sucesso à meia-noite e quinze e encerramento com DJ Henrique Matos. "
 "A Prefeitura avisa que os horários podem sofrer alterações. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
p = BASE / "noticias" / (slug_r + ".html"); h = p.read_text(encoding="utf-8")
assert UPD_R[:40] not in h and audio_antigo_r in h
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T16:00:00-03:00"', h, count=1)
h = h.replace("/audios/" + audio_antigo_r, "/audios/" + item_r["audio"])
bloco = cards("🎆 Réveillon de Torres — horários na Praia Grande (gratuito)", [
 ("📅 Hoje, quarta (30)", ["19h DJ Rômulo Guedes", "20h Go Back", "21h Claus e Vanessa", "22h30 Indústria Nacional", "Encerramento DJ Jeff Dubs"]),
 ("🎉 Quinta, virada (31)", ["20h Cardoso DJ", "21h Night Glow com Balões", "22h Banda dos 80", "00h15 Os Paralamas do Sucesso", "Encerramento DJ Henrique Matos"]),
 ("⚠️ Atenção", ["Horários podem mudar", "Acompanhe os canais oficiais"])], cor="7c2d12")
ancora = '<div class="artigo-corpo">'; assert ancora in h
h = h.replace(ancora, ancora + "\n        " + bloco + f"<p>{UPD_R}</p>", 1)
li = (f'<li><span class="pl-fonte-titulo">{fonte_r["titulo"]}</span><br>'
      f'<a href="https://fonte.livresom.com/{fonte_r["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_r["slug_curto"]}</a></li>')
assert "</ul></section>" in h
h = h.replace("</ul></section>", li + "</ul></section>", 1)
travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug_r, item_r["label"])

# ---------- 1028 Arroio aulão: matéria nova ----------
slug_a = "balneario-arroio-silva-aulao-praia-gratuito-2-3-janeiro-orla-central"
capa = "balneario-arroio-silva-aulao-praia-20261230-limpo.webp"; og = "balneario-arroio-silva-aulao-praia-20261230-og-limpo.jpg"
im = Image.open(BASE / ".tmp-edicao-1600-20261230/media-generation-foto-jornal-stica-realista-hor-0-8c10cbb4-3ae7-485b-9b63-8820626fc009.webp").convert("RGB")
timbra(inteiro_blur(im, 1200, 800)).save(BASE / "images" / capa, quality=86)
timbra(inteiro_blur(im, 1200, 630)).save(BASE / "images" / og, quality=88)
corpo = [
 "O primeiro fim de semana de 2027 em Balneário Arroio do Silva começa com exercício ao ar livre. A Prefeitura divulgou o Aulão na Praia, gratuito, na Orla Central, no sábado, 2 de janeiro, e no domingo, 3 de janeiro, sempre às 9h.",
 "No sábado (2), a aula será com Drika Munhoz. No domingo (3), quem comanda é Letícia Luiz. Segundo a Prefeitura, moradores e veranistas estão convidados a participar com roupa esportiva; o aviso não informa necessidade de inscrição prévia.",
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."]
art = {"slug": slug_a, "data": "2026-12-30", "hora": "16:00", "imagem": capa, "img_w": 1200, "img_h": 800,
 "imagem_tipo": "foto", "fonte_url": "", "destaque": False, "secao": "grid",
 "label": "Esporte · Balneário Arroio do Silva · 30/12, 16:00", "data_cat": "", "data_city": "",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "", "audio": slug_a + ".mp3",
 "titulo": "Balneário Arroio do Silva: aulão gratuito na praia dias 2 e 3 de janeiro; veja os horários",
 "subtitulo": "Aulão na Praia abre o primeiro fim de semana de 2027 na Orla Central, sábado (2) com Drika Munhoz e domingo (3) com Letícia Luiz, às 9h",
 "resumo": "Aulão na Praia gratuito em Balneário Arroio do Silva, na Orla Central, sábado (02/01) e domingo (03/01) às 9h, com Drika Munhoz e Letícia Luiz",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva", "cidades_keys": ["arroio-do-silva"],
 "categoria": "Esporte", "categoria_key": "esporte",
 "imagem_credito": "Aula de ginástica ao ar livre na areia da praia. Imagem ilustrativa",
 "img_alt": "Grupo em roupa esportiva fazendo aula de ginástica funcional na areia da praia, com o mar ao fundo",
 "fonte_nome": "Prefeitura de Balneário Arroio do Silva, 30/12/2026",
 "fontes": [{"titulo": "Prefeitura de Balneário Arroio do Silva — Aulão na Praia, 2 e 3 de janeiro na Orla Central", "slug_curto": "ARROIO2026-01"}],
 "corpo": corpo}
assert slug_a not in {d["slug"] for d in dados}
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
audio(art["audio"],
 "Balneário Arroio do Silva: aulão gratuito na praia nos dias dois e três de janeiro. "
 "O Aulão na Praia abre o primeiro fim de semana de dois mil e vinte e sete na Orla Central, sempre às nove horas da manhã. "
 "No sábado, dia dois, a aula será com Drika Munhoz. No domingo, dia três, quem comanda é Letícia Luiz. "
 "Segundo a Prefeitura, moradores e veranistas estão convidados a participar com roupa esportiva. "
 "Redação do Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_13210_pt_br")
# ordem do feed: Alpha, tempo (Sombrio/Gaivota), aulão novo, Torres
dados.remove(item_t); dados.remove(item_r)
dados[1:1] = [item_t, art, item_r]
pagina = gp.render_artigo(art, dados)
ancora = "<p>O primeiro fim de semana"
assert ancora in pagina
bloco = cards("🏖️ Aulão na Praia — Balneário Arroio do Silva", [
 ("📍 Onde", ["Orla Central"]),
 ("📅 Sábado, 02/01", ["Às 9h, com Drika Munhoz"]),
 ("📅 Domingo, 03/01", ["Às 9h, com Letícia Luiz"]),
 ("🎟️ Quanto", ["Gratuito", "Leve roupa esportiva"])], cor="0e7490")
pagina = pagina.replace(ancora, bloco + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa}", f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="800">', '<meta property="og:image:height" content="630">')
travas(pagina)
assert "ARROIO2026-01" in pagina
(BASE / "noticias" / f"{slug_a}.html").write_text(pagina, encoding="utf-8")
print("pagina nova", slug_a, len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:4]])
for f, slug in [(fonte_t, slug_t), (fonte_r, slug_r),
                ({"titulo": art["fontes"][0]["titulo"], "slug_curto": "ARROIO2026-01",
                  "url": "https://www.instagram.com/p/DhlMTWTJbtb/"}, slug_a)]:
    r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", f["slug_curto"], f["titulo"], f["url"], slug],
                       cwd=BASE, capture_output=True, text=True)
    print("fonte", f["slug_curto"], r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for slug, nome in [(slug_t, item_t["audio"]), (slug_r, item_r["audio"]), (slug_a, art["audio"])]:
    ha[slug] = {"seconds": dur(BASE / "audios" / nome), "src": f"/audios/{nome}"}
    print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
agora = datetime(2026, 12, 30, 16, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8"); sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for slug in (slug_t, slug_r):
    sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug + r'\.html</loc>\s*<lastmod>)[^<]+',
                r'\g<1>2026-12-30', sm)
u = f"https://portal.livresom.com/noticias/{slug_a}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T16:00:00-03:00</news:publication_date>\n"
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
print("OK edicao 16h")
