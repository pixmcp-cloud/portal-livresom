#!/usr/bin/env python3
"""Edição 06h sexta 25/12/2026 (Natal) — Bom Dia AMESC + atualização da
matéria do tempo na mesma URL (item 777, boletim Defesa Civil SC
nº 359/2026 das 5h; item 778 energia sem balanço novo, apurar).
Item 776 (carro em chamas Araranguá) segue apurar, sem publicar."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZES = {"servico": "avocado_v2:vdc_5723_pt_br_2324b424",
         "clima": "avocado_v2:vdc_5723"}
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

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
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')

def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2"):
        assert marca not in pagina, (slug, marca)
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

def salvar_webp(im, destino, teto=120000):
    if destino.exists():
        print("capa existe", destino.name); return
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def capa_bom_dia():
    slug = "bom-dia-amesc-2026-12-25"
    webp = BASE / "images" / f"{slug}.webp"; og = BASE / "images" / f"{slug}-og.jpg"
    if webp.exists() and og.exists():
        print("capa bom dia existe"); return
    kit = Image.open(BASE / "instagram/capas-referencia/kit-premium/bom-dia-amesc.jpg").convert("RGB")
    arte = kit.crop((0, 140, 756, 700)).resize((1200, 675), Image.LANCZOS)
    im = Image.new("RGB", (1200, 800), (6, 18, 40)); im.paste(arte, (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 675, 1200, 679], fill=(255, 190, 40))
    FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    def center(txt, y, f, fill):
        bb = d.textbbox((0, 0), txt, font=f); d.text(((1200 - (bb[2] - bb[0])) / 2, y), txt, font=f, fill=fill)
    center("SEXTA-FEIRA  •  25/12/2026  •  06:00", 692, ImageFont.truetype(FB, 44), (255, 205, 60))
    center("Natal de sol e calor na AMESC", 748, ImageFont.truetype(FR, 34), (255, 255, 255))
    salvar_webp(im, webp)
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("capa bom dia", webp.stat().st_size, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}

# fontes curtas novas
fl = json.loads((BASE / "fontes-links.json").read_text(encoding="utf-8"))
fl["links"].setdefault("TEMPO2026-07", {
    "titulo": "Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 359/2026, 25/12/2026",
    "url": "https://defesacivil.sc.gov.br/previsao-para-os-proximos-5-dias-25-12-3/",
    "materia": "bom-dia-amesc-2026-12-25", "criado": "2026-12-25"})
(BASE / "fontes-links.json").write_text(json.dumps(fl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---------- BOM DIA AMESC ----------
capa_bom_dia()
slug = "bom-dia-amesc-2026-12-25"; assert slug not in slugs
corpo = [
 "⏳ Validade deste serviço: sexta-feira, 25/12/2026, dia de Natal. A previsão da Defesa Civil de Santa Catarina nº 359/2026, das 5h de hoje, vale para hoje e os próximos dias; o aviso amarelo de tempestade do Instituto Nacional de Meteorologia, o INMET, vale hoje até as 23h59, e o aviso laranja de sábado (26) vale das 0h às 23h59 daquele dia. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Feliz Natal. Este é o serviço da manhã do Portal LivreSom para esta sexta-feira, 25 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
 "TEMPO: o Natal amanhece com sol e calor em Sombrio, Balneário Gaivota e em toda a AMESC. Segundo a Defesa Civil de Santa Catarina, na previsão nº 359/2026 divulgada hoje às 5h, o sol predomina, com sensação de abafamento e máximas chegando aos 35 graus. À tarde, o calor combinado com a umidade favorece pancadas de chuva e temporais isolados, em especial entre os planaltos e o Litoral, com risco baixo a moderado para os temporais e alto a muito alto para ocorrências do calor, como desidratação, insolação e mal-estar. O INMET mantém aviso amarelo de tempestade hoje até as 23h59, incluindo Sombrio e Balneário Gaivota. No sábado (26), uma frente fria muda o tempo em todo o estado, com chuva e temporais a partir do início da tarde nas áreas de divisa com o Rio Grande do Sul, e o INMET mantém aviso laranja para o sábado. No domingo (27), as máximas caem para 25 a 27 graus dos Planaltos ao Litoral. Da ventania da véspera, equipes da Celesc seguem no restabelecimento da energia em Balneário Gaivota e na região; quem ainda estiver sem luz pode registrar a ocorrência pelo 0800 048 0196 ou pelo aplicativo da Celesc, sem nunca se aproximar de fio caído ou rompido. Em emergência, ligue 193, dos Bombeiros, ou 199, da Defesa Civil. A matéria completa do tempo está atualizada no Portal LivreSom.",
 "BR-101: a Operação Natal da Polícia Rodoviária Federal segue nas rodovias federais de Santa Catarina até domingo (27). Hoje, dia de Natal, vale das 6h às 12h a restrição de tráfego para cargas superdimensionadas; a restrição volta no domingo (27), das 16h às 22h. Quem for pegar a estrada neste feriado deve redobrar a atenção com o calor, com os temporais isolados previstos para a tarde e com o movimento de retorno no fim de semana.",
 "AGENDA E SERVIÇO — Sombrio e Balneário Gaivota: em Balneário Gaivota, hoje é feriado de Natal e não há expediente na Prefeitura; o Serviço de Horário Estendido, o SHE, também fica fechado hoje, e os serviços essenciais funcionam por escala, conforme os horários especiais de fim de ano já publicados no Portal LivreSom. Em Sombrio, quem fica na cidade tem cinema neste feriado: o Cine Mais Arte Sombrio reabre hoje com a programação de 25 a 30 de dezembro; nesta sexta, Vingadores: Doutor Destino passa em 2D dublado às 17h, às 18h e às 21h, e em 3D dublado às 20h15, com ingresso a 28 reais a inteira e 14 reais a meia-entrada. E a Ponte Pênsil de pedestres entre Torres e Passo de Torres, fechada desde as 21h de ontem, reabre hoje às 7h, com limite de dez adultos sobre a ponte ao mesmo tempo; até lá, a travessia é pela ponte de concreto.",
 "MANCHETES DA MADRUGADA: a ventania da véspera de Natal deixou bairros de Balneário Gaivota sem energia e derrubou um galho de grande porte sobre a garagem de um imóvel na marginal da BR-101, no bairro Nova Guarita, em Sombrio, retirado pelos Bombeiros com motosserras. No Morro dos Conventos, em Araranguá, começa hoje o reforço dos Bombeiros com ambulância extra até 10 de janeiro. E fica o cuidado do feriado: fogos com estampido são proibidos em Sombrio, em Balneário Gaivota e em toda Santa Catarina, e a sobra da ceia deve ir para a geladeira em até duas horas. As matérias completas estão no Portal LivreSom.",
 "HORÓSCOPO: as previsões desta sexta-feira (25), dia de Natal, para os 12 signos, com a taróloga Madame Astra, já estão no ar na página do horóscopo do Portal LivreSom, com áudio para ouvir e compartilhar no Status. O financeiro completo volta às 19h, aqui no Portal LivreSom.",
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: sexta-feira, 25 de dezembro de 2026, Natal com sol, calor de até 35 graus e temporal isolado à tarde. Como o morador se protege: hidratação, sombra nos horários mais quentes, distância de árvores e de fiação caída e acompanhamento das atualizações do Portal LivreSom ao longo do dia. Feliz Natal a todas as famílias da AMESC.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET, da Polícia Rodoviária Federal e das prefeituras de Balneário Gaivota e de Torres. Narração: repórter do Portal LivreSom.",
]
bd = {
 "slug": slug,
 "titulo": "Bom dia, AMESC: Natal de sol, calor de até 35°C e temporal isolado à tarde em Sombrio e Balneário Gaivota — 25/12",
 "subtitulo": "Defesa Civil SC prevê máximas chegando aos 35°C hoje e frente fria no sábado (26); Ponte Pênsil reabre às 7h, cinema de Sombrio reabre no feriado e Gaivota sem expediente",
 "resumo": "Sexta-feira (25), Natal, em Sombrio e Balneário Gaivota: sol, calor de até 35°C, temporal isolado à tarde, BR-101, agenda do feriado, manchetes da madrugada e horóscopo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-25", "hora": "06:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de sexta-feira, 25 de dezembro de 2026, às 6h",
 "fonte_nome": "Defesa Civil de Santa Catarina, INMET, Polícia Rodoviária Federal e prefeituras de Balneário Gaivota e de Torres",
 "fontes": [{"titulo": "Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 359/2026, 25/12/2026", "slug_curto": "TEMPO2026-07"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Sombrio · 25/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(bd["audio"], bd["titulo"] + ". " + " ".join(corpo), VOZES["servico"])
dados.insert(1, bd)
print("topo:", [d["slug"] for d in dados[:4]])

# ---------- TEMPO: atualização mesma URL (item 777) ----------
tempo = next(d for d in dados if d["slug"] == "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus")
bloco = ("Atualização — 25/12/2026 hr06:00: a Defesa Civil de Santa Catarina divulgou nesta sexta-feira (25), "
 "dia de Natal, às 5h, a previsão para os próximos 5 dias nº 359/2026, da meteorologista Francine Sacco. "
 "O sol predomina em Sombrio, Balneário Gaivota e em todo o estado, com sensação de abafamento e máximas "
 "chegando aos 35°C; à tarde, o calor combinado com a umidade favorece pancadas de chuva e temporais isolados "
 "em todas as regiões, em especial entre os planaltos e o Litoral, com risco baixo a moderado para os temporais "
 "e alto a muito alto para ocorrências do calor, como desidratação, insolação e mal-estar, principalmente em "
 "crianças, idosos, gestantes, animais, pessoas com doenças crônicas e trabalhadores expostos ao sol. O aviso "
 "amarelo de tempestade do Instituto Nacional de Meteorologia, o INMET, segue válido hoje até as 23h59, "
 "incluindo Sombrio e Balneário Gaivota. No sábado (26), uma frente fria muda o tempo em todo o estado, com "
 "chuva e temporais a partir das áreas de divisa com o Rio Grande do Sul no início da tarde, risco moderado "
 "para alagamentos, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos, e o INMET mantém "
 "o aviso laranja de tempestade para o sábado, das 0h às 23h59. No domingo (27), as máximas caem para 25°C a "
 "27°C dos Planaltos ao Litoral; na segunda (28) e na terça-feira (29), muitas nuvens e chuva à tarde e à "
 "noite, com máximas abaixo de 30°C. Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC; quando: Natal "
 "(25) com aviso amarelo até as 23h59 e sábado (26) com frente fria e aviso laranja; como o morador se "
 "protege: hidratação, evitar o sol forte no pico do calor, não se abrigar sob árvores nem tocar fiação caída; "
 "falta de energia: Celesc pelo 0800 048 0196 ou pelo aplicativo; emergência: Bombeiros 193 e Defesa Civil 199. "
 "O Portal LivreSom atualiza esta matéria com o boletim das 11h de hoje e com a confirmação da normalização "
 "da energia na Gaivota.")
validade = ("⏳ Validade deste alerta: Natal (25) com sol, calor de até 35°C e temporais isolados à tarde, "
 "segundo a Defesa Civil de Santa Catarina (previsão nº 359/2026, de 25/12 às 5h), e aviso amarelo (perigo "
 "potencial) de tempestade do INMET hoje até as 23h59, incluindo Sombrio e Balneário Gaivota; frente fria no "
 "sábado (26), com aviso laranja (perigo) de tempestade do INMET das 0h às 23h59. Depois disso, considere "
 "encerrado e confira a atualização mais recente.")
titulo_t = "Natal em Sombrio e Balneário Gaivota tem sol, calor de até 35°C e risco de temporais isolados à tarde, diz Defesa Civil"
subtitulo_t = "Previsão nº 359/2026, das 5h desta sexta (25): máximas chegando aos 35°C e temporais isolados à tarde; sábado (26) tem frente fria e aviso laranja do INMET"
if not any(p.startswith("Atualização — 25/12/2026 hr06:00") for p in tempo["corpo"]):
    tempo["corpo"][0] = validade
    tempo["corpo"].insert(1, bloco)
tempo["titulo"] = titulo_t
tempo["subtitulo"] = subtitulo_t
tempo["resumo"] = "Defesa Civil SC, previsão nº 359/2026 das 5h de 25/12: Natal de sol e abafamento, máximas chegando aos 35°C, temporais isolados à tarde e frente fria no sábado (26)"
tempo["fonte_nome"] = "Defesa Civil de Santa Catarina, previsão nº 359/2026 de 25/12/2026 às 5h; INMET, avisos amarelo de hoje e laranja de sábado (26)"
tempo["label"] = "Clima · Sombrio e Balneário Gaivota · 25/12, 06:00"
if not any(f.get("slug_curto") == "TEMPO2026-07" for f in tempo.get("fontes", [])):
    tempo["fontes"] = [{"titulo": "Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 359/2026, 25/12/2026",
                        "slug_curto": "TEMPO2026-07"}] + tempo.get("fontes", [])
tempo["audio"] = tempo["slug"] + "-v33.mp3"
audio(tempo["audio"], titulo_t + ". " + validade + " " + bloco +
      " Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina e do INMET. Narração: repórter do Portal LivreSom.",
      VOZES["clima"])

# patch HTML do tempo preservando blocos/cards já publicados
hp = BASE / "noticias" / f"{tempo['slug']}.html"
pagina_t = hp.read_text(encoding="utf-8")
if "25/12/2026 hr06:00" not in pagina_t:
    pagina_t = re.sub(r"<title>.*?</title>", f"<title>{H.escape(titulo_t)} — Portal LivreSom</title>", pagina_t, count=1, flags=re.S)
    pagina_t = re.sub(r'(<h1[^>]*>).*?(</h1>)', lambda m: m.group(1) + H.escape(titulo_t) + m.group(2), pagina_t, count=1, flags=re.S)
    pagina_t = re.sub(r'(<p class="artigo-subtitulo">).*?(</p>)', lambda m: m.group(1) + H.escape(subtitulo_t) + m.group(2), pagina_t, count=1, flags=re.S)
    # validade = primeiro <p> dentro de artigo-corpo
    pagina_t = re.sub(r'(<div class="artigo-corpo">\s*<p>).*?(</p>)',
                      lambda m: m.group(1) + H.escape(validade) + m.group(2) + f"\n        <p>{H.escape(bloco)}</p>",
                      pagina_t, count=1, flags=re.S)
    pagina_t = pagina_t.replace("<b>🌡️ 36°C a 39°C, podendo passar de 40°C</b><span>Máximas previstas para o Natal no Litoral, segundo a Defesa Civil de Santa Catarina; temporais isolados à tarde</span>",
                                "<b>🌡️ Calor de até 35°C no Natal</b><span>Máximas chegando aos 35°C nesta sexta (25), segundo a Defesa Civil SC; temporais isolados à tarde</span>")
    pagina_t = re.sub(r'dateModified": "[^"]+"', 'dateModified": "2026-12-25T06:00:00-03:00"', pagina_t, count=1)
    pagina_t = re.sub(r'content="/audios/defesa-civil[^"]+\.mp3"', f'content="/audios/{tempo["audio"]}"', pagina_t, count=1)
    pagina_t = pagina_t.replace("-v32.mp3", "-v33.mp3")
    fonte_li = ('<li><span class="pl-fonte-titulo">Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 359/2026, 25/12/2026</span><br>'
                '<a href="https://fonte.livresom.com/TEMPO2026-07" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-07</a></li>')
    pagina_t = pagina_t.replace('<ul class="pl-fontes-lista">', '<ul class="pl-fontes-lista">' + fonte_li, 1)
travas(pagina_t, tempo["slug"])
hp.write_text(pagina_t, encoding="utf-8")
print("pagina tempo", len(pagina_t))

# ---------- página Bom Dia + sitemaps ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
pagina = gp.render_artigo(bd, dados)
ancora = "<p>TEMPO:"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("☀️ Bom dia, AMESC — sexta-feira, 25/12, Natal", [
 ("🌡️ Sol e calor de até 35°C", "Máximas chegando aos 35°C hoje em Sombrio e Balneário Gaivota, segundo a Defesa Civil SC"),
 ("⛈️ Temporal isolado à tarde", "Aviso amarelo do INMET hoje até as 23h59; sábado (26) tem frente fria e aviso laranja"),
 ("🛣️ BR-101 na Operação Natal", "Restrição a cargas superdimensionadas hoje, das 6h às 12h, segundo a PRF"),
 ("🌉 Ponte Pênsil reabre às 7h", "Travessia entre Torres e Passo de Torres reabre hoje às 7h, limite de dez adultos por vez"),
]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                        f"https://portal.livresom.com/images/{slug}-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-25</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-25T06:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(bd['titulo'])}</news:title>\n"
 f"      <news:keywords>{bd['cidade']}, {bd['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
u_t = f"https://portal.livresom.com/noticias/{tempo['slug']}.html"
sm = re.sub(r"(<loc>" + re.escape(u_t) + r"</loc>\s*<lastmod>)[^<]+", r"\g<1>2026-12-25", sm)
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
print("sitemap-news manter", len(manter), "removidos", len(removidos))
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])

# rodapé home + home-audio
index = (BASE / "index.html").read_text(encoding="utf-8")
index2 = index.replace("Conteúdo atualizado em 24/12/2026", "Conteúdo atualizado em 25/12/2026")
if index2 != index:
    (BASE / "index.html").write_text(index2, encoding="utf-8"); print("rodape atualizado")
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art in (bd, tempo):
    mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[art["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    print("home-audio", art["slug"], ha[art["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
