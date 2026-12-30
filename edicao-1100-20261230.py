#!/usr/bin/env python3
"""Edição 11h 30/12/2026 — executa o coletor 10:21, sem revarrer.
1012 tempo Sombrio/Gaivota (atualizar mesma URL), 1013 Meleiro coleta 31/12,
1014 Torres feira de artesanato. 1015 Criciúma segue apurar (sem nota primária da PM)."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
logo = Image.open(BASE / "images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
    w, h = im.size; lw = int(w * 0.30); lh = int(logo.height * lw / logo.width)
    lg = logo.resize((lw, lh)); pill = Image.new("RGBA", (lw + 28, lh + 20), (0, 0, 0, 150))
    d = ImageDraw.Draw(pill); d.rounded_rectangle([0, 0, lw + 27, lh + 19], 14, fill=(0, 0, 0, 150))
    im.paste(pill, (16, 16), pill); im.paste(lg, (30, 26), lg); return im
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#COR);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, lista, cor="9a3412"):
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
    print("tts", nome, x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:500]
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
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 643, len(dados)
ordem_max = max(d.get("ordem", 0) for d in dados)
VOZ_PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"
VOZ_CLIMA = "avocado_v2:vdc_5723"

# ---------- 1012: atualizar tempo (mesma URL) ----------
slug_tempo = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
item = next(d for d in dados if d["slug"] == slug_tempo)
UPD = ("Atualização — 30/12/2026 hr11:00: a Defesa Civil de Santa Catarina atualizou nesta quarta-feira (30), às 9h, "
 "os avisos de calor intenso (nº 232/2026) e de temporais (nº 231/2026), dos meteorologistas Augusto Pereira e Jéssica Silva. "
 "As máximas de hoje devem ficar entre 38°C e 40°C no Litoral Sul, faixa que inclui Sombrio e Balneário Gaivota — a previsão "
 "nº 364/2026, das 5h, falava em máxima se aproximando de 38°C; a atualização das 9h elevou a faixa. O calor é pontual, de um "
 "dia só, com temperaturas de 5°C a 10°C acima da média histórica e risco moderado para desconforto térmico; a frente fria vinda "
 "do Rio Grande do Sul reduz as temperaturas na quinta-feira (31). Os temporais começam nas áreas de divisa com o Rio Grande do Sul "
 "durante a tarde, avançam pelas demais regiões e seguem até o início da madrugada de quinta, com risco moderado nas áreas amarelas "
 "e alto nas laranjas para destelhamentos, danos na rede elétrica, queda de galhos e árvores, alagamentos e enxurradas, com raios, "
 "rajadas fortes de vento e granizo; não se descarta tempo severo pontual no Litoral. A orientação é hidratação constante, sombra e "
 "ambientes frescos nas horas mais quentes, atenção redobrada com crianças, idosos, gestantes e animais, e nunca deixar crianças ou "
 "animais sozinhos dentro de veículos. Em emergência, Defesa Civil pelo 199 e Bombeiros pelo 193.")
assert UPD[:40] not in " ".join(item["corpo"])
item["corpo"] = [UPD] + item["corpo"]
item["subtitulo"] = ("Defesa Civil atualizou às 9h: máximas de 38°C a 40°C hoje no Litoral Sul, incluindo Sombrio e Balneário Gaivota, "
                     "e temporais da tarde até o início da madrugada de quinta (31), com risco de destelhamentos, alagamentos e granizo")
item["resumo"] = ("Calor pode chegar a 40°C hoje (30) em Sombrio e Balneário Gaivota, segundo atualização da Defesa Civil das 9h; "
                  "temporais vêm da tarde até a madrugada de quinta (31)")
item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 11:00 de 30/12", item["label"])
audio_antigo = item["audio"]
item["audio"] = slug_tempo + "-v11.mp3"
fontes_tempo = [
 {"titulo": "Defesa Civil SC — atualização de calor intenso nº 232/2026, 30/12/2026 às 9h", "slug_curto": "TEMPO2026-43",
  "url": "https://defesacivil.sc.gov.br/atualizacao-calor-intenso-nesta-quarta-feira-30/"},
 {"titulo": "Defesa Civil SC — atualização de temporais nº 231/2026, 30/12/2026 às 9h", "slug_curto": "TEMPO2026-44",
  "url": "https://defesacivil.sc.gov.br/atualizacao-temporais-e-chuva-pontualmente-intensa-entre-a-tarde-de-quarta-30-e-a-madrugada-de-quinta-feira-31/"}]
for f in fontes_tempo:
    if f["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
        item.setdefault("fontes", []).append({"titulo": f["titulo"], "slug_curto": f["slug_curto"]})
audio(item["audio"],
 "Atualização do Portal LivreSom. A Defesa Civil de Santa Catarina atualizou nesta quarta-feira, dia trinta, às nove horas, os avisos de calor intenso e de temporais. "
 "As máximas de hoje devem ficar entre trinta e oito e quarenta graus no Litoral Sul, faixa que inclui Sombrio e Balneário Gaivota. A previsão das cinco horas falava em máxima perto de trinta e oito graus; a atualização das nove elevou a faixa. "
 "O calor é pontual, de um dia só, e a frente fria vinda do Rio Grande do Sul reduz as temperaturas na quinta-feira, dia trinta e um. "
 "Os temporais começam nas áreas de divisa com o Rio Grande do Sul durante a tarde e seguem até o início da madrugada de quinta, com risco de destelhamentos, danos na rede elétrica, queda de galhos e árvores, alagamentos e enxurradas, com raios, rajadas fortes e granizo. "
 "A orientação é hidratação constante, sombra nas horas mais quentes e atenção redobrada com crianças, idosos, gestantes e animais. Em emergência, Defesa Civil pelo um nove nove e Bombeiros pelo um nove três. "
 "Narração: repórter do Portal LivreSom.", VOZ_CLIMA)
p = BASE / "noticias" / (slug_tempo + ".html"); h = p.read_text(encoding="utf-8")
assert UPD[:40] not in h
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T11:00:00-03:00"', h, count=1)
assert audio_antigo in h
h = h.replace("/audios/" + audio_antigo, "/audios/" + item["audio"])
bloco_tempo = cards("🌡️ Calor de até 40°C hoje e temporais à tarde — Sombrio e Balneário Gaivota", [
 ("🌡️ Hoje, quarta-feira (30)", ["Máximas de 38°C a 40°C no Litoral Sul", "5°C a 10°C acima da média histórica", "Calor pontual, de um dia só"]),
 ("⛈️ Temporais", ["Da tarde de hoje até o início", "da madrugada de quinta (31)", "Raios, rajadas fortes e granizo"]),
 ("⚠️ Riscos", ["Destelhamentos e danos na rede elétrica", "Queda de galhos e árvores", "Alagamentos e enxurradas"]),
 ("🥤 Cuidados", ["Hidratação e sombra nas horas quentes", "Atenção com crianças, idosos,", "gestantes e animais", "Emergência: 199 e 193"])], cor="9a3412")
ancora = '<div class="artigo-corpo">'; assert ancora in h
h = h.replace(ancora, ancora + "\n        " + bloco_tempo + f"<p>{UPD}</p>", 1)
for f in fontes_tempo:
    li = (f'<li><span class="pl-fonte-titulo">{f["titulo"]}</span><br>'
          f'<a href="https://fonte.livresom.com/{f["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{f["slug_curto"]}</a></li>')
    assert "</ul></section>" in h
    h = h.replace("</ul></section>", li + "</ul></section>", 1)
travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug_tempo, item["label"])

# ---------- capas novas (fotos reais conferidas visualmente, inéditas) ----------
def capa(origem, nome, crop=None):
    im = Image.open(origem).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.resize((1200, 675))
    og = nome.replace("-limpo.webp", "-limpo-og-limpo.jpg")
    timbra(im).save(BASE / "images" / nome, quality=80)
    Image.open(BASE / "images" / nome).convert("RGB").crop((0, 22, 1200, 652)).save(BASE / "images" / og, quality=88)
    print(nome, (BASE / "images" / nome).stat().st_size, og, (BASE / "images" / og).stat().st_size)
    return nome, og

capa_meleiro, og_meleiro = capa("/tmp/ed11-20261230/meleiro.jpg",
    "meleiro-coleta-lixo-31-dezembro-20261230-limpo.webp", crop=(0, 90, 1536, 954))
capa_torres, og_torres = capa("/tmp/ed11-20261230/torres-feira.jpg",
    "torres-feira-artesanato-praca-getulio-vargas-20261230-limpo.webp", crop=(0, 40, 1024, 616))

novas = []
# ---------- 1013: Meleiro ----------
slug_m = "meleiro-coleta-lixo-quinta-31-dezembro-horario-especial-10h"
assert slug_m not in {d["slug"] for d in dados}
corpo_m = [
 "Quem mora em Meleiro deve deixar o lixo pronto mais cedo nesta quinta-feira (31), véspera de Ano Novo. A Prefeitura informou nesta quarta-feira (30) que a coleta de lixo no município será realizada normalmente na quinta, em horário especial, a partir das 10h.",
 "A orientação oficial é colocar os resíduos com antecedência, para não perder a passagem do caminhão, e evitar deixá-los nas vias públicas por muito tempo. O aviso vale para a coleta desta quinta-feira (31); a Prefeitura não divulgou, nesta nota, alteração para o feriado de sexta-feira (1º de janeiro).",
 "O Portal LivreSom atualiza esta matéria se a Prefeitura divulgar novo aviso para o feriado de Ano Novo.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Meleiro. Narração: repórter do Portal LivreSom."]
art_m = {"slug": slug_m, "data": "2026-12-30", "hora": "11:00", "imagem": capa_meleiro, "img_w": 1200, "img_h": 675,
 "imagem_tipo": "foto", "fonte_url": "", "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Meleiro · 30/12, 11:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html", "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug_m + ".mp3",
 "titulo": "Meleiro: coleta de lixo na quinta-feira (31) começa às 10h; veja o horário especial da véspera de Ano Novo",
 "subtitulo": "Prefeitura de Meleiro informou nesta quarta-feira (30) que a coleta será normal na quinta (31), a partir das 10h, e pede que os resíduos sejam colocados com antecedência",
 "resumo": "Coleta de lixo em Meleiro na quinta-feira (31) será normal, em horário especial a partir das 10h; Prefeitura pede resíduos colocados com antecedência",
 "cidade": "Meleiro", "cidade_key": "meleiro", "cidades_keys": ["meleiro"],
 "categoria": "Serviço", "categoria_key": "servico",
 "imagem_credito": "Foto: Emanoele Daiane/Prefeitura de Cuiabá — imagem ilustrativa",
 "img_alt": "Caminhão compactador branco de coleta de lixo com coletores de uniforme laranja carregando sacos de resíduos em rua residencial",
 "fonte_nome": "Prefeitura de Meleiro, 30/12/2026",
 "fontes": [{"titulo": "Prefeitura de Meleiro — coleta de lixo na quinta-feira (31) a partir das 10h, 30/12/2026", "slug_curto": "MELEIRO2026-03"}],
 "corpo": corpo_m}
audio(art_m["audio"],
 "Meleiro: coleta de lixo na quinta-feira, dia trinta e um, começa às dez horas. Veja o horário especial da véspera de Ano Novo. "
 "Quem mora em Meleiro deve deixar o lixo pronto mais cedo nesta quinta-feira. A Prefeitura informou nesta quarta-feira, dia trinta, que a coleta de lixo no município será realizada normalmente na quinta, em horário especial, a partir das dez horas. "
 "A orientação oficial é colocar os resíduos com antecedência, para não perder a passagem do caminhão, e evitar deixá-los nas vias públicas por muito tempo. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Meleiro. Narração: repórter do Portal LivreSom.", VOZ_PADRAO)
bloco_m = cards("🗑️ Coleta de lixo em Meleiro — quinta-feira (31)", [
 ("🕙 A partir das 10h", ["Quinta-feira, 31 de dezembro", "Véspera de Ano Novo", "Coleta normal, horário especial"]),
 ("📍 Onde", ["Meleiro", "Na rota habitual da coleta"]),
 ("♻️ Como ajudar", ["Colocar os resíduos com antecedência", "Não deixar o lixo por muito tempo", "nas vias públicas"])], cor="046a38")
novas.append((art_m, bloco_m, og_meleiro,
  [("MELEIRO2026-03", "Prefeitura de Meleiro — coleta de lixo na quinta-feira (31) a partir das 10h, 30/12/2026",
    "https://www.instagram.com/p/Dhkq1ZZAA-J/")]))

# ---------- 1014: Torres feira ----------
slug_t = "torres-feira-artesanato-praca-getulio-vargas-30-dezembro-3-janeiro"
assert slug_t not in {d["slug"] for d in dados}
corpo_t = [
 "A Feira de Artesanato de Torres começa nesta quarta-feira (30) e vai até domingo (3 de janeiro), na Praça Getúlio Vargas, sempre das 17h às 23h. A programação foi divulgada pela Prefeitura de Torres nesta quarta-feira.",
 "A feira reúne peças únicas, feitas à mão por artesãos locais, e funciona nos dias 30 e 31 de dezembro e 1º, 2 e 3 de janeiro, no mesmo horário, das 17h às 23h, no Centro da cidade. A realização é da Casa da Terra e do Artesanato, com apoio da Secretaria de Trabalho, Indústria e Comércio. A divulgação oficial não informa cobrança de entrada.",
 "É um programa de fim de tarde para quem está em Torres para a virada do ano: dá para conhecer o trabalho de quem produz na cidade e comprar presente feito à mão, a poucos passos da orla.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]
art_t = {"slug": slug_t, "data": "2026-12-30", "hora": "11:00", "imagem": capa_torres, "img_w": 1200, "img_h": 675,
 "imagem_tipo": "foto", "fonte_url": "", "destaque": False, "secao": "grid", "ordem": ordem_max + 2,
 "label": "Eventos · Torres · 30/12, 11:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html", "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug_t + ".mp3",
 "titulo": "Torres: Feira de Artesanato vai de hoje (30) a domingo (3) na Praça Getúlio Vargas; veja os horários",
 "subtitulo": "Peças feitas à mão por artesãos locais, das 17h às 23h, nos dias 30 e 31 de dezembro e 1º, 2 e 3 de janeiro, com realização da Casa da Terra e do Artesanato",
 "resumo": "Feira de Artesanato de Torres acontece de hoje (30) a domingo (3 de janeiro) na Praça Getúlio Vargas, das 17h às 23h, com artesãos locais",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Eventos", "categoria_key": "eventos",
 "imagem_credito": "Foto: Prefeitura de Piracicaba/divulgação — imagem ilustrativa",
 "img_alt": "Barracas azuis de feira de artesanato enfileiradas em praça, com visitantes caminhando entre as bancas em dia de sol",
 "fonte_nome": "Prefeitura de Torres, 30/12/2026",
 "fontes": [{"titulo": "Prefeitura de Torres — Feira de Artesanato de 30/12 a 03/01 na Praça Getúlio Vargas, 30/12/2026", "slug_curto": "FEIRATORRES2026-01"}],
 "corpo": corpo_t}
audio(art_t["audio"],
 "Torres: Feira de Artesanato vai de hoje, dia trinta, a domingo, dia três de janeiro, na Praça Getúlio Vargas. Veja os horários. "
 "A feira começa nesta quarta-feira e funciona nos dias trinta e trinta e um de dezembro e primeiro, dois e três de janeiro, sempre das dezessete às vinte e três horas, no Centro da cidade. "
 "São peças únicas, feitas à mão por artesãos locais. A realização é da Casa da Terra e do Artesanato, com apoio da Secretaria de Trabalho, Indústria e Comércio. A divulgação oficial não informa cobrança de entrada. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom.", VOZ_PADRAO)
bloco_t = cards("🎨 Feira de Artesanato de Torres — hoje (30) a domingo (3)", [
 ("📅 Quando", ["30 e 31 de dezembro", "1º, 2 e 3 de janeiro de 2027"]),
 ("🕙 Horário", ["Das 17h às 23h", "Todos os dias da feira"]),
 ("📍 Onde", ["Praça Getúlio Vargas", "Centro de Torres (RS)"]),
 ("🎨 O que tem", ["Peças feitas à mão", "Por artesãos locais", "Realização: Casa da Terra", "e do Artesanato"])], cor="7c3aed")
novas.append((art_t, bloco_t, og_torres,
  [("FEIRATORRES2026-01", "Prefeitura de Torres — Feira de Artesanato de 30/12 a 03/01 na Praça Getúlio Vargas, 30/12/2026",
    "https://www.instagram.com/p/DhkwHZjB-N9/")]))

for art, bloco, og, _f in novas:
    dados.insert(1, art)
for art, bloco, og, _f in novas:
    pagina = gp.render_artigo(art, dados)
    ancora = "<p>" + art["corpo"][0][:40]; assert ancora in pagina
    pagina = pagina.replace(ancora, bloco + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",
                            f"https://portal.livresom.com/images/{og}")
    pagina = re.sub(r'(<meta property="og:image:height" content=")\d+(">)', r'\g<1>630\g<2>', pagina)
    travas(pagina)
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), "alpha1", dados[0]["slug"], "novas", [a["slug"] for a, *_ in novas])

registros = [(f["slug_curto"], f["titulo"], f["url"], slug_tempo) for f in fontes_tempo]
for art, _b, _o, fl in novas:
    registros += [(s, t, u, art["slug"]) for s, t, u in fl]
for slug_curto, titulo, url, slug in registros:
    r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", slug_curto, titulo, url, slug],
                       cwd=BASE, capture_output=True, text=True)
    print("fonte", slug_curto, r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for slug, nome in [(slug_tempo, item["audio"])] + [(a["slug"], a["audio"]) for a, *_ in novas]:
    ha[slug] = {"seconds": dur(BASE / "audios" / nome), "src": f"/audios/{nome}"}
    print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug_tempo + r'\.html</loc>\s*<lastmod>)[^<]+',
            r'\g<1>2026-12-30', sm)
for art, _b, _o, _f in novas:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-30</lastmod>\n"
                        "    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-30T11:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn: sn = sn[:idx] + entrada + sn[idx:]
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
print("sitemaps ok")
print("OK edicao 11h")
