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
assert len(dados) == 654, len(dados)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"

def atualizar(slug, upd, subtitulo, resumo, audio_novo, texto_audio, fonte, bloco):
    item = next(d for d in dados if d["slug"] == slug)
    assert upd[:40] not in " ".join(item["corpo"])
    item["corpo"] = [upd] + item["corpo"]
    item["subtitulo"] = subtitulo; item["resumo"] = resumo
    if "atualizado" in item["label"]:
        item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 18:00 de 30/12", item["label"])
    else:
        item["label"] = item["label"] + " · atualizado às 18:00 de 30/12"
    antigo = item["audio"]; item["audio"] = audio_novo
    if fonte["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
        item.setdefault("fontes", []).append({"titulo": fonte["titulo"], "slug_curto": fonte["slug_curto"]})
    audio(audio_novo, texto_audio, VOZ)
    p = BASE / "noticias" / (slug + ".html"); h = p.read_text(encoding="utf-8")
    if upd[:40] in h:
        travas(h); print("ja atualizada", slug); return item
    assert antigo in h
    h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T18:00:00-03:00"', h, count=1)
    h = h.replace("/audios/" + antigo, "/audios/" + audio_novo)
    ancora = '<div class="artigo-corpo">'; assert ancora in h
    h = h.replace(ancora, ancora + "\n        " + bloco + f"<p>{upd}</p>", 1)
    li = (f'<li><span class="pl-fonte-titulo">{fonte["titulo"]}</span><br>'
          f'<a href="https://fonte.livresom.com/{fonte["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte["slug_curto"]}</a></li>')
    assert "</ul></section>" in h
    h = h.replace("</ul></section>", li + "</ul></section>", 1)
    travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug, item["label"])
    return item

# ---------- 1037 Torres PPCI: atualizar mesma URL ----------
slug_r = "reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
fonte_r = {"titulo": "Prefeitura de Torres — vistoria técnica com o Corpo de Bombeiros para aprovação do PPCI do Réveillon na Praia Grande, 30/12/2026",
           "slug_curto": "REVEILLON2026-10", "url": "https://www.instagram.com/p/DhlaCKURPzT/"}
item_r = atualizar(slug_r,
 "Atualização — 30/12/2026 hr18:00: a Prefeitura de Torres e o Corpo de Bombeiros fizeram nesta quarta-feira (30) vistoria técnica na estrutura do Réveillon na Praia Grande para a aprovação do Plano de Prevenção e Proteção Contra Incêndios, o PPCI. Participaram o secretário municipal de Turismo, Gabriel de Mello, o secretário de Planejamento e Participação Cidadã, Rubem Enedir Machado Silveira, a diretora de Captação de Recursos e Projetos, Giane Farias, o 1º Sargento Da Costa e a Soldado Mayra. Segundo a Prefeitura, a inspeção conjunta verifica a segurança do público para a festa de hoje (30), a partir das 19h, e da virada de quinta-feira (31), a partir das 20h, gratuita, com Os Paralamas do Sucesso às 00h15. A aprovação final do PPCI ainda não foi anunciada; o Portal LivreSom atualiza esta matéria quando houver confirmação.",
 "Prefeitura e Bombeiros vistoriaram nesta quarta (30) a estrutura da Praia Grande para aprovar o PPCI; festa de hoje começa às 19h e a virada (31), às 20h, com Paralamas às 00h15",
 "Réveillon de Torres: Prefeitura e Corpo de Bombeiros fizeram vistoria nesta quarta (30) para aprovar o PPCI da Praia Grande; aprovação final ainda não foi anunciada",
 slug_r + "-v7.mp3",
 "Atualização do Portal LivreSom. A Prefeitura de Torres e o Corpo de Bombeiros fizeram nesta quarta-feira, dia trinta, vistoria técnica na estrutura do Réveillon na Praia Grande, para a aprovação do Plano de Prevenção e Proteção Contra Incêndios, o P P C I. "
 "Participaram os secretários Gabriel de Mello, de Turismo, e Rubem Enedir Machado Silveira, de Planejamento, a diretora Giane Farias, o primeiro sargento Da Costa e a soldado Mayra. "
 "A festa de hoje começa às dezenove horas e a da virada, na quinta-feira, às vinte horas, gratuita, com Os Paralamas do Sucesso à meia-noite e quinze. A aprovação final do P P C I ainda não foi anunciada. Narração: repórter do Portal LivreSom.",
 fonte_r,
 cards("🧯 Vistoria do PPCI — Réveillon de Torres", [
  ("📍 Onde", ["Estrutura da Praia Grande", "Torres/RS"]),
  ("👥 Quem vistoriou", ["Prefeitura de Torres", "Corpo de Bombeiros", "1º Sargento Da Costa e Soldado Mayra"]),
  ("⏳ Situação", ["Vistoria feita nesta quarta (30)", "Aprovação final do PPCI ainda não anunciada"])], cor="7c2d12"))

