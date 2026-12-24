#!/usr/bin/env python3
"""Edição 11h quinta 24/12/2026 — coleta das 10:21, itens 749-751:
novas matérias da ceia/Anvisa (750, Sombrio/Gaivota primeiro) e do pedágio
da BR-101 Sul/Procon-SC (749); atualização na mesma URL do desfecho do
Papai Noel nos Bairros de Torres (751). Fontes primárias conferidas:
Anvisa (gov.br, 23/12 15h21) e orientação do Procon/SC repercutida em
23-24/12; Torres pela Prefeitura (@prefeituratorres)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"      # Stalwart Gong (demais)
VOZ_SAUDE = "avocado_v2:qvd_03311"              # Peculiar Root
VOZ_TRANSITO = "avocado_v2:melody"              # Dynamic Sparkler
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
paginas = {}

# ---------- NOVA: CEIA / ANVISA (item 750, Sombrio+Gaivota primeiro) ----------
slug_ceia = "ceia-natal-sombrio-gaivota-anvisa-nao-lavar-peru-sobra-duas-horas"
assert slug_ceia not in por_slug
capa_foto("instagram/capas-1100-20261224/media-generation-foto-jornal-stica-realista-16-0-46ca31bc-d925-40ac-89c9-4d70e9bda9f3.webp", slug_ceia)
corpo_ceia = [
 "⏳ Validade deste serviço: orientações da Anvisa para as ceias desta quinta (24), véspera de Natal, do Natal (25) e do Réveillon (31), válidas para Sombrio, Balneário Gaivota e toda a AMESC, ainda mais com o calor forte previsto para hoje e amanhã.",
 "A ceia de Natal em Sombrio, Balneário Gaivota e em toda a AMESC pede cuidado redobrado com o calor forte desta quinta (24) e de amanhã (25). A Anvisa divulgou na quarta-feira (23) as orientações de segurança dos alimentos para as festas de fim de ano, da compra ao armazenamento das sobras — e um dos alertas mais importantes é não lavar o peru nem qualquer outra carne.",
 "Lavar carnes na torneira não remove os microrganismos e ainda espalha bactérias para a pia, as bancadas e outros alimentos. Quem elimina as bactérias é o cozimento na temperatura adequada, com a carne bem cozida por dentro e os sucos claros, sem partes rosadas. O descongelamento também tem regra: só na geladeira, abaixo de 5°C, ou no micro-ondas para cozinhar em seguida — nunca em temperatura ambiente, sobre a bancada.",
 "Na compra, confira a validade, a integridade das embalagens (sem umidade, rasgos, furos ou amassados) e a lupa frontal que indica alto teor de açúcar, gordura saturada ou sódio. Em casa, lave as mãos com frequência durante o preparo, separe alimentos crus dos cozidos e higienize frutas e verduras com sanitizante próprio para alimentos — vinagre não desinfeta, alerta a Anvisa.",
 "Na hora de servir, os pratos quentes devem ficar acima de 60°C e os frios abaixo de 5°C, cada um com talher próprio para servir. E a sobra da ceia não pode passar de duas horas fora da geladeira: guarde em potes bem fechados, de preferência sem os ossos das carnes grandes, e consuma em até três dias, mantendo abaixo de 4°C. Alimentos com maionese e ovos crus exigem atenção redobrada.",
 "Serviço — onde: casas e cozinhas de Sombrio, Balneário Gaivota e dos 17 municípios da cobertura. Quando: ceia desta quinta (24), Natal (25) e Réveillon (31). Quanto: orientação gratuita. Como o morador aplica: conferir validade e embalagens na compra, não lavar carnes, descongelar só na geladeira ou no micro-ondas, servir quentes acima de 60°C e frios abaixo de 5°C e guardar as sobras em até duas horas.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Anvisa. Narração: repórter do Portal LivreSom.",
]
art_ceia = {
 "slug": slug_ceia,
 "titulo": "Ceia de Natal em Sombrio e Gaivota: Anvisa alerta para não lavar o peru e guardar a sobra em até duas horas no calor",
 "subtitulo": "Agência divulgou os cuidados da compra ao armazenamento das sobras para as ceias de Natal e Ano Novo; no calor forte de hoje e amanhã, prato quente fica acima de 60°C, frio abaixo de 5°C e sobra vai para a geladeira em até duas horas",
 "resumo": "Anvisa alerta para a ceia de Natal em Sombrio e Gaivota: não lavar o peru, descongelar só na geladeira e guardar a sobra em até duas horas no calor",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-24", "hora": "11:00",
 "imagem": slug_ceia + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Mesa de ceia de Natal com peru assado e acompanhamentos. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Mesa posta para a ceia de Natal com peru assado dourado em travessa, saladas, frutas e panetone, com a família ao fundo",
 "fonte_nome": "Anvisa, orientações de segurança dos alimentos para as ceias de fim de ano, 23/12/2026",
 "fontes": [{"titulo": "Anvisa — Ceias de fim de ano: dicas para evitar problemas com a comida, 23/12/2026",
             "slug_curto": "CEIA2026-02"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 2,
 "label": "Saúde · Sombrio e Balneário Gaivota · 24/12, 11:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug_ceia + ".mp3", "corpo": corpo_ceia,
}
audio(art_ceia["audio"], art_ceia["titulo"] + ". " + " ".join(corpo_ceia), VOZ_SAUDE,
      siglas=[("Agência Nacional de Vigilância Sanitária", "Anvisa")])
dados.insert(1, art_ceia)
por_slug[slug_ceia] = art_ceia
paginas[slug_ceia] = (cards("🍽️ Ceia segura no calor — os cuidados da Anvisa", [
 ("🚫 Não lave o peru", "Lavar carnes espalha bactérias pela cozinha; quem elimina os microrganismos é o cozimento completo"),
 ("🧊 Descongelar só na geladeira", "Abaixo de 5°C, ou no micro-ondas para cozinhar em seguida — nunca em temperatura ambiente"),
 ("🌡️ Na mesa", "Pratos quentes acima de 60°C e frios abaixo de 5°C, cada um com talher próprio para servir"),
 ("⏰ Sobra em até 2 horas", "Guardar em potes fechados e consumir em até três dias, abaixo de 4°C; maionese e ovos crus, atenção redobrada"),
 ("🥗 Frutas e verduras", "Higienizar com sanitizante próprio para alimentos — vinagre não desinfeta"),
]), "<p>A ceia de Natal",
 f"https://portal.livresom.com/images/{slug_ceia}-20261224.webp",
 f"https://portal.livresom.com/images/{slug_ceia}-20261224-og.jpg")

# ---------- NOVA: PEDÁGIO BR-101 SUL (item 749) ----------
slug_ped = "pedagio-br-101-sul-sc-fila-cancela-abre-sem-cobranca-procon"
assert slug_ped not in por_slug
capa_foto("instagram/capas-1100-20261224/media-generation-foto-jornal-stica-realista-16-0-f7c41b17-011c-441d-988a-311c2d133657.webp", slug_ped)
corpo_ped = [
 "⏳ Validade deste serviço: orientação do Procon/SC para as viagens de Natal, Réveillon e toda a temporada de verão nas praças de pedágio da BR-101 em Santa Catarina, incluindo o trecho sul da Motiva ViaCosteira, de Paulo Lopes a Passo de Torres, que passa pela AMESC.",
 "Quem vai pegar a BR-101 no Sul de Santa Catarina neste Natal e no Réveillon tem um direito que muita gente desconhece: se a fila no pedágio passar do limite, a cancela deve abrir sem cobrança da tarifa. A orientação foi divulgada pelo Procon/SC para as viagens de fim de ano e vale também para o trecho sul da rodovia, administrado pela Motiva ViaCosteira entre Paulo Lopes e Passo de Torres, passando pela AMESC.",
 "No trecho sul, o limite é de 200 metros de fila em dias normais e de 400 metros em feriados e vésperas, com espera máxima de 15 minutos. Já na Arteris Litoral Sul, no norte do estado, a fila pode ter no máximo 300 metros, com espera de até 10 minutos em qualquer dia. Atingidos esses limites por causa da operação da praça de pedágio — e não por acidente ou obra na pista —, a passagem dos veículos deve ser liberada sem a cobrança.",
 "\"O aumento do movimento nas estradas durante a temporada de verão não diminui a responsabilidade das concessionárias. O consumidor tem direito a um serviço adequado e precisa saber como agir quando identifica uma irregularidade\", afirmou a diretora do Procon/SC, delegada Michele Alves.",
 "O órgão também alerta para golpes com falsas cobranças de pedágio por SMS e WhatsApp: não clique em links recebidos por mensagem e pague o Free Flow de outros estados só pelos canais oficiais da concessionária, em até 30 dias após a passagem para quem não tem tag. Na rodovia concedida, o motorista ainda tem direito a informação clara sobre tarifas, sinalização adequada e serviços gratuitos de assistência, como guincho e socorro mecânico.",
 "Serviço — onde: praças de pedágio da BR-101/SC, incluindo o trecho sul da Motiva ViaCosteira, de Paulo Lopes a Passo de Torres, na AMESC. Quando: Natal, Réveillon e toda a temporada. Quanto: liberação sem cobrança quando a fila passa de 400 metros em feriados e vésperas (200 metros em dias normais) ou a espera passa de 15 minutos por operação da praça. Como denunciar: Zap Denúncia do Procon/SC, (48) 3665-9057, com foto ou vídeo, local, data e horário, ou pelo Disque 151.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Procon/SC. Narração: repórter do Portal LivreSom.",
]
art_ped = {
 "slug": slug_ped,
 "titulo": "Fila no pedágio da BR-101 no Sul de SC: quando a cancela deve abrir sem cobrança no Natal e no Réveillon",
 "subtitulo": "Procon/SC lembra os limites de fila e espera nas praças da BR-101: no trecho sul da Motiva ViaCosteira, que passa pela AMESC, são 400 metros em feriados e vésperas e 15 minutos; passou disso por operação da praça, a passagem é liberada sem tarifa",
 "resumo": "Procon/SC: fila acima de 400 metros ou espera acima de 15 minutos no pedágio da BR-101 Sul em feriado libera a cancela sem cobrança",
 "cidade": "Região", "cidade_key": "regiao",
 "cidades_keys": ["sombrio", "gaivota", "ararangua", "arroio-do-silva", "criciuma", "ermo",
                  "jacinto-machado", "maracaja", "meleiro", "morro-grande", "passo-de-torres",
                  "praia-grande", "santa-rosa-do-sul", "sao-joao-do-sul", "timbe-do-sul",
                  "torres", "turvo"],
 "categoria": "Trânsito", "categoria_key": "transito",
 "data": "2026-12-24", "hora": "11:00",
 "imagem": slug_ped + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Fila de carros em praça de pedágio de rodovia federal. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Carros em fila sob a cobertura de uma praça de pedágio em rodovia, com uma cancela levantada e céu azul de fim de tarde",
 "fonte_nome": "Procon/SC, orientação sobre limites de fila nos pedágios divulgada em 23/12/2026",
 "fontes": [{"titulo": "Procon/SC — limites de fila nos pedágios e direitos dos motoristas nas viagens de fim de ano, 23/12/2026",
             "slug_curto": "PEDAGIO2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Trânsito · Região · 24/12, 11:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug_ped + ".mp3", "corpo": corpo_ped,
}
audio(art_ped["audio"], art_ped["titulo"] + ". " + " ".join(corpo_ped), VOZ_TRANSITO)
dados.insert(2, art_ped)
por_slug[slug_ped] = art_ped
paginas[slug_ped] = (cards("🛣️ Pedágio da BR-101 Sul — quando a cancela abre sem cobrança", [
 ("🚗 Trecho sul (Motiva ViaCosteira)", "Fila de até 200 metros em dias normais e 400 metros em feriados e vésperas, com espera máxima de 15 minutos"),
 ("✅ Passou do limite, não paga", "Se a fila ou a espera estourar por operação da praça — não por acidente ou obra —, a passagem é liberada sem tarifa"),
 ("🧭 Arteris Litoral Sul", "No norte de SC, o limite é de 300 metros de fila e 10 minutos de espera em qualquer dia"),
 ("⚠️ Golpe do pedágio falso", "Não clique em cobranças por SMS ou WhatsApp; Free Flow de outros estados só pelos canais oficiais, em até 30 dias sem tag"),
 ("📲 Denúncia", "Zap Denúncia do Procon/SC: (48) 3665-9057, com foto ou vídeo, local, data e horário; ou Disque 151"),
]), "<p>Quem vai pegar",
 f"https://portal.livresom.com/images/{slug_ped}-20261224.webp",
 f"https://portal.livresom.com/images/{slug_ped}-20261224-og.jpg")

# ---------- ATUALIZAÇÃO: NATAL DE TORRES DESFECHO (item 751) ----------
tor = por_slug["natal-torres-papai-noel-bairros-fim-de-semana-praia-paraiso-itapeva-vila-sao-joao"]
bloco_tor = ("Atualização — 24/12/2026 hr11:00: a Prefeitura de Torres divulgou nesta quinta-feira (24) "
 "o desfecho da parada do Papai Noel nos Bairros na Avenida José Bonifácio, na noite de terça-feira "
 "(22), perto da Guti-Guti, dentro do Natal de Torres. A programação teve a chegada do Papai Noel com "
 "fotos com as crianças, canto lírico com Marina Corso, show da Banda Araise, dança com Simone Arruda "
 "Dutra apresentando \"Mil e uma noites de Natal\" e encerramento com Gustah e Banda, segundo a "
 "prefeitura. A parada fez parte do roteiro gratuito do Natal de Torres pelos bairros, detalhado abaixo.")
if not any(p.startswith("Atualização — 24/12/2026 hr11:00") for p in tor["corpo"]):
    tor["corpo"].insert(0, bloco_tor)
    tor["label"] = "Cultura · Torres · 24/12, 11:00"
    tor["fonte_nome"] = ("Prefeitura de Torres, programação do Natal de Torres e desfecho da parada na "
                         "Avenida José Bonifácio divulgado em 24/12/2026")
    if not any(f.get("slug_curto") == "NATALTORRES2026-01" for f in (tor.get("fontes") or [])):
        tor["fontes"] = (tor.get("fontes") or []) + [
            {"titulo": "Prefeitura de Torres — Papai Noel nos Bairros na Avenida José Bonifácio, noite de 22/12/2026",
             "slug_curto": "NATALTORRES2026-01"}]
    tor["audio"] = tor["slug"] + "-v4.mp3"
    audio(tor["audio"], tor["titulo"] + ". " + bloco_tor +
          " Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. "
          "Narração: repórter do Portal LivreSom.")
paginas[tor["slug"]] = (cards("🎅 Papai Noel nos Bairros — Avenida José Bonifácio, Torres", [
 ("📍 Noite de terça (22/12)", "Parada na Avenida José Bonifácio, perto da Guti-Guti, dentro do Natal de Torres"),
 ("📸 Papai Noel com as crianças", "Chegada do Bom Velhinho com fotos com as famílias"),
 ("🎶 Canto lírico e shows", "Marina Corso, Banda Araise e encerramento com Gustah e Banda"),
 ("💃 Dança", "Simone Arruda Dutra apresentou \"Mil e uma noites de Natal\""),
]), "<p>Atualização — 21/12/2026 hr19:00", None, None)

print("topo:", [d["slug"] for d in dados[:6]])

# ---------- páginas + sitemaps ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
novas = [art_ceia, art_ped]
for s in [slug_ceia, slug_ped, tor["slug"]]:
    art_ = por_slug[s]
    pagina = gp.render_artigo(art_, dados)
    if s in paginas:
        t_cards, ancora, img_url, og_url = paginas[s]
        assert ancora in pagina, s
        pagina = pagina.replace(ancora, t_cards + ancora, 1)
        if img_url and og_url:
            pagina = pagina.replace(img_url, og_url)
    pagina = re.sub(r'("dateModified": ")[^"]+', r"\g<1>2026-12-24T11:00:00-03:00", pagina, count=1)
    travas(pagina, s)
    (BASE / "noticias" / f"{s}.html").write_text(pagina, encoding="utf-8")
    print("pagina", s, len(pagina))
for art in novas:
    u = f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-24T11:00:00-03:00</news:publication_date>\n"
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
