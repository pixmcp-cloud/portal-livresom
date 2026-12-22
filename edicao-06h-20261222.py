#!/usr/bin/env python3
"""Edição das 06h de terça, 22/12/2026 — Bom Dia AMESC + atualização da
matéria do tempo (item 619 da coleta 05:21: Defesa Civil boletim 355/2026,
INMET laranja terça, MET Norway Gaivota, Epagri/Ciram via NSC Total).
Item 618 (incêndio Jacinto Machado) segurado: sem confirmação primária do
CBMSC localizada. Item 613 segue em apuração."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"
CLIMA = "avocado_v2:vdc_5723"

def audio(slug_mp3, voz, texto):
    mp3 = BASE / "audios" / slug_mp3
    if mp3.exists():
        print("audio existe", slug_mp3); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = texto.replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug_mp3, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert voz in x.stdout, "voz diferente da oficial"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", slug_mp3, mp3.stat().st_size)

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
    assert "portal-player-editorial" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug

# ---- capa Bom Dia premium 1200x800 (kit + faixa data/manchete) ----
def capa_bom_dia():
    slug = "bom-dia-amesc-2026-12-22"
    webp = BASE / "images" / f"{slug}.webp"; og = BASE / "images" / f"{slug}-og.jpg"
    if webp.exists() and og.exists():
        print("capa existe"); return
    kit = Image.open(BASE / "instagram/capas-referencia/kit-premium/bom-dia-amesc.jpg").convert("RGB")
    # recorte paisagem da arte vertical (topo: logo + BOM DIA AMESC + mapa)
    arte = kit.crop((0, 60, 756, 60 + 425)).resize((1200, 675), Image.LANCZOS)
    im = Image.new("RGB", (1200, 800), (6, 18, 40)); im.paste(arte, (0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 675, 1200, 679], fill=(255, 190, 40))
    FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    def center(txt, y, f, fill):
        bb = d.textbbox((0, 0), txt, font=f); d.text(((1200 - (bb[2] - bb[0])) / 2, y), txt, font=f, fill=fill)
    center("TERÇA-FEIRA  •  22/12/2026  •  06:00", 692, ImageFont.truetype(FB, 44), (255, 205, 60))
    center("Calor de até 35°C e temporais à tarde na AMESC", 748, ImageFont.truetype(FR, 34), (255, 255, 255))
    for q in (80, 74, 68, 62, 56, 50):
        im.save(webp, "WEBP", quality=q, method=6)
        if webp.stat().st_size <= 120000: break
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("capa", webp.stat().st_size, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")

capa_bom_dia()
slug = "bom-dia-amesc-2026-12-22"
assert slug not in {d["slug"] for d in dados}
corpo = [
 "⏳ Validade deste serviço: terça-feira, 22/12/2026. O aviso laranja de tempestade do INMET vale hoje até as 23h59, incluindo Sombrio e Balneário Gaivota. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta terça-feira, 22 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
 "TEMPO: a terça é de calor intenso e temporais em Sombrio, Balneário Gaivota e em toda a AMESC. Com o avanço de uma frente fria vinda do Rio Grande do Sul, as instabilidades começam nas áreas de divisa no início da tarde e avançam ao longo da tarde e da noite, com o Litoral Sul entre as regiões de destaque e risco baixo a moderado para destelhamentos, queda de galhos e árvores, danos na rede elétrica e alagamentos pontuais, segundo o boletim nº 355/2026 da Defesa Civil de Santa Catarina. As máximas podem chegar a 35 graus no Litoral Sul. O INMET mantém aviso laranja, o nível de perigo, de tempestade válido para hoje, das 00h às 23h59, com chuva de 30 a 60 milímetros por hora, ventos de 60 a 100 quilômetros por hora e possibilidade de granizo, incluindo Sombrio e Balneário Gaivota. O modelo da MET Norway para Balneário Gaivota, atualizado nesta madrugada, indica mínima de 22 graus, máxima de 31 graus e chuva a partir das 16h. Pela Epagri/Ciram, o Litoral Sul pode marcar 35,6 graus hoje, 37 graus na quarta-feira (23) e até 40,7 graus na quinta-feira (24), véspera de Natal. Em emergência, ligue 199, da Defesa Civil, ou 193, dos Bombeiros.",
 "AGENDA DE HOJE — BALNEÁRIO GAIVOTA: às 10h, a Prefeitura inaugura o novo Posto de Guarda-Vidas Central, na Avenida Beira-Mar, no Centro, com 160 metros quadrados e sala de observação com vista da areia. A cerimônia é aberta à comunidade, com representantes da Prefeitura e do Corpo de Bombeiros Militar. Para quem for à praia, a orientação é procurar os trechos guarnecidos por guarda-vidas e respeitar as bandeiras de sinalização.",
 "AGENDA DE HOJE — TORRES: às 19h, o Papai Noel nos Bairros chega ao bairro José Bonifácio, dentro da programação de Natal da cidade. A matéria completa, com o roteiro dos próximos dias, está no Portal LivreSom.",
 "BR-101: sem interdição no trecho regional da BR-101 nesta manhã. A concessionária Motiva Costeira projeta mais de 1 milhão de veículos no trecho Sul durante o Natal, entre 23 e 28 de dezembro, e mais de 2,2 milhões entre 23 de dezembro e 4 de janeiro — quem for viajar deve programar a saída fora dos horários de pico.",
 "MANCHETES DA MADRUGADA: em Sombrio, a Polícia Militar prendeu um homem por tráfico de drogas no bairro São Francisco na noite de segunda (21); com apoio do cão de faro Argo, foram apreendidas 12 porções de cocaína, três pés de maconha e uma porção de maconha, e o preso foi levado à Delegacia de Araranguá. Santa Catarina tem a gestão estadual mais bem avaliada do Brasil no Ranking de Governadores 2026 da AtlasIntel, com 60,8% de ótimo ou bom; o governador Jorginho Mello é o quarto mais aprovado do país, com 69,9%. E a Polícia Militar de Santa Catarina abriu o cadastro da operação Viagem Segura, em que o morador registra a casa no aplicativo e as rondas passam pelo endereço durante as férias. As três matérias completas estão no Portal LivreSom.",
 "FINANCEIRO: no fechamento de segunda-feira (21), o dólar comercial caiu 0,07% e fechou a R$ 5,6565, e o Ibovespa subiu 1,41%, aos 167.388 pontos. O financeiro completo volta às 19h, aqui no Portal LivreSom.",
 "HORÓSCOPO: as previsões desta terça-feira (22) para os 12 signos, com a taróloga Madame Astra, já estão no ar na página do horóscopo do Portal LivreSom, com áudio para ouvir e compartilhar no Status.",
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: terça-feira, 22 de dezembro de 2026, com temporais principalmente à tarde e à noite. Como o morador se protege: evitar áreas alagadas, árvores e rede elétrica durante o temporal, e acompanhar as atualizações do Portal LivreSom ao longo do dia.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET, da MET Norway, da Epagri/Ciram e da Polícia Militar. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": slug,
 "titulo": "Bom dia, AMESC: terça de calor de até 35°C e temporais à tarde em Sombrio e Balneário Gaivota — 22/12",
 "subtitulo": "INMET mantém aviso laranja de tempestade até as 23h59; Posto de Guarda-Vidas Central é inaugurado hoje às 10h na Gaivota e Papai Noel chega ao José Bonifácio, em Torres, às 19h",
 "resumo": "Terça-feira (22) em Sombrio e Balneário Gaivota: calor perto de 35°C, temporais à tarde e aviso laranja do INMET; agenda do dia, manchetes da madrugada, financeiro e horóscopo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-22", "hora": "06:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de terça-feira, 22 de dezembro de 2026, às 6h",
 "fonte_nome": "Defesa Civil de Santa Catarina, INMET, MET Norway e Epagri/Ciram", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Sombrio · 22/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(art["audio"], PADRAO, art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
pagina = gp.render_artigo(art, dados)
bd_cards = cards("☀️ Bom dia, AMESC — terça-feira, 22/12", [
 ("🌡️ Até 35°C no Litoral Sul", "Calor intenso em Sombrio e Balneário Gaivota nesta terça (22), segundo a Defesa Civil de SC"),
 ("⛈️ Aviso laranja do INMET", "Tempestade hoje até as 23h59: chuva forte, ventos de 60 a 100 km/h e granizo"),
 ("🏖️ Guarda-vidas às 10h", "Inauguração do Posto Central na Avenida Beira-Mar, Centro de Balneário Gaivota"),
 ("🎅 Papai Noel às 19h", "Papai Noel nos Bairros no José Bonifácio, em Torres"),
])
pagina = pagina.replace("<p>TEMPO:", bd_cards + "<p>TEMPO:", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                        f"https://portal.livresom.com/images/{slug}-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-22</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-22T06:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]

# ---- atualização matéria do tempo (item 619, mesma URL) ----
wslug = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"
w = next(d for d in dados if d["slug"] == wslug)
w["titulo"] = "Tempo em Sombrio e Balneário Gaivota nesta terça (22): calor perto de 35°C, temporais à tarde e aviso laranja do INMET"
w["subtitulo"] = "Frente fria vinda do RS traz temporais a partir do início da tarde no Litoral Sul; Epagri/Ciram projeta até 40,7°C na quinta (24), véspera de Natal"
w["resumo"] = "Terça-feira (22) de calor intenso e temporais na AMESC: máximas perto de 35°C, aviso laranja do INMET até as 23h59 e chuva a partir das 16h na Gaivota, segundo a MET Norway"
w["corpo"][0] = "⏳ Validade deste alerta: aviso laranja (perigo) de tempestade do INMET nesta terça-feira, 22/12/2026, das 00h às 23h59, incluindo Sombrio e Balneário Gaivota; observação da Defesa Civil de SC para temporais entre as tardes e noites de terça (22) a quinta (24), válida até as 20h de quinta. Depois disso, considere encerrado e confira a atualização mais recente."
atualizacao = ("Atualização — 22/12/2026 hr06:00: a terça-feira (22) em Sombrio, Balneário Gaivota e em toda a AMESC é de calor intenso e temporais com o avanço de uma frente fria vinda do Rio Grande do Sul. Segundo o boletim nº 355/2026 da Defesa Civil de Santa Catarina, as instabilidades começam nas áreas de divisa no início da tarde e avançam ao longo da tarde e da noite, com o Litoral Sul entre as regiões de destaque e risco baixo a moderado para destelhamentos, queda de galhos e árvores, danos na rede elétrica e alagamentos pontuais. As máximas podem chegar a 35 graus no Litoral Sul e no Oeste. O INMET mantém o aviso laranja, o nível de perigo, de tempestade válido para hoje, das 00h às 23h59, com chuva de 30 a 60 milímetros por hora, ou 50 a 100 milímetros no dia, ventos de 60 a 100 quilômetros por hora e possibilidade de granizo, incluindo Sombrio e Balneário Gaivota. O modelo da MET Norway para Balneário Gaivota, atualizado nesta madrugada, indica mínima de 22 graus, máxima de 31 graus e chuva a partir das 16h. Pela Epagri/Ciram, o Litoral Sul pode marcar 35,6 graus hoje, 37 graus na quarta-feira (23) e até 40,7 graus na quinta-feira (24), véspera de Natal. Na quarta, o INMET mantém aviso amarelo de tempestade até as 23h59. Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: temporais principalmente à tarde e à noite desta terça (22). Como o morador se protege: evitar áreas alagadas, árvores e rede elétrica durante o temporal; em emergência, ligue 199, da Defesa Civil, ou 193, dos Bombeiros.")
if not w["corpo"][1].startswith("Atualização — 22/12/2026 hr06:00"):
    w["corpo"].insert(1, atualizacao)
w["audio"] = wslug + "-v15.mp3"
audio(w["audio"], CLIMA, w["titulo"] + ". " + w["corpo"][0] + " " + atualizacao +
      " Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET, da MET Norway e da Epagri/Ciram. Narração: repórter do Portal LivreSom.")
pagina = gp.render_artigo(w, dados)
w_cards = cards("⛈️ Tempo nesta terça (22) — Sombrio, Gaivota e AMESC", [
 ("🌡️ Até 35°C no Litoral Sul", "Máximas perto de 35 graus hoje; Epagri/Ciram projeta 35,6°C no Litoral Sul"),
 ("🟠 Aviso laranja do INMET", "Tempestade hoje até as 23h59: chuva de 30 a 60 mm/h, ventos de 60 a 100 km/h e granizo"),
 ("🌧️ Chuva a partir das 16h", "MET Norway indica mínima de 22°C e máxima de 31°C na Gaivota, com chuva no fim da tarde"),
 ("🔥 Quinta até 40,7°C", "Véspera de Natal pode ser o dia mais quente da semana no Litoral Sul, segundo a Epagri/Ciram"),
])
pagina = pagina.replace("<p>Atualização — 22/12/2026 hr06:00", w_cards + "<p>Atualização — 22/12/2026 hr06:00", 1)
travas(pagina, wslug)
(BASE / "noticias" / f"{wslug}.html").write_text(pagina, encoding="utf-8")
print("pagina tempo atualizada", len(pagina))

(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