# ---------- 1036 Maracajá: lembrete na mesma URL (já tinha plantões) ----------
slug_m = "maracaja-ponto-facultativo-24-31-dezembro-ambulancia-24h-pronto-atendimento"
fonte_m = {"titulo": "Prefeitura de Maracajá — ponto facultativo na quinta-feira, 31/12/2026, e feriado nacional na sexta, 01/01/2027",
           "slug_curto": "MARACAJAFIMDEANO2026-02", "url": "https://www.instagram.com/p/DhlaR7TNJqo/"}
item_m = atualizar(slug_m,
 "Atualização — 30/12/2026 hr18:00: a Prefeitura de Maracajá reforçou nesta quarta-feira (30) que quinta-feira, 31 de dezembro, será ponto facultativo na Administração Pública Municipal, e que sexta-feira, 1º de janeiro de 2027, é feriado nacional de Confraternização Universal. Quem precisa de atendimento presencial deve antecipar para hoje (30) ou aguardar a retomada na segunda-feira, 4 de janeiro. Como já informado nesta matéria, a ambulância do Centro Municipal de Assistência à Saúde Dejair Rossa fica de plantão 24 horas e o Pronto Atendimento José Thomaz da Silveira, na Vila Beatriz, funciona das 16h às 22h; Parque Ecológico, coleta seletiva, limpeza pública e cemitério seguem em plantão ou escala.",
 "Quinta-feira (31) é ponto facultativo na Prefeitura de Maracajá e sexta (01/01), feriado nacional; ambulância 24h e Pronto Atendimento das 16h às 22h seguem de plantão",
 "Maracajá: quinta (31) ponto facultativo na Prefeitura e sexta (01/01) feriado nacional; atendimento normal volta segunda (04/01), com ambulância 24h de plantão",
 slug_m + "-v2.mp3",
 "Atualização do Portal LivreSom. A Prefeitura de Maracajá reforçou nesta quarta-feira, dia trinta, que quinta-feira, trinta e um de dezembro, será ponto facultativo na Administração Municipal, e que sexta-feira, primeiro de janeiro, é feriado nacional. "
 "Quem precisa de atendimento presencial deve antecipar para hoje ou aguardar a retomada na segunda-feira, dia quatro de janeiro. A ambulância fica de plantão vinte e quatro horas e o Pronto Atendimento da Vila Beatriz funciona das dezesseis às vinte e duas horas. Narração: repórter do Portal LivreSom.",
 fonte_m,
 cards("🏛️ Maracajá — Ano-Novo: o que abre e o que fecha", [
  ("📅 Quinta-feira, 31/12", ["Ponto facultativo na Prefeitura"]),
  ("🎉 Sexta-feira, 01/01/2027", ["Feriado nacional", "Confraternização Universal"]),
  ("🚑 Plantão", ["Ambulância 24 horas", "Pronto Atendimento Vila Beatriz: 16h às 22h", "Atendimento normal volta segunda, 04/01"])], cor="14532d"))

