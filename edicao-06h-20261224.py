#!/usr/bin/env python3
"""Edição 06h quinta 24/12/2026 — Bom Dia AMESC + telemedicina Araranguá
(item 734) + atualização matéria do tempo (item 735, boletim Defesa Civil
SC nº 358/2026 das 5h). Itens 736 (silo, apurar) e 737 (Criciúma, cota)
não publicam nesta edição."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZES = {"servico": "avocado_v2:vdc_5723_pt_br_2324b424",   # Stalwart Gong
         "saude": "avocado_v2:qvd_03311",                    # Peculiar Root
         "clima": "avocado_v2:vdc_5723"}                     # Solemn Pillar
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
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.",
                  "/portal-player-editorial."):
        assert marca not in pagina, (slug, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, slug
    assert "/portal-leitor-compacto.js?v=4" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

def salvar_webp(im, destino, teto=120000):
    if destino.exists():
        print("capa existe", destino.name); return
    for q in (80, 74, 68, 62, 56, 50, 44):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= teto: break
    print(destino.name, destino.stat().st_size, im.size)

def capa_foto(src_rel, slug):
    src = ImageOps.exif_transpose(Image.open(BASE / src_rel)).convert("RGB").resize((1200, 675))
    salvar_webp(src, BASE / "images" / f"{slug}-20261224.webp")
    og = BASE / "images" / f"{slug}-20261224-og.jpg"
    if not og.exists():
        src.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("og", og.name, og.stat().st_size)

def capa_bom_dia():
    slug = "bom-dia-amesc-2026-12-24"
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
    center("QUINTA-FEIRA  •  24/12/2026  •  06:00", 692, ImageFont.truetype(FB, 44), (255, 205, 60))
    center("Véspera de Natal de calor forte na AMESC", 748, ImageFont.truetype(FR, 34), (255, 255, 255))
    salvar_webp(im, webp)
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("capa bom dia", webp.stat().st_size, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
novos = []

# ---------- BOM DIA AMESC ----------
capa_bom_dia()
slug = "bom-dia-amesc-2026-12-24"; assert slug not in slugs
corpo = [
 "⏳ Validade deste serviço: quinta-feira, 24/12/2026, véspera de Natal. A previsão da Defesa Civil de Santa Catarina nº 358/2026, das 5h de hoje, vale para hoje e os próximos dias; o aviso laranja de tempestade do INMET para sábado (26) vale das 0h às 23h59 daquele dia. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta quinta-feira, 24 de dezembro de 2026, véspera de Natal, com prioridade para Sombrio e Balneário Gaivota.",
 "TEMPO: a véspera de Natal é de calor forte em Sombrio, Balneário Gaivota e em toda a AMESC. Segundo a Defesa Civil de Santa Catarina, na previsão nº 358/2026 divulgada hoje às 5h, o dia começa abafado, com mínimas perto de 27 graus, e as máximas ficam entre 36 e 39 graus à tarde, podendo atingir ou passar de 40 graus em pontos do Litoral, com risco moderado a muito alto para ocorrências associadas ao calor. Temporais bastante isolados são possíveis à tarde, com raios, rajadas de vento e chuva pontualmente intensa, sem previsão de chuva generalizada para a noite da ceia neste boletim. No Natal, sexta-feira (25), o tempo segue firme e abafado de manhã, com máximas de 36 a 39 graus e temporais isolados à tarde; no sábado (26), uma frente fria deixa o tempo instável em toda Santa Catarina, e o INMET mantém aviso laranja de tempestade para o sábado, incluindo Sombrio e Balneário Gaivota. A orientação é beber água com frequência, evitar o sol forte no pico do calor e cuidar de idosos, crianças e pessoas com doenças crônicas. Em emergência, ligue 199, da Defesa Civil, ou 193, dos Bombeiros. A matéria completa do tempo está atualizada no Portal LivreSom.",
 "BR-101: a Polícia Rodoviária Federal começou à meia-noite de hoje a Operação Natal 2026 nas rodovias federais de Santa Catarina, até domingo (27), com mais de 1 milhão de veículos esperados no trecho Sul da BR-101. Hoje, das 16h às 22h, vale a restrição de tráfego para cargas superdimensionadas; a restrição volta na sexta-feira (25), das 6h às 12h, e no domingo (27), das 16h às 22h. Quem for viajar para a ceia deve programar a saída fora dos horários de pico, revisar o veículo e redobrar a atenção com o calor e com os temporais isolados previstos para a tarde.",
 "AGENDA E SERVIÇO — Sombrio e Balneário Gaivota: em Sombrio, a Prefeitura decretou ponto facultativo hoje (24), dia 30 e dia 31 de dezembro nas repartições públicas, com expediente interno das 7h às 13h na Administração, Planejamento e Finanças e serviços essenciais por escala. Em Balneário Gaivota, o atendimento de saúde desta manhã vai das 7h30 às 11h30 nas unidades, e o SHE atende das 6h às 14h, conforme os horários especiais de fim de ano já publicados no Portal LivreSom. Em Araranguá, as unidades de saúde ficam fechadas hoje (24), amanhã (25), dia 30 e dia 31, e a telemedicina segue disponível para atendimentos e receitas pelo endereço prefeituradeararangua.ailine.com.br. E a Ponte Pênsil de pedestres entre Torres e Passo de Torres fecha hoje às 21h e reabre amanhã, dia de Natal, às 7h, com travessia alternativa pela ponte de concreto.",
 "MANCHETES DA MADRUGADA: o Portal LivreSom reforça o alerta publicado na noite de quarta-feira (23): antes de ligar o carro, verifique se há criança perto das rodas, cuidado redobrado neste período de festas e visitas. Em São João do Sul, a Prefeitura reconheceu por decreto a crise econômica da bananicultura por 180 dias, sem suspender dívidas nem criar benefício automático. As matérias completas estão no Portal LivreSom.",
 "HORÓSCOPO: as previsões desta quinta-feira (24), véspera de Natal, para os 12 signos, com a taróloga Madame Astra, já estão no ar na página do horóscopo do Portal LivreSom, com áudio para ouvir e compartilhar no Status. O financeiro completo volta às 19h, aqui no Portal LivreSom.",
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: quinta-feira, 24 de dezembro de 2026, com calor forte e temporais isolados à tarde. Como o morador se protege: hidratação, sombra nos horários mais quentes, atenção redobrada na BR-101 e acompanhamento das atualizações do Portal LivreSom ao longo do dia. Feliz Natal a todas as famílias da AMESC.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET, da Polícia Rodoviária Federal e das prefeituras de Sombrio, Balneário Gaivota e Araranguá. Narração: repórter do Portal LivreSom.",
]
bd = {
 "slug": slug,
 "titulo": "Bom dia, AMESC: véspera de Natal de calor que pode passar de 40°C em Sombrio e Balneário Gaivota — 24/12",
 "subtitulo": "Defesa Civil SC prevê máximas de 36°C a 39°C e temporal isolado à tarde; PRF restringe cargas na BR-101 hoje das 16h às 22h e Ponte Pênsil fecha às 21h",
 "resumo": "Quinta-feira (24), véspera de Natal, em Sombrio e Balneário Gaivota: calor de 36°C a 39°C podendo passar de 40°C, Operação Natal na BR-101, agenda, manchetes da madrugada e horóscopo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-24", "hora": "06:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de quinta-feira, 24 de dezembro de 2026, às 6h",
 "fonte_nome": "Defesa Civil de Santa Catarina, INMET, Polícia Rodoviária Federal e prefeituras de Sombrio, Balneário Gaivota e Araranguá",
 "fontes": [{"titulo": "Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 358/2026, 24/12/2026", "slug_curto": "TEMPO2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 2,
 "label": "Serviço · Sombrio · 24/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(bd["audio"], bd["titulo"] + ". " + " ".join(corpo), VOZES["servico"])
novos.append((bd, cards("☀️ Bom dia, AMESC — quinta-feira, 24/12", [
 ("🌡️ Calor pode passar de 40°C", "Máximas de 36°C a 39°C hoje em Sombrio e Balneário Gaivota, segundo a Defesa Civil SC"),
 ("⛈️ Temporal isolado à tarde", "Raios, rajadas e chuva pontual são possíveis; sem chuva generalizada prevista para a ceia"),
 ("🛣️ BR-101 na Operação Natal", "Restrição a cargas superdimensionadas hoje, das 16h às 22h, segundo a PRF"),
 ("🌉 Ponte Pênsil fecha às 21h", "Travessia entre Torres e Passo de Torres fecha hoje às 21h e reabre dia 25, às 7h"),
]), "<p>TEMPO:", f"https://portal.livresom.com/images/{slug}.webp",
 f"https://portal.livresom.com/images/{slug}-og.jpg"))

# ---------- ARARANGUÁ TELEMEDICINA (item 734) ----------
slug2 = "ararangua-telemedicina-unidades-saude-fechadas-24-25-30-31-dezembro"
assert slug2 not in slugs
capa_foto("instagram/capas-0600-20261224/media-generation-foto-jornal-stica-realista-16-0-c8a5aff4-c1db-4d4a-96b9-51a73241ae37.webp", slug2)
corpo2 = [
 "⏳ Validade deste serviço: unidades de saúde de Araranguá fechadas nos dias 24, 25, 30 e 31 de dezembro de 2026, com telemedicina disponível nesse período. Depois dessas datas, confira a atualização mais recente.",
 "Quem precisar de atendimento de saúde em Araranguá neste fim de ano não fica sem assistência: as unidades de saúde do município ficam fechadas nos dias 24, 25, 30 e 31 de dezembro, mas o serviço de telemedicina continua disponível para atendimentos e emissão de receitas, segundo a Prefeitura de Araranguá, em divulgação desta quarta-feira (23).",
 "O acesso é pelo endereço prefeituradeararangua.ailine.com.br, onde o morador faz o atendimento à distância. A Prefeitura não informou, na divulgação, os horários de funcionamento da telemedicina nem a orientação para casos de urgência — em situação de emergência, o caminho segue sendo o atendimento de urgência e os telefones 192, do Samu, e 193, dos Bombeiros.",
 "A telemedicina já faz parte da rotina da saúde municipal: entre 1º de novembro e 21 de dezembro de 2026, foram 922 consultas realizadas, 360 receitas emitidas, 308 consultas com suporte do Help Desk e 108 encaminhamentos para atendimento presencial, segundo os números divulgados pela Prefeitura.",
 "Serviço — onde: telemedicina municipal de Araranguá, pelo endereço prefeituradeararangua.ailine.com.br. Quando: durante o fechamento das unidades de saúde, nos dias 24, 25, 30 e 31 de dezembro de 2026. Como o morador acessa: pela internet, no endereço acima, para atendimentos e receitas. O Portal LivreSom atualiza esta matéria se a Prefeitura divulgar os horários do serviço.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Araranguá. Narração: repórter do Portal LivreSom.",
]
ara = {
 "slug": slug2,
 "titulo": "Araranguá mantém telemedicina com unidades de saúde fechadas nos dias 24, 25, 30 e 31 de dezembro; veja como acessar",
 "subtitulo": "Atendimentos e receitas seguem pelo endereço prefeituradeararangua.ailine.com.br; serviço fez 922 consultas entre 1º de novembro e 21 de dezembro, segundo a Prefeitura",
 "resumo": "Unidades de saúde de Araranguá fecham nos dias 24, 25, 30 e 31/12 e a telemedicina segue para atendimentos e receitas em prefeituradeararangua.ailine.com.br",
 "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua"],
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-24", "hora": "06:00",
 "imagem": slug2 + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Paciente em videochamada de telemedicina em casa. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Homem sentado à mesa de casa em videochamada pelo celular com médica de jaleco branco na tela, caderno e remédio sobre a mesa",
 "fonte_nome": "Prefeitura de Araranguá, divulgação de 23/12/2026",
 "fontes": [{"titulo": "Prefeitura de Araranguá — telemedicina durante o fechamento das unidades de saúde, 23/12/2026", "slug_curto": "SAUDEARARANGUA2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Saúde · Araranguá · 24/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug2 + ".mp3", "corpo": corpo2,
}
audio(ara["audio"], ara["titulo"] + ". " + " ".join(corpo2), VOZES["saude"])
novos.append((ara, cards("🩺 Telemedicina em Araranguá — fim de ano", [
 ("🏥 Unidades fechadas", "Dias 24, 25, 30 e 31 de dezembro, segundo a Prefeitura de Araranguá"),
 ("📱 Atendimento à distância", "Telemedicina para atendimentos e receitas em prefeituradeararangua.ailine.com.br"),
 ("📊 922 consultas", "Entre 1º de novembro e 21 de dezembro, com 360 receitas emitidas"),
 ("🚑 Urgência", "Em emergência, Samu 192 e Bombeiros 193"),
]), "<p>Quem precisar de atendimento",
 f"https://portal.livresom.com/images/{slug2}-20261224.webp",
 f"https://portal.livresom.com/images/{slug2}-20261224-og.jpg"))

# inserir depois da Alpha: Bom Dia, Araranguá
for art, *_ in reversed(novos):
    dados.insert(1, art)
print("topo:", [d["slug"] for d in dados[:5]])

# ---------- TEMPO: atualização mesma URL (item 735) ----------
tempo = next(d for d in dados if d["slug"] == "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus")
bloco = ("Atualização — 24/12/2026 hr06:00: a Defesa Civil de Santa Catarina divulgou nesta quinta-feira (24), "
 "véspera de Natal, às 5h, a previsão para os próximos 5 dias nº 358/2026, da meteorologista Jéssica Silva. "
 "O dia começa abafado em Sombrio, Balneário Gaivota e em todo o Litoral, com mínimas perto de 27°C, e as "
 "máximas ficam entre 36°C e 39°C à tarde, podendo atingir ou passar de 40°C em pontos do Litoral, com risco "
 "moderado a muito alto para ocorrências associadas ao calor. Temporais bastante isolados são possíveis à tarde "
 "na metade leste do estado, com raios, rajadas de vento e chuva pontualmente intensa, em risco baixo a moderado "
 "— sem previsão de chuva generalizada para a noite da ceia neste boletim. No Natal, sexta-feira (25), o tempo "
 "segue firme e abafado de manhã, com máximas de 36°C a 39°C, podendo passar de 40°C no Litoral, e temporais "
 "isolados à tarde. No sábado (26), uma frente fria deixa o tempo instável em toda Santa Catarina, com temporais "
 "em todas as regiões e máximas ainda de 36°C a 39°C; o INMET mantém o aviso laranja de tempestade para o sábado, "
 "das 0h às 23h59, incluindo Sombrio e Balneário Gaivota. Domingo (27) e segunda-feira (28) seguem instáveis, "
 "com as máximas caindo para 25°C a 27°C dos Planaltos ao Litoral. Pelo modelo do MET Norway, atualizado nesta "
 "madrugada, Sombrio e Balneário Gaivota têm hoje céu parcialmente nublado, mínima de 25°C e máxima de 33°C, com "
 "chuva a partir das 15h até cerca das 23h, em torno de 3 milímetros; na sexta (25), mínima de 25°C e máxima de "
 "32°C, sem chuva significativa. A orientação segue a mesma: água com frequência, evitar o sol forte no pico do "
 "calor, roupas leves e atenção redobrada com idosos, crianças e pessoas com doenças crônicas. Em emergência, "
 "ligue 199, da Defesa Civil, ou 193, dos Bombeiros.")
if not any(p.startswith("Atualização — 24/12/2026") for p in tempo["corpo"]):
    tempo["corpo"][0] = ("⏳ Validade deste alerta: calor forte nesta quinta (24) e no Natal (25), com máximas de "
     "36°C a 39°C podendo passar de 40°C no Litoral, segundo a Defesa Civil de Santa Catarina (previsão nº "
     "358/2026, de 24/12 às 5h); frente fria e tempo instável no sábado (26), com aviso laranja (perigo) de "
     "tempestade do INMET no sábado, das 0h às 23h59, incluindo Sombrio e Balneário Gaivota. Depois disso, "
     "considere encerrado e confira a atualização mais recente.")
    tempo["corpo"].insert(1, bloco)
    tempo["titulo"] = "Véspera de Natal em Sombrio e Balneário Gaivota: calor pode passar de 40°C e temporal isolado é possível à tarde"
    tempo["subtitulo"] = "Defesa Civil SC prevê máximas de 36°C a 39°C hoje e no Natal, temporais isolados à tarde e frente fria no sábado (26), com aviso laranja do INMET"
    tempo["resumo"] = "Defesa Civil SC, previsão nº 358/2026 das 5h de 24/12: véspera de Natal abafada, máximas de 36°C a 39°C podendo passar de 40°C no Litoral, temporal isolado à tarde e frente fria no sábado"
    tempo["fonte_nome"] = "Defesa Civil de Santa Catarina, previsão nº 358/2026 de 24/12/2026 às 5h; INMET, aviso laranja de tempestade de sábado (26); MET Norway"
    tempo["label"] = "Clima · Sombrio e Balneário Gaivota · 24/12, 06:00"
    tempo["fontes"] = tempo.get("fontes", []) + [
        {"titulo": "Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 358/2026, 24/12/2026",
         "slug_curto": "TEMPO2026-01"}]
    tempo["audio"] = tempo["slug"] + "-v21.mp3"
    audio(tempo["audio"], tempo["titulo"] + ". " + tempo["corpo"][0] + " " + bloco +
          " Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET e do MET Norway. Narração: repórter do Portal LivreSom.",
          VOZES["clima"])
print("tempo atualizado, audio", tempo["audio"])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art, t_cards, ancora, img_url, og_url in novos:
    pagina = gp.render_artigo(art, dados)
    assert ancora in pagina, art["slug"]
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(img_url, og_url)
    travas(pagina, art["slug"])
    (BASE / "noticias" / f"{art['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art["slug"], len(pagina))
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-24T06:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn:
        sn = sn[:idx] + entrada + sn[idx:]

# página do tempo regenerada na mesma URL (cards existentes preservados via corpo)
pagina_t = gp.render_artigo(tempo, dados)
travas(pagina_t, tempo["slug"])
(BASE / "noticias" / f"{tempo['slug']}.html").write_text(pagina_t, encoding="utf-8")
print("pagina tempo", len(pagina_t))
u_t = f"https://portal.livresom.com/noticias/{tempo['slug']}.html"
sm = re.sub(r"(<loc>" + re.escape(u_t) + r"</loc>\s*<lastmod>)[^<]+", r"\g<1>2026-12-24", sm)

limite = agora - timedelta(hours=48)
blocos = re.findall(r"  <url>.*?\n  </url>\n", sn, re.S)
vistos, manter, removidos = set(), [], []
for b in blocos:
    loc = re.search(r"<loc>([^<]+)</loc>", b).group(1)
    dt = datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>", b).group(1))
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=5):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", len(removidos))
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
