#!/usr/bin/env python3
"""Edição 06h quarta 23/12/2026 — Bom Dia AMESC + PNAB/Aldir Blanc (item 686,
parcial MinC corte 14/12 via mandato Luciane Carminatti + alerta MinC 21/12)
+ comércio de Araranguá (item 689, CDL oficial). Itens 687/688 guardados (cota)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong — demais/Serviço/Cultura
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", PADRAO],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert PADRAO in x.stdout, "voz diferente da oficial"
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
                  "&lt;style", "&lt;div", "&lt;h2", "/leitor-noticias.", "/portal-player-editorial."):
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
    salvar_webp(src, BASE / "images" / f"{slug}-20261223.webp")
    og = BASE / "images" / f"{slug}-20261223-og.jpg"
    if not og.exists():
        src.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("og", og.name, og.stat().st_size)

def capa_bom_dia():
    slug = "bom-dia-amesc-2026-12-23"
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
    center("QUARTA-FEIRA  •  23/12/2026  •  06:00", 692, ImageFont.truetype(FB, 44), (255, 205, 60))
    center("Alerta laranja de tempestade e onda de calor na AMESC", 748, ImageFont.truetype(FR, 34), (255, 255, 255))
    salvar_webp(im, webp)
    im.crop((0, 85, 1200, 715)).save(og, "JPEG", quality=84, optimize=True)
    print("capa bom dia", webp.stat().st_size, og.stat().st_size)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert dados[1]["slug"] == "sombrio-balneario-gaivota-alerta-laranja-inmet-tempestade-hoje-23-dezembro"
ordem_max = max(d.get("ordem", 0) for d in dados)
slugs = {d["slug"] for d in dados}
novos = []

# ---------- BOM DIA AMESC ----------
capa_bom_dia()
slug = "bom-dia-amesc-2026-12-23"; assert slug not in slugs
corpo = [
 "⏳ Validade deste serviço: quarta-feira, 23/12/2026. O aviso laranja de tempestade do INMET vale hoje até as 23h59, incluindo Sombrio e Balneário Gaivota. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta quarta-feira, 23 de dezembro de 2026, antevéspera de Natal, com prioridade para Sombrio e Balneário Gaivota.",
 "TEMPO: a quarta-feira é de alerta em Sombrio, Balneário Gaivota e em toda a AMESC. O INMET mantém aviso laranja, o nível de perigo, de tempestade válido para hoje, até as 23h59, com chuva de 30 a 60 milímetros por hora, ventos de 60 a 100 quilômetros por hora e possibilidade de granizo. Ao mesmo tempo, a Defesa Civil de Santa Catarina acompanha uma onda de calor que segue até sábado (26), com risco moderado a alto a partir de hoje e máximas entre 35 e 39 graus, podendo passar de 40 graus em pontos do Litoral na quinta (24) e na sexta-feira (25), dia de Natal. A orientação é redobrar os cuidados com hidratação, evitar exposição ao sol nos horários mais quentes e, durante o temporal, ficar longe de áreas alagadas, árvores e rede elétrica. Em emergência, ligue 199, da Defesa Civil, ou 193, dos Bombeiros. A matéria completa do alerta está no Portal LivreSom.",
 "BR-101: começa hoje o período de maior movimento do Natal no trecho Sul da BR-101. A concessionária Motiva Costeira projeta mais de 1 milhão de veículos entre hoje (23) e segunda-feira (28), e mais de 2,2 milhões entre hoje e 4 de janeiro. A Polícia Rodoviária Federal reforça a fiscalização na Operação Natal. Quem for viajar deve programar a saída fora dos horários de pico, revisar o veículo e redobrar a atenção com a chuva prevista para hoje.",
 "AGENDA E SERVIÇO — ARARANGUÁ: hoje é o último dia cheio do comércio de Araranguá antes do Natal, com lojas abertas até as 22h; na véspera, quinta-feira (24), o atendimento vai até as 17h, segundo a CDL do município. A campanha Natal Premiado sorteia no dia 30, às 16h, na sede da CDL, 15 scooters elétricas e 10 bicicletas elétricas, com cupom a cada 100 reais em compras nas lojas participantes. A matéria completa está no Portal LivreSom.",
 "MANCHETES DA MADRUGADA: em Sombrio, a prefeita Gislaine Cunha recebeu na noite de terça-feira (22) uma serenata do Grupo Açor Sul Catarinense e agradeceu a Dona Clair, em nome do grupo, e a Zan, gerente de Cultura, pela valorização das tradições do município. E Sombrio, São João do Sul e Santa Rosa do Sul atingiram a meta de 60% de execução da Política Nacional Aldir Blanc, segundo a parcial do Ministério da Cultura com corte em 14 de dezembro, enquanto Araranguá, Maracajá e Criciúma seguiam em 0% na mesma parcial, com aferição final no dia 30. As matérias completas estão no Portal LivreSom.",
 "FINANCEIRO: no fechamento de terça-feira (22), o Ibovespa caiu 0,83% e fechou aos 165.944 pontos, e o dólar comercial fechou praticamente estável, a R$ 5,6547. O financeiro completo volta às 19h, aqui no Portal LivreSom.",
 "HORÓSCOPO: as previsões desta quarta-feira (23) para os 12 signos, com a taróloga Madame Astra, já estão no ar na página do horóscopo do Portal LivreSom, com áudio para ouvir e compartilhar no Status.",
 "Serviço — onde: Sombrio, Balneário Gaivota e toda a AMESC. Quando: quarta-feira, 23 de dezembro de 2026, com tempestade e calor forte ao longo do dia. Como o morador se protege: hidratação, sombra nos horários mais quentes, distância de áreas alagadas e rede elétrica durante o temporal, e acompanhamento das atualizações do Portal LivreSom ao longo do dia.",
 "Por Maikon Cristian — Portal LivreSom, com informações do INMET, da Defesa Civil de Santa Catarina, da Motiva Costeira, da Polícia Rodoviária Federal e da CDL de Araranguá. Narração: repórter do Portal LivreSom.",
]
bd = {
 "slug": slug,
 "titulo": "Bom dia, AMESC: quarta de alerta laranja de tempestade e onda de calor em Sombrio e Balneário Gaivota — 23/12",
 "subtitulo": "INMET mantém aviso laranja até as 23h59 e Defesa Civil acompanha onda de calor até sábado; BR-101 entra no pico do Natal e comércio de Araranguá abre até as 22h hoje",
 "resumo": "Quarta-feira (23) em Sombrio e Balneário Gaivota: alerta laranja de tempestade, calor de 35°C a 39°C, pico de Natal na BR-101, agenda, manchetes da madrugada, financeiro e horóscopo",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-23", "hora": "06:00",
 "imagem": slug + ".webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de quarta-feira, 23 de dezembro de 2026, às 6h",
 "fonte_nome": "INMET, Defesa Civil de Santa Catarina, Motiva Costeira, PRF e CDL de Araranguá", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 3,
 "label": "Serviço · Sombrio · 23/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(bd["audio"], bd["titulo"] + ". " + " ".join(corpo))
novos.append((bd, cards("☀️ Bom dia, AMESC — quarta-feira, 23/12", [
 ("🟠 Alerta laranja do INMET", "Tempestade hoje até as 23h59 em Sombrio e Balneário Gaivota: chuva forte, ventos de 60 a 100 km/h e granizo"),
 ("🌡️ Onda de calor até sábado", "Máximas de 35°C a 39°C, podendo passar de 40°C em pontos do Litoral na quinta (24) e na sexta (25)"),
 ("🛣️ BR-101 no pico do Natal", "Mais de 1 milhão de veículos no trecho Sul entre hoje (23) e segunda (28), segundo a Motiva Costeira"),
 ("🛍️ Araranguá até as 22h", "Hoje é o último dia cheio do comércio antes do Natal; na véspera (24), até as 17h, segundo a CDL"),
]), "<p>TEMPO:", f"https://portal.livresom.com/images/{slug}.webp",
 f"https://portal.livresom.com/images/{slug}-og.jpg"))

# ---------- PNAB / ALDIR BLANC ----------
slug2 = "sombrio-sao-joao-santa-rosa-meta-aldir-blanc-pnab-ararangua-maracaja-zero"
assert slug2 not in slugs
capa_foto("instagram/capas-0600-20261223/media-generation-foto-jornal-stica-realista-hor-0-0b8dc383-ae94-4bad-81bf-e239143dffa7.webp", slug2)
corpo2 = [
 "Sombrio, São João do Sul e Santa Rosa do Sul estão entre os municípios catarinenses que alcançaram o índice mínimo de 60% de execução financeira da Política Nacional Aldir Blanc de Fomento à Cultura, a PNAB. O dado é da parcial do Painel de Dados do Ministério da Cultura com corte em 14 de dezembro de 2026, divulgada pelo mandato da deputada estadual Luciane Carminatti, presidente da Comissão de Educação e Cultura da Assembleia Legislativa.",
 "Na mesma parcial de 14 de dezembro, Araranguá e Maracajá seguiam com 0% de execução, assim como Criciúma, que precisava pagar R$ 897,4 mil para atingir a meta, com cota anual de R$ 1,45 milhão em risco. Passo de Torres aparecia com 15%. Os percentuais são da parcial de 14 de dezembro e podem ter mudado desde então, com pagamentos compensados nos dias seguintes.",
 "Segundo o levantamento, entre 27 de novembro e 14 de dezembro, 27 municípios de Santa Catarina alcançaram o patamar mínimo de 60%, e o estado passou de 192 para 219 prefeituras aptas, o equivalente a 74,2% dos municípios. Ao todo, R$ 38,76 milhões já haviam sido pagos aos fazedores de cultura catarinenses. Os 76 municípios que ainda não atingiram a meta colocam em risco cerca de R$ 22,04 milhões da segunda parcela do Ciclo 2 no estado.",
 "O prazo final da aferição municipal é 30 de dezembro de 2026: quem não atingir os 60% de execução pode perder a segunda parcela do Ciclo 2. Pela Portaria do Ministério da Cultura, só contam os pagamentos efetivamente compensados na conta específica da PNAB — empenho e saldo em aplicação não entram no cálculo. Nesta segunda-feira (21), o Ministério da Cultura também alertou os municípios sobre pendências na prestação de informações do Ciclo 1: quem não apresentar o Relatório de Gestão ou não responder às notificações pode ficar impedido de receber a próxima parcela.",
 "Serviço — onde: Sombrio, São João do Sul, Santa Rosa do Sul, Araranguá, Maracajá, Passo de Torres e Criciúma. Quando: parcial com corte em 14 de dezembro de 2026 e aferição final em 30 de dezembro de 2026. Quanto: meta mínima de 60% de execução; em Criciúma, R$ 897,4 mil a pagar e cota de R$ 1,45 milhão em risco na parcial. Como o morador acompanha: pelos editais municipais de cultura de cada prefeitura e pelo Painel de Dados da PNAB, do Ministério da Cultura. O Portal LivreSom atualiza esta matéria com o desfecho da aferição de 30 de dezembro.",
 "Por Maikon Cristian — Portal LivreSom, com informações do mandato da deputada estadual Luciane Carminatti, com base no Painel de Dados do Ministério da Cultura, e do Ministério da Cultura. Narração: repórter do Portal LivreSom.",
]
pnab = {
 "slug": slug2,
 "titulo": "Sombrio, São João do Sul e Santa Rosa do Sul atingem meta da Aldir Blanc; Araranguá e Maracajá seguiam em 0% na parcial de 14/12",
 "subtitulo": "Parcial do Painel de Dados do Ministério da Cultura com corte em 14 de dezembro coloca as três cidades da AMESC entre as 27 de SC que alcançaram 60% de execução da PNAB; aferição final é dia 30",
 "resumo": "Sombrio, São João do Sul e Santa Rosa do Sul atingiram 60% de execução da PNAB na parcial de 14/12; Araranguá, Maracajá e Criciúma estavam em 0% e Passo de Torres, em 15%",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "cidades_keys": ["sombrio", "sao-joao-do-sul", "santa-rosa-do-sul", "ararangua", "maracaja", "passo-de-torres", "criciuma"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "data": "2026-12-23", "hora": "06:00",
 "imagem": slug2 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Apresentação de cultura popular em praça de cidade do sul do Brasil. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Grupo de cultura popular com trajes folclóricos coloridos se apresentando em praça ao entardecer, com violão, acordeão e público assistindo",
 "fonte_nome": "Mandato da deputada estadual Luciane Carminatti, com base no Painel de Dados do Ministério da Cultura (corte de 14/12/2026), e Ministério da Cultura (21/12/2026)",
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 2,
 "label": "Cultura · Sombrio · 23/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug2 + ".mp3", "corpo": corpo2,
}
audio(pnab["audio"], pnab["titulo"] + ". " + " ".join(corpo2))
novos.append((pnab, cards("🎭 Aldir Blanc na AMESC — parcial de 14/12", [
 ("✅ Meta atingida (60%)", "Sombrio, São João do Sul e Santa Rosa do Sul, entre as 27 cidades de SC que alcançaram o mínimo"),
 ("⚠️ Em 0% na parcial", "Araranguá, Maracajá e Criciúma seguiam sem execução registrada em 14/12; Passo de Torres, com 15%"),
 ("🗓️ Aferição dia 30/12", "Quem não atingir 60% até 30 de dezembro pode perder a segunda parcela do Ciclo 2 da PNAB"),
 ("💰 Criciúma em risco", "R$ 897,4 mil a pagar para atingir a meta e cota anual de R$ 1,45 milhão em risco na parcial"),
]), "<p>Sombrio, São João do Sul e Santa Rosa do Sul estão",
 f"https://portal.livresom.com/images/{slug2}-20261223.webp",
 f"https://portal.livresom.com/images/{slug2}-20261223-og.jpg"))

# ---------- ARARANGUÁ COMÉRCIO ----------
slug3 = "ararangua-comercio-ate-22h-hoje-vespera-natal-ate-17h-sorteio-natal-premiado-30-dezembro"
assert slug3 not in slugs
capa_foto("instagram/capas-0600-20261223/media-generation-foto-jornal-stica-realista-hor-0-1d58081f-5f32-4ba1-a9f5-52c13e789c48.webp", slug3)
corpo3 = [
 "⏳ Validade deste serviço: comércio de Araranguá até as 22h nesta quarta-feira, 23/12/2026, e até as 17h na véspera de Natal, quinta-feira, 24/12/2026; sorteio do Natal Premiado em 30/12/2026, às 16h. Depois dessas datas, confira a atualização mais recente.",
 "Quem deixou as compras de Natal para a última hora em Araranguá tem horário ampliado: o comércio atende até as 22h de 21 a 23 de dezembro — hoje, quarta-feira (23), é o último dia cheio — e até as 17h na véspera, quinta-feira (24), segundo a Câmara de Dirigentes Lojistas, a CDL do município.",
 "Além do horário, segue a campanha Natal Premiado CDL Araranguá. A cada R$ 100 em compras nas lojas participantes, o consumidor recebe um cupom para concorrer, limitado a três cupons por compra, com participação até 29 de dezembro. O sorteio será no dia 30 de dezembro, às 16h, na sede da CDL, com transmissão ao vivo pelo Instagram da entidade.",
 "São 15 scooters elétricas e 10 bicicletas elétricas para os consumidores. Os vendedores vinculados aos cupons contemplados recebem vale-compras de R$ 300 cada, e os lojistas participantes concorrem a um prêmio de R$ 15 mil. A campanha é uma realização da CDL de Araranguá, com apoio do Abimar Supermercados, do Sicredi e do Center Shopping Araranguá.",
 "Serviço — onde: comércio de Araranguá e sede da CDL, no sorteio. Quando: hoje (23) até as 22h, véspera (24) até as 17h, participação na campanha até 29 de dezembro e sorteio em 30 de dezembro, às 16h. Quanto: um cupom a cada R$ 100 em compras, limitado a três por compra. Como o morador participa: comprando nas lojas participantes identificadas com o material oficial da campanha. O Portal LivreSom atualiza esta matéria com o desfecho do sorteio de 30 de dezembro.",
 "Por Maikon Cristian — Portal LivreSom, com informações da CDL de Araranguá. Narração: repórter do Portal LivreSom.",
]
ara = {
 "slug": slug3,
 "titulo": "Comércio de Araranguá abre até as 22h hoje (23) e até as 17h na véspera de Natal; sorteio do Natal Premiado é dia 30",
 "subtitulo": "CDL confirma horário ampliado de 21 a 23 de dezembro; campanha sorteia 15 scooters e 10 bicicletas elétricas, com cupom a cada R$ 100 em compras até 29/12",
 "resumo": "Comércio de Araranguá atende até as 22h nesta quarta (23) e até as 17h na véspera (24); Natal Premiado da CDL sorteia 25 prêmios elétricos em 30/12, às 16h",
 "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-23", "hora": "06:00",
 "imagem": slug3 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Rua comercial iluminada para o Natal, com scooter e bicicleta elétricas em vitrine. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Rua comercial à noite perto do Natal, com lojas abertas, vitrines iluminadas, enfeites natalinos, consumidores com sacolas e scooter e bicicleta elétricas em exposição",
 "fonte_nome": "CDL de Araranguá", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Araranguá · 23/12, 06:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug3 + ".mp3", "corpo": corpo3,
}
audio(ara["audio"], ara["titulo"] + ". " + " ".join(corpo3))
novos.append((ara, cards("🛍️ Comércio de Araranguá — Natal", [
 ("🕙 Hoje (23) até as 22h", "Último dia cheio do horário ampliado de 21 a 23 de dezembro, segundo a CDL"),
 ("🎄 Véspera (24) até as 17h", "Na quinta-feira, véspera de Natal, o comércio atende até as 17h"),
 ("🎟️ Cupom a cada R$ 100", "Natal Premiado: um cupom a cada R$ 100 em compras, até três por compra, participação até 29/12"),
 ("🛵 Sorteio dia 30, às 16h", "15 scooters e 10 bicicletas elétricas na sede da CDL, com transmissão ao vivo no Instagram"),
]), "<p>Quem deixou as compras de Natal",
 f"https://portal.livresom.com/images/{slug3}-20261223.webp",
 f"https://portal.livresom.com/images/{slug3}-20261223-og.jpg"))

# inserir depois da Alpha + urgente: Bom Dia, PNAB, Araranguá
for art, *_ in reversed(novos):
    dados.insert(2, art)
# ordem de inserção reversa garante bd, pnab, ara nas posições 2,3,4? conferir:
print("topo:", [d["slug"] for d in dados[:6]])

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
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-23T06:00:00-03:00</news:publication_date>\n"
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
    if loc in vistos or dt < limite or dt > agora + timedelta(minutes=5):
        removidos.append(loc); continue
    vistos.add(loc); manter.append(b)
cab = sn[:sn.find("  <url>")]
(BASE / "sitemap-news.xml").write_text(cab + "".join(manter[:1000]) + "</urlset>\n", encoding="utf-8")
print("sitemap-news manter", len(manter), "removidos", removidos)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:6]])