# ---------- 1035 Celesc regional: matéria nova ----------
slug = "celesc-sul-sc-vendavais-23-26-dezembro-15-mil-37-mil-unidades-sem-luz"
capa = "celesc-equipe-rede-sul-sc-20261230-limpo.webp"; og = "celesc-equipe-rede-sul-sc-20261230-og-limpo.jpg"
im = Image.open(BASE / ".tmp-edicao-1800-20261230/media-generation-foto-jornal-stica-realista-hor-0-6d7d4d3f-31c2-4e47-8a41-8a9323dc57d6.webp").convert("RGB")
timbra(inteiro_blur(im, 1200, 800)).save(BASE / "images" / capa, quality=86)
timbra(inteiro_blur(im, 1200, 630)).save(BASE / "images" / og, quality=88)
corpo = [
 "Os vendavais dos dias 23 e 26 de dezembro deixaram, respectivamente, cerca de 15 mil e 37 mil unidades consumidoras sem energia no Sul de Santa Catarina e derrubaram aproximadamente 30 a 40 postes. O balanço foi detalhado nesta quarta-feira (30), em Balneário Arroio do Silva, pelo gerente regional da Celesc, Marcelo de Vila Oliveira, em entrevista ao 2linhas.com.",
 "Segundo o gerente, os desligamentos preventivos foram necessários para proteger vidas diante dos cabos espalhados pelas vias, e as equipes percorreram quilômetros de rede antes de religar a energia com segurança. A Regional de Criciúma da Celesc atende 23 municípios e cerca de 198 mil unidades consumidoras, incluindo cidades da AMESC, e mantém equipes de prontidão na Operação Verão diante de novos temporais.",
 "Para o morador, a orientação segue a mesma em caso de fio caído: manter distância, não tocar em cabos nem em objetos em contato com a rede e acionar a Celesc ou o Corpo de Bombeiros pelo 193. Se houver novo balanço ou novo temporal com desligamentos, esta matéria será atualizada.",
 "Redação do Portal LivreSom, com informações do 2linhas.com. Narração: repórter do Portal LivreSom."]
art = {"slug": slug, "data": "2026-12-30", "hora": "18:00", "imagem": capa, "img_w": 1200, "img_h": 800,
 "imagem_tipo": "foto", "fonte_url": "", "destaque": False, "secao": "grid",
 "label": "Cidade · Balneário Arroio do Silva · 30/12, 18:00", "data_cat": "", "data_city": "",
 "autor": "Redação Portal LivreSom", "autor_url": "/", "autor_foto": "", "audio": slug + ".mp3",
 "titulo": "Celesc no Sul de SC: vendavais de 23 e 26 de dezembro deixaram 15 mil e 37 mil unidades sem luz",
 "subtitulo": "Gerente regional Marcelo de Vila Oliveira detalhou a força-tarefa em Balneário Arroio do Silva: 30 a 40 postes derrubados e desligamentos preventivos para proteger vidas",
 "resumo": "Vendavais de 23 e 26/12 deixaram cerca de 15 mil e 37 mil unidades sem luz no Sul de SC, segundo a Celesc; Regional de Criciúma atende 23 municípios e 198 mil unidades",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva", "cidades_keys": ["arroio-do-silva"],
 "categoria": "Cidade", "categoria_key": "cidade",
 "imagem_credito": "Equipe de manutenção de rede elétrica trabalhando em poste após vendaval. Imagem ilustrativa",
 "img_alt": "Eletricistas de uniforme laranja em cesto aéreo reparando poste e cabos em rua molhada de cidade litorânea, com árvore caída",
 "fonte_nome": "2linhas.com, entrevista com o gerente regional da Celesc, 30/12/2026",
 "fontes": [{"titulo": "2linhas.com — entrevista com Marcelo de Vila Oliveira, gerente regional da Celesc, sobre os vendavais de 23 e 26/12/2026", "slug_curto": "CELESC2026-26"}],
 "corpo": corpo}
