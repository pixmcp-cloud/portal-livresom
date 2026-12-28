#!/usr/bin/env python3
"""Edição 06h segunda 28/12/2026 — Bom Dia AMESC (Defesa Civil 362/2026
das 5h, INMET amarelo até terça, BR-101 fechando período de Natal,
Celesc último balanço 27/12 19h45) + matéria Gaivota 31 anos
(programação oficial da Prefeitura). Itens 871/872 sem confirmação
oficial, não publicados."""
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

def audio(nome, texto, voz=VOZ_SERVICO):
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
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def capa_bom_dia():
    slug = "bom-dia-amesc-2026-12-28"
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
    center("SEGUNDA  •  28/12/2026  •  06:00", 692, ImageFont.truetype(FB, 44), (255, 205, 60))
    center("Sol entre nuvens, temporal à tarde e Gaivota em festa amanhã", 748, ImageFont.truetype(FR, 34), (255, 255, 255))
    salvar_webp(im, webp)
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("capa bom dia", webp.stat().st_size, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
autor = {"autor": "Maikon Cristian", "autor_url": "/maikon.html",
         "autor_foto": "/maikon-cristian-colunista-20261216-480.webp"}

# ---------- BOM DIA AMESC ----------
capa_bom_dia()
slug = "bom-dia-amesc-2026-12-28"; assert slug not in slugs
corpo = [
 "⏳ Validade deste serviço: segunda-feira, 28/12/2026. A previsão da Defesa Civil de Santa Catarina nº 362/2026, das 5h de hoje, vale para hoje e os próximos dias; o alerta amarelo de tempestade do Instituto Nacional de Meteorologia, o INMET, segue até as 23h59 de terça-feira (29). Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta segunda-feira, 28 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
 "TEMPO: a segunda-feira amanhece mais amena em Sombrio, Balneário Gaivota e em toda a AMESC, depois do fim de semana de calor extremo e vendaval. Segundo a Defesa Civil de Santa Catarina, na previsão nº 362/2026 divulgada hoje às 5h, o sol aparece acompanhado de mais nuvens e, a partir da tarde, há condições para pancadas de chuva e temporais isolados, típicos de verão, com raios, rajadas de vento e chuva pontualmente intensa. As máximas variam de 24 a 28 graus na nossa região. O risco é baixo a pontualmente moderado para alagamentos, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos. O INMET mantém alerta amarelo de tempestade, de perigo potencial, até as 23h59 de terça-feira (29), com chuva de 20 a 30 milímetros por hora ou até 50 milímetros no dia, ventos de 40 a 60 quilômetros por hora e possibilidade de granizo. Na terça-feira (29), muitas nuvens e chuva a qualquer momento, mais intensa entre a tarde e a noite, com máximas de 28 a 32 graus no Litoral. Quem for à praia aproveita a manhã, acompanha o céu à tarde e mantém distância de árvore e de fiação caída. Em emergência, ligue 193, dos Bombeiros, ou 199, da Defesa Civil.",
 "ENERGIA: a rede elétrica segue em recuperação depois do vendaval do sábado. O último balanço divulgado pela Celesc, no domingo (27) às 19h45, mostrava 179 unidades consumidoras sem energia na Regional Criciúma, sendo 40 em Sombrio e 1 em Balneário Gaivota. Quem segue sem luz deve registrar a ocorrência nos canais oficiais da Celesc: telefone gratuito 0800 048 0196, WhatsApp (48) 99860-0067, aplicativo ou SMS para 48196 com as palavras SEM LUZ e o número da unidade consumidora, guardando o número do protocolo. O Portal LivreSom atualizará a matéria de energia assim que a Celesc divulgar um novo balanço.",
 "BR-101: esta segunda-feira (28) fecha o período de Natal na BR-101 Sul, entre Paulo Lopes e Passo de Torres, com mais de 1 milhão de veículos previstos pela Motiva Costeira entre os dias 23 e 28 de dezembro. Para hoje, os melhores horários para trafegar são antes das 7h e depois das 19h, no acesso a Sombrio, Balneário Gaivota e às praias da região. Socorro na rodovia pelo 0800 255 5550 e emergência pelo 191, da Polícia Rodoviária Federal. Saia com tempo e redobre a atenção com os temporais previstos para a tarde.",
 "AGENDA E SERVIÇO — Sombrio e Balneário Gaivota: em Balneário Gaivota, a Prefeitura e os serviços de saúde atendem em horário normal hoje, segunda-feira (28); amanhã, terça-feira (29), é feriado dos 31 anos de emancipação do município, com festa gratuita na Avenida Beira Mar, homenagens, corte do bolo de 31 metros e show da Banda GDO — a programação completa está na matéria do Portal LivreSom. Em Sombrio, seguem abertas as inscrições dos processos seletivos da Prefeitura, editais 01 e 02 de 2026, para cadastro reserva na Educação, na Saúde e na Administração, só pela internet, até as 18h de 6 de janeiro, com prova em 24 de janeiro. Em Jacinto Machado, quem se inscreveu nos processos seletivos da Prefeitura tem até hoje, segunda-feira (28), para pagar a taxa de inscrição, de 80 a 100 reais conforme o nível do cargo. E em Balneário Arroio do Silva, a contagem é para terça-feira (29): solenidade dos 31 anos do município às 20h30 e show nacional do Ira! às 21h30, no Palco Central.",
 "MANCHETES DO FIM DE SEMANA: a madrugada não trouxe ocorrência grave nova confirmada nos 17 municípios da cobertura. O domingo (27) foi de praia e Beira-Mar movimentadas em Balneário Gaivota e em Torres, no clima da virada do ano, e uma aposta registrada em Passo de Torres ganhou mais de 485 mil reais na Lotofácil. As matérias completas estão no Portal LivreSom.",
 "HORÓSCOPO: as previsões desta segunda-feira (28) para os 12 signos, com a taróloga Madame Astra, já estão no ar na página do horóscopo do Portal LivreSom, com áudio para ouvir e compartilhar no Status. No último pregão antes do Natal, o de quarta-feira (23), o dólar fechou a 5 reais e 65 centavos, com a bolsa em alta de 0,63 por cento; a B3 reabre hoje. O financeiro completo volta às 19h, aqui no Portal LivreSom.",
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: segunda-feira, 28 de dezembro de 2026, sol entre nuvens com temporal isolado à tarde, máximas de 24 a 28 graus e alerta amarelo do INMET até terça-feira (29) às 23h59. Como o morador se protege: praia de manhã, distância de árvores e de fiação caída, registro da falta de energia nos canais oficiais da Celesc e acompanhamento das atualizações do Portal LivreSom ao longo do dia. Boa segunda-feira a todas as famílias da AMESC.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET, da Celesc, da Motiva Costeira e das prefeituras de Balneário Gaivota e de Sombrio. Narração: repórter do Portal LivreSom.",
]
bd = {
 "slug": slug,
 "titulo": "Bom dia, AMESC: segunda (28) com sol entre nuvens, temporal à tarde em Sombrio e Balneário Gaivota e alerta amarelo até terça — 28/12",
 "subtitulo": "Defesa Civil SC prevê máximas de 24°C a 28°C e temporais isolados à tarde; Gaivota atende normal hoje e faz 31 anos amanhã, e a BR-101 Sul fecha o período de Natal",
 "resumo": "Segunda (28) em Sombrio e Balneário Gaivota: sol entre nuvens com temporal à tarde, energia em recuperação, BR-101, agenda da semana e horóscopo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-28", "hora": "06:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de segunda-feira, 28 de dezembro de 2026, às 6h",
 "fonte_nome": "Defesa Civil de Santa Catarina, INMET, Celesc, Motiva Costeira e prefeituras de Balneário Gaivota e de Sombrio",
 "fontes": [
  {"titulo": "Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 362/2026, 28/12/2026 às 5h", "slug_curto": "TEMPO2026-30"},
  {"titulo": "Motiva Costeira via Portal Litoral Sul — feriado de Natal na BR-101 Sul, fluxo até 28/12 e melhores horários", "slug_curto": "BR1012026-03"},
  {"titulo": "Prefeitura de Balneário Gaivota — fim de ano: três dias de festa, aniversário de 31 anos, Garota Verão e Réveillon", "slug_curto": "GAIVOTA2026-04"},
 ],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 2,
 "label": "Serviço · Sombrio · 28/12, 06:00", "data_cat": "", "data_city": "",
 **autor, "audio": slug + ".mp3", "corpo": corpo,
}
audio(bd["audio"], bd["titulo"] + ". " + " ".join(corpo))

# ---------- GAIVOTA 31 ANOS ----------
slug_g = "balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"
assert slug_g not in slugs
origem = BASE / "images/media-generation-foto-realista-foto-jornal-stic-0-57c3d5ef-ebfe-4ee4-9ef9-d52175e8bbd9.webp"
capa_g = BASE / "images" / f"{slug_g}.webp"; og_g = BASE / "images" / f"{slug_g}-og.jpg"
if not capa_g.exists():
    im = Image.open(origem).convert("RGB").resize((1200, 800), Image.LANCZOS)
    salvar_webp(im, capa_g)
    im.crop((0, 85, 1200, 715)).save(og_g, "JPEG", quality=84, optimize=True)
corpo_g = [
 "⏳ Validade deste serviço: programação de terça-feira, 29/12, a quinta-feira, 31/12/2026, na Avenida Beira Mar, em Balneário Gaivota, segundo a Prefeitura. Depois disso, confira a atualização mais recente.",
 "Balneário Gaivota comemora nesta terça-feira (29) os 31 anos de emancipação político-administrativa com festa gratuita na Avenida Beira Mar. A programação de fim de ano da Prefeitura, confirmada pela Secretaria de Turismo, tem três dias de atrações na orla: o aniversário do município na terça (29), a escolha da Garota Verão na quarta (30) e a festa de Réveillon na quinta (31).",
 "Na terça-feira (29), feriado municipal, a festa começa com a comemoração da emancipação e as homenagens, seguidas do tradicional corte do bolo de 31 metros — um metro para cada ano do município —, embalado pelo show da Banda GDO. A imprensa local aponta o cerimonial para as 19h30; o Portal LivreSom atualizará esta matéria assim que a Prefeitura confirmar o horário oficial de início.",
 "Na quarta-feira (30), a programação segue com a escolha da Garota Verão, concurso da Rádio 93 FM, e o show da banda Plano B. Na quinta-feira (31), a festa de Réveillon começa às 22h com o show do grupo Novos Garotos; depois da contagem regressiva e da queima de fogos sem estampido à meia-noite, a dupla Elton e Everton comanda a festa a partir das 0h10 para receber 2027.",
 "Serviço — onde: Avenida Beira Mar, em Balneário Gaivota. Quando: terça-feira (29), aniversário de 31 anos com bolo de 31 metros e show da Banda GDO; quarta-feira (30), Garota Verão e banda Plano B; quinta-feira (31), Réveillon a partir das 22h, com fogos sem estampido à meia-noite. Quanto custa: entrada gratuita, segundo a Prefeitura. Como o morador participa: é só chegar à orla com a família; quem vem de carro deve sair com tempo, porque a temporada já movimenta a cidade. E atenção ao tempo: a Defesa Civil de Santa Catarina prevê chuva a qualquer momento na terça-feira (29), mais intensa entre a tarde e a noite — acompanhe as atualizações do Portal LivreSom antes de sair de casa.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
]
g = {
 "slug": slug_g,
 "titulo": "Balneário Gaivota faz 31 anos nesta terça (29) com bolo de 31 metros na Beira-Mar; veja a programação até o Réveillon",
 "subtitulo": "Festa gratuita na orla tem homenagens, corte do bolo e show da Banda GDO na terça (29), Garota Verão na quarta (30) e Réveillon com fogos sem estampido na quinta (31), segundo a Prefeitura",
 "resumo": "Balneário Gaivota comemora 31 anos de emancipação nesta terça (29) com bolo de 31 metros na Avenida Beira Mar; programação gratuita segue até o Réveillon",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Cidades", "categoria_key": "cidades",
 "data": "2026-12-28", "hora": "06:00",
 "imagem": slug_g + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Bolo de aniversário gigante sobre mesas na avenida beira-mar de cidade litorânea, com famílias ao redor e palco de show ao fundo ao entardecer",
 "fonte_nome": "Prefeitura de Balneário Gaivota",
 "fontes": [{"titulo": "Prefeitura de Balneário Gaivota — fim de ano: três dias de festa, aniversário de 31 anos, Garota Verão e Réveillon", "slug_curto": "GAIVOTA2026-04"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Cidades · Balneário Gaivota · 28/12, 06:00", "data_cat": "", "data_city": "",
 **autor, "audio": slug_g + ".mp3", "corpo": corpo_g,
}
audio(g["audio"], g["titulo"] + ". " + " ".join(corpo_g))

dados.insert(1, bd); dados.insert(2, g)
print("topo:", [d["slug"] for d in dados[:5]])

# ---------- páginas + sitemaps + rodapé ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, ancora, titulo_cards, itens in [
 (bd, "<p>TEMPO:", "☀️ Bom dia, AMESC — segunda, 28/12/2026", [
  ("⛈️ Temporal à tarde", "Sol entre nuvens, máximas de 24°C a 28°C e alerta amarelo do INMET até terça, segundo a Defesa Civil SC"),
  ("🎂 Gaivota 31 anos amanhã", "Prefeitura atende normal hoje; terça (29) é feriado com bolo de 31 metros na Beira-Mar"),
  ("🛣️ BR-101 fecha o Natal", "Segunda de fluxo intenso; melhores horários antes das 7h e depois das 19h, segundo a Motiva Costeira"),
  ("💡 Energia em recuperação", "Último balanço da Celesc: 179 unidades sem luz na Regional Criciúma; registre no 0800 048 0196"),
 ]),
 (g, "<p>Balneário Gaivota comemora", "🎂 Balneário Gaivota — 31 anos de emancipação", [
  ("🎂 Terça (29)", "Homenagens, corte do bolo de 31 metros e show da Banda GDO na Avenida Beira Mar"),
  ("👑 Quarta (30)", "Escolha da Garota Verão (Rádio 93 FM) e show da banda Plano B"),
  ("🎆 Quinta (31)", "Réveillon a partir das 22h, fogos sem estampido à meia-noite e Elton e Everton às 0h10"),
  ("🎟️ Entrada gratuita", "Programação da Prefeitura para moradores e turistas na orla da Gaivota"),
 ]),
]:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, art["slug"]
    pagina = pagina.replace(ancora, cards(titulo_cards, itens) + ancora, 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{art['slug']}.webp",
                            f"https://portal.livresom.com/images/{art['slug']}-og.jpg")
    travas(pagina, art["slug"])
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-28</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-28T06:00:00-03:00</news:publication_date>\n"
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
print("sitemap-news manter", len(manter), "removidos", len(removidos))
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:4]])

idx_html = (BASE / "index.html").read_text(encoding="utf-8")
novo = re.sub(r"Conteúdo atualizado em \d{2}/\d{2}/2026\.", "Conteúdo atualizado em 28/12/2026.", idx_html, count=1)
assert novo != idx_html or "Conteúdo atualizado em 28/12/2026." in idx_html
(BASE / "index.html").write_text(novo, encoding="utf-8")
print("rodape index 28/12/2026")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art in (bd, g):
    mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[art["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    print("home-audio", art["slug"], ha[art["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
