#!/usr/bin/env python3
"""Edição 06h sábado 26/12/2026 — Bom Dia AMESC + atualizações na mesma
URL: horários de fim de ano da Gaivota (item 801, Decreto 099/2026)
e feriado de emancipação de São João do Sul hoje (item 804).
Itens 802/803/808 já publicados; 795-800 seguem apurar."""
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
    slug = "bom-dia-amesc-2026-12-26"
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
    center("SÁBADO  •  26/12/2026  •  06:00", 692, ImageFont.truetype(FB, 44), (255, 205, 60))
    center("Sábado de calor e temporal à tarde", 748, ImageFont.truetype(FR, 34), (255, 255, 255))
    salvar_webp(im, webp)
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("capa bom dia", webp.stat().st_size, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}

# ---------- BOM DIA AMESC ----------
capa_bom_dia()
slug = "bom-dia-amesc-2026-12-26"; assert slug not in slugs
corpo = [
 "⏳ Validade deste serviço: sábado, 26/12/2026. A previsão da Defesa Civil de Santa Catarina nº 360/2026, das 5h de hoje, vale para hoje e os próximos dias; o aviso laranja de tempestade do Instituto Nacional de Meteorologia, o INMET, vale hoje das 0h às 23h59. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para este sábado, 26 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
 "TEMPO: o sábado amanhece com calor forte em Sombrio, Balneário Gaivota e em toda a AMESC, e a virada vem à tarde. Segundo a Defesa Civil de Santa Catarina, na previsão nº 360/2026 divulgada hoje às 5h, uma frente fria chega ao estado, aumenta as nuvens ainda pela manhã e provoca chuva e temporais em todas as regiões, começando pelas áreas de divisa com o Rio Grande do Sul no início da tarde, com raios, rajadas de vento, chuva pontualmente intensa e eventual granizo. Antes da chuva, o calor aperta de novo: o risco segue muito alto para ocorrências do calor intenso, e a atualização da Defesa Civil apontava este sábado como o pico da onda de calor, com temperaturas entre 40 e 43 graus em áreas do Litoral. O INMET mantém aviso laranja, de perigo, de tempestade hoje das 0h às 23h59, incluindo Sombrio, Balneário Gaivota e toda a AMESC, com chuva de 30 a 60 milímetros por hora e ventos de 60 a 100 quilômetros por hora. No domingo (27), o tempo segue instável e as máximas caem para 25 a 28 graus dos Planaltos ao Litoral. Quem for à praia aproveita a manhã e fica de olho no céu à tarde: nada de se abrigar debaixo de árvore nem se aproximar de fio caído. Em emergência, ligue 193, dos Bombeiros, ou 199, da Defesa Civil. A matéria completa do tempo está no Portal LivreSom.",
 "BR-101: hoje é o dia de maior movimento do feriado de Natal na BR-101 Sul. Segundo a Motiva Costeira, a previsão é de 240 mil veículos neste sábado entre Paulo Lopes e Passo de Torres, com grande movimentação das 7h às 19h, no acesso a Sombrio, Balneário Gaivota e às praias da região. O retorno mais pesado é esperado no domingo (27), das 10h às 16h. A Operação Natal da Polícia Rodoviária Federal segue até domingo às 23h59. Quem pegar a estrada deve sair com tempo, redobrar a atenção com o calor e com os temporais previstos para a tarde; socorro na rodovia pelo 0800 255 5550 e emergência pelo 191, da Polícia Rodoviária Federal.",
 "AGENDA E SERVIÇO — Sombrio e Balneário Gaivota: em Balneário Gaivota, a Prefeitura e a saúde têm horários especiais de fim de ano: na segunda-feira (28), as Estratégias de Saúde da Família, as ESFs, o Tratamento Fora de Domicílio, o TFD, e as farmácias funcionam em horário normal; na terça-feira (29), Dia do Município, é feriado, sem expediente administrativo, e o Serviço de Horário Estendido, o SHE, atende das 8h às 17h; na quarta (30) e na quinta-feira (31), ponto facultativo, com o SHE das 8h às 17h na quarta e das 6h às 14h na quinta; no dia 1º de janeiro não há expediente, e o retorno normal é na segunda-feira, 4 de janeiro. Os horários completos estão atualizados na matéria do Portal LivreSom. Em Sombrio, seguem abertas as inscrições dos processos seletivos da Prefeitura, editais 01 e 02 de 2026, para cadastro reserva na Educação, na Saúde e na Administração, só pela internet, até as 18h de 6 de janeiro, com prova em 24 de janeiro; cargos, salários e taxas estão na matéria completa no Portal. E em São João do Sul, hoje é feriado municipal da Emancipação Político-Administrativa: repartições fechadas, com Saúde essencial, Conselho Tutelar e coleta de resíduos em plantão.",
 "MANCHETES DA MADRUGADA: a madrugada não trouxe ocorrência grave nova confirmada nos 17 municípios da cobertura. No Morro dos Conventos, em Araranguá, segue até 10 de janeiro o reforço dos Bombeiros com ambulância extra, das 8h às 20h. Em Balneário Arroio do Silva, a contagem é para terça-feira (29): solenidade dos 31 anos do município às 20h30 e show nacional do Ira! às 21h30, no Palco Central. E fica o cuidado do fim de semana: fogos com estampido são proibidos em Sombrio, em Balneário Gaivota e em toda Santa Catarina. As matérias completas estão no Portal LivreSom.",
 "HORÓSCOPO: as previsões deste sábado (26) para os 12 signos, com a taróloga Madame Astra, já estão no ar na página do horóscopo do Portal LivreSom, com áudio para ouvir e compartilhar no Status. Sem pregão no sábado: no último pregão, o de quarta-feira (23), o dólar fechou a 5 reais e 65 centavos, com a bolsa em alta de 0,63 por cento. O financeiro completo volta às 19h, aqui no Portal LivreSom.",
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: sábado, 26 de dezembro de 2026, pico do calor de manhã e temporal à tarde, com aviso laranja do INMET até as 23h59. Como o morador se protege: hidratação, sombra nos horários mais quentes, praia só de manhã, distância de árvores e de fiação caída e acompanhamento das atualizações do Portal LivreSom ao longo do dia. Bom sábado a todas as famílias da AMESC.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET, da Motiva Costeira, da Polícia Rodoviária Federal e das prefeituras de Balneário Gaivota, de Sombrio e de São João do Sul. Narração: repórter do Portal LivreSom.",
]
bd = {
 "slug": slug,
 "titulo": "Bom dia, AMESC: sábado (26) de pico do calor e temporal à tarde em Sombrio e Balneário Gaivota — 26/12",
 "subtitulo": "Defesa Civil SC prevê até 43°C no Litoral e frente fria com temporais do início da tarde; BR-101 Sul tem o dia de maior movimento do Natal, com 240 mil veículos previstos",
 "resumo": "Sábado (26) em Sombrio e Balneário Gaivota: pico do calor, aviso laranja do INMET, temporal à tarde, BR-101 no dia de maior movimento, horários de fim de ano, feriado em São João do Sul e horóscopo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-26", "hora": "06:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de sábado, 26 de dezembro de 2026, às 6h",
 "fonte_nome": "Defesa Civil de Santa Catarina, INMET, Motiva Costeira, Polícia Rodoviária Federal e prefeituras de Balneário Gaivota, de Sombrio e de São João do Sul",
 "fontes": [
  {"titulo": "Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 360/2026, 26/12/2026 às 5h", "slug_curto": "TEMPO2026-13"},
  {"titulo": "Motiva Costeira — feriado de Natal deve levar mais de 1 milhão de veículos ao trecho da BR-101 Sul", "slug_curto": "BR1012026-01"},
  {"titulo": "Prefeitura de Balneário Gaivota — horários de fim de ano da Prefeitura e da saúde, Decreto nº 098/2026", "slug_curto": "FIMDEANOGAIVOTA2026-01"},
 ],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Sombrio · 26/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(bd["audio"], bd["titulo"] + ". " + " ".join(corpo), VOZES["servico"])
dados.insert(1, bd)
print("topo:", [d["slug"] for d in dados[:4]])

# ---------- atualizações na mesma URL (itens 801 e 804) ----------
def atualizar(slug_u, bloco, validade, titulo_u, subtitulo_u, resumo_u, label_u,
              fonte_nome_u, fontes_u, audio_nome, voz, cards_u):
    art = next(d for d in dados if d["slug"] == slug_u)
    if not any(p.startswith("Atualização — 26/12/2026 hr06:00") for p in art["corpo"]):
        art["corpo"][0] = validade
        art["corpo"].insert(1, bloco)
    art["titulo"] = titulo_u; art["subtitulo"] = subtitulo_u; art["resumo"] = resumo_u
    art["label"] = label_u; art["fonte_nome"] = fonte_nome_u
    atuais = {f.get("slug_curto") for f in art.get("fontes") or []}
    art["fontes"] = [f for f in fontes_u if f["slug_curto"] not in atuais] + (art.get("fontes") or [])
    art["audio"] = audio_nome
    audio(audio_nome, titulo_u + ". " + validade + " " + bloco +
          " Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.", voz)
    pagina = gp.render_artigo(art, dados)
    ancora = "<p>Atualização — 26/12/2026 hr06:00"
    assert ancora in pagina, slug_u
    pagina = pagina.replace(ancora, cards_u + ancora, 1)
    travas(pagina, slug_u)
    (BASE / "noticias" / f"{slug_u}.html").write_text(pagina, encoding="utf-8")
    print("pagina atualizada", slug_u, len(pagina))
    return art

gaivota = atualizar(
 "balneario-gaivota-saude-horarios-especiais-fim-de-ano",
 ("Atualização — 26/12/2026 hr06:00: a Prefeitura de Balneário Gaivota confirmou os horários de fim de ano "
  "da Prefeitura e da saúde. Na segunda-feira (28), as Estratégias de Saúde da Família, as ESFs, o Tratamento "
  "Fora de Domicílio, o TFD, e as farmácias funcionam em horário normal. Na terça-feira (29), Dia do Município, "
  "é feriado municipal, sem expediente administrativo e sem atendimento das ESFs, do TFD e das farmácias; o "
  "Serviço de Horário Estendido, o SHE, atende das 8h às 17h. Na quarta-feira (30) e na quinta-feira (31), "
  "ponto facultativo nas repartições municipais, conforme o Decreto nº 099/2026; o SHE atende das 8h às 17h "
  "na quarta e das 6h às 14h na quinta. No dia 1º de janeiro de 2027, feriado da Confraternização Universal, "
  "não há expediente e o SHE fica fechado. O retorno ao expediente normal é na segunda-feira, 4 de janeiro de "
  "2027. Serviço — onde: Prefeitura, ESFs, TFD, farmácias e SHE de Balneário Gaivota; quando: de 28 de "
  "dezembro de 2026 a 4 de janeiro de 2027, nos horários acima; quanto custa: atendimento gratuito; como o "
  "morador acessa: presencialmente nos horários citados e, em emergência de saúde, pelo 192."),
 ("⏳ Validade deste aviso: horários de 28 de dezembro de 2026 a 1º de janeiro de 2027, com retorno do "
  "expediente normal da Prefeitura de Balneário Gaivota na segunda-feira, 4 de janeiro de 2027, segundo a "
  "Prefeitura e o Decreto nº 099/2026. Depois disso, confira a atualização mais recente."),
 "Balneário Gaivota: Prefeitura e saúde têm horários de fim de ano; feriado dia 29 e SHE atende dia 31 até as 14h",
 "Segunda (28) com ESFs, TFD e farmácias em horário normal; terça (29), Dia do Município, é feriado; quarta (30) e quinta (31) são ponto facultativo e o retorno normal é em 4 de janeiro",
 "Horários de fim de ano em Balneário Gaivota: 28/12 normal na saúde, 29/12 feriado do Dia do Município com SHE das 8h às 17h, 30 e 31/12 ponto facultativo e retorno em 04/01/2027",
 "Serviço · Balneário Gaivota · 14/12, 16:00 · atualizado 26/12, 06:00",
 "Prefeitura de Balneário Gaivota, comunicado de horários de fim de ano (Decreto nº 098/2026) e Decreto nº 099/2026",
 [{"titulo": "Prefeitura de Balneário Gaivota — horários de fim de ano da Prefeitura e da saúde, Decreto nº 098/2026",
   "slug_curto": "FIMDEANOGAIVOTA2026-01"}],
 "balneario-gaivota-saude-horarios-especiais-fim-de-ano-v6.mp3", VOZES["servico"],
 cards("🕐 Horários de fim de ano — Balneário Gaivota", [
  ("📅 Segunda (28): saúde normal", "ESFs, TFD e farmácias em horário normal"),
  ("🎂 Terça (29): Dia do Município", "Feriado municipal, sem expediente; SHE das 8h às 17h"),
  ("📅 Quarta (30) e quinta (31)", "Ponto facultativo; SHE quarta 8h–17h e quinta 6h–14h"),
  ("↩️ Retorno em 4 de janeiro", "Expediente normal volta na segunda-feira, 04/01/2027"),
 ]))

saojoao = atualizar(
 "sao-joao-do-sul-horario-especial-24-31-feriado-emancipacao",
 ("Atualização — 26/12/2026 hr06:00: hoje, sábado (26), é feriado municipal da Emancipação "
  "Político-Administrativa de São João do Sul, conforme o Decreto nº 132/2026. As repartições públicas "
  "municipais ficam fechadas neste sábado; os serviços essenciais de Saúde, o Conselho Tutelar e a coleta de "
  "resíduos sólidos funcionam em regime de plantão. Na quinta-feira (31), véspera de Ano Novo, o expediente "
  "nas repartições é das 8h às 12h, e no dia 1º de janeiro de 2027, feriado da Confraternização Universal, "
  "voltam a valer os plantões dos serviços essenciais. Serviço — onde: repartições municipais de São João do "
  "Sul; quando: feriado hoje, sábado (26), expediente das 8h às 12h na quinta-feira (31) e feriado em 1º de "
  "janeiro; como o morador acessa: serviços essenciais em plantão nos feriados e atendimento presencial nos "
  "horários de expediente."),
 ("⏳ Validade deste aviso: feriado de emancipação de São João do Sul neste sábado, 26/12/2026, expediente "
  "das 8h às 12h em 31/12/2026 e feriado em 01/01/2027, segundo o Decreto nº 132/2026. Depois disso, "
  "confira a atualização mais recente."),
 "São João do Sul: feriado de emancipação neste sábado (26); veja o que funciona em plantão",
 "Repartições municipais fechadas hoje pelo feriado da Emancipação Político-Administrativa; Saúde essencial, Conselho Tutelar e coleta de resíduos em plantão, segundo o Decreto nº 132/2026",
 "São João do Sul tem feriado de emancipação neste sábado (26), com repartições fechadas e serviços essenciais em plantão; dia 31 o expediente é das 8h às 12h",
 "Cidade · São João do Sul · 11/12, 18:00 · atualizado 26/12, 06:00",
 "Diário Oficial dos Municípios de Santa Catarina, Decreto nº 132/2026 de São João do Sul",
 [{"titulo": "Diário Oficial dos Municípios de Santa Catarina — Decreto nº 132/2026, feriado de emancipação de São João do Sul",
   "slug_curto": "SAOJOAO2026-01"}],
 "sao-joao-do-sul-horario-especial-24-31-feriado-emancipacao-v2.mp3", VOZES["servico"],
 cards("🎂 Feriado de emancipação — São João do Sul", [
  ("📅 Hoje, sábado (26)", "Feriado da Emancipação Político-Administrativa; repartições fechadas"),
  ("🏥 Plantão nos feriados", "Saúde essencial, Conselho Tutelar e coleta de resíduos"),
  ("🕐 Quinta (31): 8h às 12h", "Expediente reduzido na véspera de Ano Novo"),
  ("📅 1º de janeiro", "Feriado da Confraternização Universal, com plantões essenciais"),
 ]))

# ---------- página Bom Dia + sitemaps ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
pagina = gp.render_artigo(bd, dados)
ancora = "<p>TEMPO:"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("☀️ Bom dia, AMESC — sábado, 26/12/2026", [
 ("🌡️ Pico do calor hoje", "Até 40°C a 43°C em áreas do Litoral neste sábado, segundo a Defesa Civil SC"),
 ("⛈️ Temporal à tarde", "Frente fria com temporais do início da tarde; aviso laranja do INMET até as 23h59"),
 ("🛣️ BR-101 no pico do Natal", "240 mil veículos previstos hoje, das 7h às 19h, segundo a Motiva Costeira"),
 ("🎂 Feriado em São João do Sul", "Emancipação do município hoje; serviços essenciais em plantão"),
]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}.webp",
                        f"https://portal.livresom.com/images/{slug}-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-26</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-26T06:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(bd['titulo'])}</news:title>\n"
 f"      <news:keywords>{bd['cidade']}, {bd['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]
for art in (gaivota, saojoao):
    u_a = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    sm = re.sub(r"(<loc>" + re.escape(u_a) + r"</loc>\s*<lastmod>)[^<]+", r"\g<1>2026-12-26", sm)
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

# home-audio (rodapé já está 26/12 desde a edição das 05h; index.html não é tocado)
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art in (bd, gaivota, saojoao):
    mp3 = BASE / "audios" / art["audio"]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    ha[art["slug"]] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
    print("home-audio", art["slug"], ha[art["slug"]])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
