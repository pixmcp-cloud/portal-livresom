#!/usr/bin/env python3
"""Edição 10h quinta 24/12/2026 — coleta das 09:21, itens 744-746 e 748:
nova matéria dos fogos com estampido (746, lei estadual conferida na Alesc);
atualizações nas mesmas URLs: cinema de Sombrio fechado hoje (744), aviso
amarelo do INMET no Natal (745) e desfecho Energia do Natal CERSUL (748).
Item 741 (pórtico de Timbé) já publicado às 09:23; 747 segue apurar."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"      # Stalwart Gong (demais)
VOZ_CLIMA = "avocado_v2:vdc_5723"               # Solemn Pillar
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz=VOZ, siglas=()):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    tts = texto.replace("Maikon", "Máikon")
    for nome_ent, sigla in siglas:
        tts = tts.replace(sigla, nome_ent + ", " + " ".join(sigla), 1)
        tts = tts.replace(sigla, " ".join(sigla))
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=tts, capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, x.stdout[:300]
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

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
por_slug = {d["slug"]: d for d in dados}
paginas = {}  # slug -> (html_cards, ancora, img_url, og_url) opcional

# ---------- NOVA: FOGOS COM ESTAMPIDO (item 746) ----------
slug = "fogos-estampido-proibidos-sombrio-gaivota-sc-natal-reveillon-lei-19764"
assert slug not in por_slug
capa_foto("instagram/capas-1000-20261224/media-generation-foto-jornal-stica-realista-16-0-0a8a3a3c-4ba1-4889-945c-cf82b54d700e.webp", slug)
corpo = [
 "⏳ Validade deste serviço: proibição em vigor desde 19 de março de 2026, valendo para o Natal e o Réveillon em todo o território de Santa Catarina, incluindo Sombrio, Balneário Gaivota e os demais municípios da AMESC (Lei Estadual nº 19.764/2026).",
 "Quem for comemorar o Natal e o Réveillon em Sombrio, Balneário Gaivota e em toda a AMESC precisa ficar atento: em Santa Catarina é proibida a venda, a queima e a soltura de fogos de artifício de estampido, aqueles com efeito de tiro, que fazem o barulho forte. A proibição está na Lei Estadual nº 19.764, de 19 de março de 2026, e vale para todo o território catarinense, incluindo os 17 municípios da cobertura do Portal LivreSom.",
 "Ficam fora da proibição os fogos de vista, que produzem efeitos visuais sem estampido — o show de luzes coloridas continua permitido —, e os dispositivos de uso policial e de segurança. Ou seja: para a virada do ano, a escolha certa é o fogo visual, sem o estouro.",
 "Quem descumprir a lei pode ter os produtos apreendidos e ainda pagar multa proporcional à quantidade de fogos utilizados, aplicada em dobro em caso de reincidência em menos de 180 dias. Os valores arrecadados vão para o Fundo Estadual de Saúde e para o Fundo Especial de Proteção do Meio Ambiente de Santa Catarina, e a fiscalização fica a cargo dos órgãos competentes da administração pública estadual.",
 "A regra protege quem mais sofre com o barulho dos estouros: pessoas com transtorno do espectro autista, idosos, crianças, pessoas acamadas e animais, que costumam entrar em pânico com os fogos de estampido nas festas de fim de ano.",
 "Serviço — onde: todo o território de Santa Catarina, incluindo Sombrio, Balneário Gaivota e os demais municípios da AMESC. Quando: lei em vigor desde 19 de março de 2026, valendo para o Natal e o Réveillon. Quanto: multa proporcional à quantidade de fogos, em dobro na reincidência em menos de 180 dias, além da apreensão dos produtos. Como o morador cumpre: não comprar, vender nem soltar fogos com efeito de tiro; usar apenas fogos visuais, sem estampido.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Lei Estadual nº 19.764/2026, texto oficial da Assembleia Legislativa de Santa Catarina. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": slug,
 "titulo": "Fogos com estampido são proibidos em Sombrio, Gaivota e em toda SC neste Natal e Réveillon; veja a lei",
 "subtitulo": "Lei Estadual nº 19.764/2026 proíbe venda, queima e soltura de fogos com efeito de tiro; fogos só visuais continuam permitidos e descumprimento gera apreensão e multa em dobro na reincidência",
 "resumo": "Fogos de estampido proibidos em Sombrio, Balneário Gaivota e toda SC no Natal e Réveillon pela Lei 19.764/2026; só fogos visuais, sem barulho, estão permitidos",
 "cidade": "Região", "cidade_key": "regiao",
 "cidades_keys": ["sombrio", "gaivota", "ararangua", "arroio-do-silva", "criciuma", "ermo",
                  "jacinto-machado", "maracaja", "meleiro", "morro-grande", "passo-de-torres",
                  "praia-grande", "santa-rosa-do-sul", "sao-joao-do-sul", "timbe-do-sul",
                  "torres", "turvo"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-24", "hora": "10:00",
 "imagem": slug + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Fogos visuais coloridos sobre a praia à noite. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Famílias na areia da praia à noite assistindo a fogos de artifício coloridos sobre o mar, com luzes refletidas na água",
 "fonte_nome": "Lei Estadual nº 19.764/2026, texto oficial da Assembleia Legislativa de Santa Catarina",
 "fontes": [{"titulo": "Lei Estadual nº 19.764/2026 — proibição de fogos de estampido em SC (Alesc)",
             "slug_curto": "FOGOS2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Serviço · Região · 24/12, 10:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(art["audio"], art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
por_slug[slug] = art
paginas[slug] = (cards("🎆 Fogos no Natal e no Réveillon — o que pode e o que não pode", [
 ("🚫 Proibido: fogos com estampido", "Venda, queima e soltura de fogos com efeito de tiro são proibidas em toda SC, incluindo Sombrio e Balneário Gaivota (Lei 19.764/2026)"),
 ("✅ Permitido: fogos de vista", "Fogos que produzem só efeitos visuais, sem estampido, continuam liberados para o show de luzes"),
 ("💸 Multa e apreensão", "Descumprimento gera apreensão dos produtos e multa proporcional à quantidade, em dobro na reincidência em menos de 180 dias"),
 ("❤️ Proteção", "A regra protege pessoas com TEA, idosos, crianças, pessoas acamadas e animais do barulho dos estouros"),
]), "<p>Quem for comemorar",
 f"https://portal.livresom.com/images/{slug}-20261224.webp",
 f"https://portal.livresom.com/images/{slug}-20261224-og.jpg")

# ---------- ATUALIZAÇÃO: CINEMA DE SOMBRIO FECHADO HOJE (item 744) ----------
cin = por_slug["sombrio-cinema-programacao-25-30-dezembro-vingadores-duna-angry-birds"]
bloco_cin = ("Atualização — 24/12/2026 hr10:00: o Cine Mais Arte Sombrio avisou nesta quinta-feira (24), "
 "véspera de Natal, que não haverá expediente hoje e que o cinema volta a funcionar amanhã, sexta-feira "
 "(25), dia de Natal, com a programação de 25 a 30 de dezembro detalhada abaixo. A compra antecipada de "
 "ingresso é pelo site do grupo exibidor indicado pelo cinema no aviso oficial e pelo link da bio do "
 "@cinema.sombrio no Instagram.")
if not any(p.startswith("Atualização — 24/12/2026 hr10:00") for p in cin["corpo"]):
    cin["corpo"][0] = ("⏳ Validade deste serviço: Cine Mais Arte Sombrio fechado nesta quinta-feira, 24 de "
     "dezembro de 2026, véspera de Natal; reabre na sexta-feira (25) com a programação de 25 a 30 de "
     "dezembro de 2026, divulgada pelo cinema. Depois do dia 30, confira a grade da semana seguinte.")
    cin["corpo"].insert(1, bloco_cin)
    cin["label"] = "Cultura · Sombrio · 24/12, 10:00"
    cin["fonte_nome"] = ("Cine Mais Arte Sombrio, programação divulgada em 23/12/2026 e aviso de "
                         "fechamento na véspera de Natal em 24/12/2026")
    if not any(f.get("slug_curto") == "CINEMASOMBRIO2026-02" for f in cin.get("fontes", [])):
        cin["fontes"] = cin.get("fontes", []) + [
            {"titulo": "Cine Mais Arte Sombrio — aviso de fechamento na véspera de Natal, 24/12/2026",
             "slug_curto": "CINEMASOMBRIO2026-02"}]
    cin["audio"] = cin["slug"] + "-v2.mp3"
    audio(cin["audio"], cin["titulo"] + ". " + cin["corpo"][0] + " " + bloco_cin +
          " A programação completa, com sessões e ingressos, está no texto da matéria. "
          "Por Maikon Cristian — Portal LivreSom, com informações do Cine Mais Arte Sombrio. "
          "Narração: repórter do Portal LivreSom.")
paginas[cin["slug"]] = (cards("🎬 Cinema de Sombrio — 25 a 30 de dezembro", [
 ("🚪 Fechado hoje (24/12)", "Sem expediente na véspera de Natal; reabre amanhã, sexta (25), dia de Natal"),
 ("🦸 Vingadores: Doutor Destino · 14 anos", "2D dublado: sex (25) 17h, 18h e 21h; sáb/dom 14h10, 17h, 18h e 21h; ter/qua mesmos horários, tudo promo. 3D dublado: sex 20h15; sáb/dom 20h45; ter/qua 20h45 promo"),
 ("🏜️ Duna — Parte Três · 14 anos", "2D dublado no sábado (26) e domingo (27), às 15h, e na terça (29), às 15h promo"),
 ("🐦 Angry Birds 3: O Filme · 6 anos", "Pré-estreia na quarta (30), 2D dublado às 14h e às 16h, sessões promocionais"),
 ("🎟️ Ingressos R$ 28 / R$ 14", "Inteira R$ 28 e meia R$ 14 em 2D e 3D; nas sessões promo todos pagam meia. Ingressos pelo link da bio do @cinema.sombrio"),
]), "<p>Quem fica em Sombrio", None, None)

# ---------- ATUALIZAÇÃO: TEMPO / INMET NATAL (item 745) ----------
tempo = por_slug["defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"]
bloco_tempo = ("Atualização — 24/12/2026 hr10:00: o Natal também entra no mapa dos avisos de tempestade. "
 "O INMET publicou na quarta-feira (23), às 21h, um novo aviso amarelo (perigo potencial) de tempestade "
 "válido para esta sexta-feira (25), dia de Natal, até as 23h59, abrangendo 584 municípios de Santa "
 "Catarina e do Rio Grande do Sul — Sombrio e Balneário Gaivota estão na lista nominal. Os riscos "
 "potenciais são chuva de 20 a 30 milímetros por hora ou até 50 milímetros no dia, ventos de 40 a 60 "
 "quilômetros por hora e queda de granizo, com baixo risco de corte de energia, queda de galhos de "
 "árvores e alagamentos. O aviso do Natal se soma ao amarelo válido nesta quinta (24), ao calor forte "
 "previsto pela Defesa Civil de Santa Catarina para hoje e amanhã, com máximas de 36°C a 39°C podendo "
 "passar de 40°C no Litoral, e ao aviso laranja (perigo) de tempestade do sábado (26), das 0h às 23h59. "
 "A orientação segue a mesma: não se abrigar debaixo de árvores em caso de rajadas de vento, evitar "
 "aparelhos eletrônicos ligados à tomada e manter a hidratação no calor. Em emergência, ligue 199, da "
 "Defesa Civil, ou 193, dos Bombeiros; para receber alertas por SMS da Defesa Civil, envie o CEP para 40199.")
if not any(p.startswith("Atualização — 24/12/2026 hr10:00") for p in tempo["corpo"]):
    tempo["corpo"][0] = ("⏳ Validade deste alerta: aviso amarelo (perigo potencial) de tempestade do INMET "
     "nesta quinta (24), véspera de Natal, até as 23h59, e novo aviso amarelo na sexta (25), dia de Natal, "
     "até as 23h59, incluindo Sombrio e Balneário Gaivota; calor forte nesta quinta (24) e no Natal (25), "
     "com máximas de 36°C a 39°C podendo passar de 40°C no Litoral, segundo a Defesa Civil de Santa "
     "Catarina (previsão nº 358/2026, de 24/12 às 5h); frente fria e tempo instável no sábado (26), com "
     "aviso laranja (perigo) de tempestade do INMET no sábado, das 0h às 23h59. Depois disso, considere "
     "encerrado e confira a atualização mais recente.")
    tempo["corpo"].insert(1, bloco_tempo)
    tempo["label"] = "Clima · Sombrio e Balneário Gaivota · 24/12, 10:00"
    tempo["fonte_nome"] = ("Defesa Civil de Santa Catarina, previsão nº 358/2026 de 24/12/2026 às 5h; "
                           "INMET, avisos amarelos de tempestade de 24/12 e do Natal (25/12) até as 23h59 "
                           "e aviso laranja de sábado (26); MET Norway")
    if not any(f.get("slug_curto") == "TEMPO2026-03" for f in tempo.get("fontes", [])):
        tempo["fontes"] = tempo.get("fontes", []) + [
            {"titulo": "INMET — aviso amarelo de tempestade válido no Natal, 25/12/2026 até as 23h59",
             "slug_curto": "TEMPO2026-03"}]
    tempo["audio"] = tempo["slug"] + "-v23.mp3"
    audio(tempo["audio"], tempo["titulo"] + ". " + tempo["corpo"][0] + " " + bloco_tempo +
          " Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina e do "
          "INMET. Narração: repórter do Portal LivreSom.", VOZ_CLIMA,
          siglas=[("Instituto Nacional de Meteorologia", "INMET")])

# ---------- ATUALIZAÇÃO: CERSUL DESFECHO (item 748) ----------
cer = por_slug["energia-natal-cersul-morro-grande-sabado-19-dezembro"]
bloco_cer = ("Atualização — 24/12/2026 hr10:00: a programação CERSUL e a Energia do Natal encerrou a edição "
 "2026 no sábado (19), em Morro Grande, com uma tarde de integração das famílias mesmo com chuva, segundo "
 "a assessoria de comunicação da cooperativa, em divulgação desta quinta-feira (24). A caravana passou por "
 "cinco municípios da área de atuação da CERSUL — Timbé do Sul, Meleiro, Turvo, Ermo e Morro Grande — com "
 "Eletricista Noel, personagens, atrações recreativas e distribuição de presentes para as crianças, tudo "
 "gratuito, sob o tema \"A energia que conecta pessoas é o amor\". O presidente Andrei Magagnin e o "
 "vice-presidente Valdionir Rocha agradeceram a participação das comunidades ao longo da programação.")
if not any(p.startswith("Atualização — 24/12/2026 hr10:00") for p in cer["corpo"]):
    cer["corpo"].insert(0, bloco_cer)
    cer["label"] = "Cultura · Morro Grande · 24/12, 10:00"
    cer["cidades_keys"] = ["morro-grande", "timbe-do-sul", "meleiro", "turvo", "ermo"]
    cer["fonte_nome"] = ("Assessoria de comunicação da CERSUL, via Sistema OCESC (24/12/2026) e Portal "
                         "Litoral Sul (07/12/2026)")
    if not any(f.get("slug_curto") == "CERSUL2026-01" for f in (cer.get("fontes") or [])):
        cer["fontes"] = (cer.get("fontes") or []) + [
            {"titulo": "Sistema OCESC — CERSUL encerra a programação Energia do Natal em Morro Grande, 24/12/2026",
             "slug_curto": "CERSUL2026-01"}]
    cer["audio"] = cer["slug"] + "-v3.mp3"
    audio(cer["audio"], cer["titulo"] + ". " + bloco_cer +
          " Por Maikon Cristian — Portal LivreSom, com informações da assessoria de comunicação da CERSUL. "
          "Narração: repórter do Portal LivreSom.",
          siglas=[("cooperativa", "CERSUL")])
paginas[cer["slug"]] = (cards("🎄 Energia do Natal CERSUL — edição 2026 encerrada", [
 ("📍 Encerramento em Morro Grande", "Última etapa no sábado (19), com tarde de integração das famílias mesmo com chuva"),
 ("🗺️ Cinco municípios", "A caravana passou por Timbé do Sul, Meleiro, Turvo, Ermo e Morro Grande"),
 ("🎅 Eletricista Noel", "Personagens, atrações recreativas e presentes para as crianças, tudo gratuito"),
 ("❤️ Tema 2026", "\"A energia que conecta pessoas é o amor\""),
]), "<p>O Energia do Natal", None, None)

print("topo:", [d["slug"] for d in dados[:6]])

# ---------- páginas + sitemaps ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for s in [slug, cin["slug"], tempo["slug"], cer["slug"]]:
    art_ = por_slug[s]
    pagina = gp.render_artigo(art_, dados)
    if s in paginas:
        t_cards, ancora, img_url, og_url = paginas[s]
        assert ancora in pagina, s
        pagina = pagina.replace(ancora, t_cards + ancora, 1)
        if img_url and og_url:
            pagina = pagina.replace(img_url, og_url)
    pagina = re.sub(r'("dateModified": ")[^"]+', r"\g<1>2026-12-24T10:00:00-03:00", pagina, count=1)
    travas(pagina, s)
    (BASE / "noticias" / f"{s}.html").write_text(pagina, encoding="utf-8")
    print("pagina", s, len(pagina))

u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-24T10:00:00-03:00</news:publication_date>\n"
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
print("sitemap-news manter", len(manter), "removidos", len(removidos))
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:6]])