assert slug not in {d["slug"] for d in dados}
art["ordem"] = max(d.get("ordem", 0) for d in dados) + 1
audio(art["audio"],
 "Celesc no Sul de Santa Catarina: vendavais de vinte e três e vinte e seis de dezembro deixaram quinze mil e trinta e sete mil unidades sem luz. "
 "O balanço foi detalhado nesta quarta-feira, dia trinta, em Balneário Arroio do Silva, pelo gerente regional da Celesc, Marcelo de Vila Oliveira, em entrevista ao dois linhas ponto com. "
 "Segundo ele, os vendavais derrubaram aproximadamente trinta a quarenta postes, e os desligamentos preventivos foram necessários para proteger vidas diante dos cabos espalhados pelas vias. "
 "A Regional de Criciúma atende vinte e três municípios e cerca de cento e noventa e oito mil unidades consumidoras, com equipes de prontidão na Operação Verão. "
 "Em caso de fio caído, mantenha distância e acione a Celesc ou os Bombeiros pelo um nove três. "
 "Redação do Portal LivreSom, com informações do dois linhas ponto com. Narração: repórter do Portal LivreSom.", VOZ)
# ordem do feed: Alpha, CDL (17:41), tempo Sombrio/Gaivota, Celesc nova, Torres, Maracajá
tempo = next(d for d in dados if d["slug"] == "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo")
cdl = dados[1]
for x in (tempo, item_r, item_m):
    dados.remove(x)
dados[2:2] = [tempo, art, item_r, item_m]
pagina = gp.render_artigo(art, dados)
ancora = "<p>Os vendavais dos dias"
assert ancora in pagina
bloco = cards("⚡ Celesc — balanço dos vendavais no Sul de SC", [
 ("🌪️ 23 de dezembro", ["Cerca de 15 mil unidades sem luz"]),
 ("🌪️ 26 de dezembro", ["Cerca de 37 mil unidades sem luz", "30 a 40 postes derrubados nos dois dias"]),
 ("🏢 Regional de Criciúma", ["23 municípios atendidos", "Cerca de 198 mil unidades consumidoras"]),
 ("⚠️ Fio caído", ["Mantenha distância", "Acione a Celesc ou Bombeiros 193"])], cor="9a3412")
pagina = pagina.replace(ancora, bloco + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{capa}", f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="800">', '<meta property="og:image:height" content="630">')
travas(pagina); assert "CELESC2026-26" in pagina
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina nova", slug, len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), [d["slug"] for d in dados[:7]])
for f, s in [(fonte_r, slug_r), (fonte_m, slug_m),
             ({"titulo": art["fontes"][0]["titulo"], "slug_curto": "CELESC2026-26",
               "url": "https://www.instagram.com/reel/DhlamrgOr9L/"}, slug)]:
    r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", f["slug_curto"], f["titulo"], f["url"], s],
                       cwd=BASE, capture_output=True, text=True)
    print("fonte", f["slug_curto"], r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for s, nome in [(slug_r, item_r["audio"]), (slug_m, item_m["audio"]), (slug, art["audio"])]:
    ha[s] = {"seconds": dur(BASE / "audios" / nome), "src": f"/audios/{nome}"}
    print("home-audio", s, ha[s])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
agora = datetime(2026, 12, 30, 18, 0, tzinfo=timezone(timedelta(hours=-3)))
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8"); sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for s in (slug_r, slug_m):
    sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + s + r'\.html</loc>\s*<lastmod>)[^<]+',
                r'\g<1>2026-12-30', sm)
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-30T18:00:00-03:00</news:publication_date>\n"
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
print("OK edicao 18h")
