#!/usr/bin/env python3
"""Edição 09h quarta 23/12/2026 — Torres: liminar ambulantes orla 63 vagas sem CNPJ (TJRS 22/12) + Tarifa Zero aprovada (Câmara 21/12). Sombrio/Gaivota sem fato novo nesta hora."""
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

def audio(nome, texto, voz=None):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz or PADRAO],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert (voz or PADRAO) in x.stdout, "voz diferente da oficial"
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

# ---------- TORRES AMBULANTES ----------
slug1 = "torres-justica-edital-ambulantes-orla-63-vagas-sem-cnpj-liminar"
assert slug1 not in slugs
capa_foto("instagram/capas-0900-20261223/media-generation-foto-jornal-stica-realista-hor-0-4af5d406-8a03-44cd-8768-98b8423d9848.webp", slug1)
corpo1 = [
 "⏳ Validade deste serviço: a Prefeitura de Torres tem 5 dias, contados da notificação da liminar de terça-feira, 22/12/2026, para publicar o edital suplementar dos ambulantes da orla. Depois disso, confira a atualização mais recente.",
 "A Justiça determinou que a Prefeitura de Torres publique um edital suplementar de chamamento público para preencher 63 vagas remanescentes de trabalhadores ambulantes itinerantes da orla marítima durante o período de veraneio, admitindo a participação de pessoas físicas, sem exigência de CNPJ. A decisão liminar, em regime de plantão, é do juiz de Direito Andre Sühnel Dorneles, de terça-feira (22), e dá prazo de 5 dias a partir da notificação para o cumprimento.",
 "A medida atende parcialmente a pedidos da Defensoria Pública do Estado, que entende que a restrição contraria garantias constitucionais do direito ao trabalho e questões socioeconômicas. As 63 vagas não foram reivindicadas em dois editais anteriores já concluídos — que não são afetados pela ordem judicial — e que traziam a cláusula de exigência de CNPJ dos interessados.",
 "Na decisão, o juiz observa que a lei municipal define comerciante ambulante como a pessoa natural ou jurídica que exerce atividade lícita e geradora de renda nas vias e logradouros públicos do município. Ao exigir exclusivamente CNPJ, o edital estabeleceu uma restrição que a lei não impõe, em aparente conflito com o princípio da legalidade administrativa. O magistrado também delimitou o alcance da liminar: ela não intervém nas vagas já ocupadas por credenciados de boa-fé, apenas nas 63 remanescentes que o próprio município reconheceu existirem após os dois chamamentos encerrados.",
 "O município ainda deve aplicar no edital a gratuidade das taxas de alvará e licença aos inscritos enquadrados como Microempreendedor Individual, o MEI, e fica proibido de apreender mercadorias ou equipamentos de ambulantes sem a lavratura e a entrega imediata de termo em duas vias, com a discriminação detalhada dos bens recolhidos. Cabe recurso da decisão.",
 "Serviço — onde: orla marítima de Torres. Quando: liminar de 22 de dezembro de 2026, com prazo de 5 dias da notificação para a prefeitura publicar o edital suplementar. Quanto: são 63 vagas remanescentes, com gratuidade de alvará e licença para MEI. Como o trabalhador acessa: aguardando a publicação do edital suplementar pela Prefeitura de Torres, que deverá aceitar pessoa física, sem CNPJ. O Portal LivreSom atualiza esta matéria quando o edital for publicado.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Tribunal de Justiça do Rio Grande do Sul. Narração: repórter do Portal LivreSom.",
]
amb = {
 "slug": slug1,
 "titulo": "Torres: Justiça manda prefeitura abrir edital para 63 vagas de ambulantes da orla sem exigência de CNPJ",
 "subtitulo": "Liminar do juiz Andre Sühnel Dorneles, de terça-feira (22), dá 5 dias da notificação para o edital suplementar do veraneio, com gratuidade de alvará para MEI",
 "resumo": "Justiça determina edital suplementar em Torres para 63 vagas remanescentes de ambulantes da orla, aceitando pessoa física sem CNPJ; prazo é de 5 dias da notificação",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-23", "hora": "09:00",
 "imagem": slug1 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Vendedores ambulantes com carrinhos e caixas térmicas em praia movimentada no verão. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Praia cheia no verão com guarda-sóis coloridos, vendedores ambulantes com carrinho de bebidas e caixas térmicas na areia e banhistas ao fundo",
 "fonte_nome": "Tribunal de Justiça do Rio Grande do Sul (22/12/2026)", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 2,
 "label": "Serviço · Torres · 23/12, 09:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug1 + ".mp3", "corpo": corpo1,
}
audio(amb["audio"], amb["titulo"] + ". " + " ".join(corpo1))
novos.append((amb, cards("🏖️ Ambulantes da orla de Torres — liminar", [
 ("📋 63 vagas remanescentes", "Edital suplementar para ambulantes itinerantes da orla no veraneio, após dois chamamentos encerrados"),
 ("🧑 Sem exigência de CNPJ", "A convocação deve admitir pessoa física, conforme a lei municipal citada na decisão"),
 ("⏱️ Prazo de 5 dias", "Contados da notificação, para a Prefeitura de Torres publicar o edital suplementar"),
 ("🧾 MEI sem taxa", "Gratuidade de alvará e licença para Microempreendedor Individual; apreensão só com termo em duas vias"),
]), "<p>A Justiça determinou",
 f"https://portal.livresom.com/images/{slug1}-20261223.webp",
 f"https://portal.livresom.com/images/{slug1}-20261223-og.jpg"))

# ---------- TORRES TARIFA ZERO ----------
slug2 = "torres-camara-aprova-tarifa-zero-onibus-subsidio-2027"
assert slug2 not in slugs
capa_foto("instagram/capas-0900-20261223/media-generation-foto-jornal-stica-realista-hor-0-b1383831-a659-412c-a079-fd7d8307583b.webp", slug2)
corpo2 = [
 "A Câmara de Vereadores de Torres aprovou, na segunda-feira (21), o projeto de lei que autoriza o Poder Executivo a criar um subsídio orçamentário para implantar a Tarifa Zero no Sistema Municipal de Transporte Público Coletivo de Passageiros. Com a aprovação, o projeto será devolvido ao Executivo Municipal.",
 "Pelo texto aprovado, a prefeitura assume os custos do transporte por meio desse subsídio e remunera a concessionária Torrescar com base no quilômetro efetivamente rodado. O pagamento será acompanhado de fiscalização, controle de frota, bilhetagem e monitoramento da localização dos veículos, com descontos previstos para as viagens não realizadas em relação à programação oficial.",
 "Os números apresentados indicam custo técnico inicial de R$ 6,65 por quilômetro e limite de subsídio de até R$ 3.948.118,68 para o exercício de 2027. Uma emenda da Comissão de Constituição e Justiça foi incluída e aprovada, estabelecendo que o Legislativo deverá autorizar o subsídio anualmente.",
 "Serviço — onde: transporte coletivo municipal de Torres, operado pela concessionária Torrescar. Quando: projeto aprovado pela Câmara em 21 de dezembro de 2026 e devolvido ao Executivo; o limite de subsídio é para o exercício de 2027. Quanto: custo técnico inicial de R$ 6,65 por quilômetro e teto de R$ 3.948.118,68 em 2027, com autorização anual do Legislativo. Como o morador acompanha: a implantação da Tarifa Zero depende dos atos do Executivo após a devolução do projeto. O Portal LivreSom atualiza esta matéria quando houver data de início da gratuidade.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Folha do Litoral Norte, com dados de Da Praia News. Narração: repórter do Portal LivreSom.",
]
tz = {
 "slug": slug2,
 "titulo": "Torres: Câmara aprova Tarifa Zero no ônibus, com subsídio de até R$ 3,9 milhões em 2027",
 "subtitulo": "Projeto aprovado na segunda-feira (21) autoriza a prefeitura a pagar a Torrescar por quilômetro rodado, a R$ 6,65/km, com autorização anual do Legislativo",
 "resumo": "Câmara de Torres aprovou a Tarifa Zero no transporte coletivo: prefeitura subsidia a Torrescar por quilômetro rodado, com teto de R$ 3.948.118,68 em 2027",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Trânsito", "categoria_key": "transito",
 "data": "2026-12-23", "hora": "09:00",
 "imagem": slug2 + "-20261223.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Ônibus urbano em ponto de embarque com passageiros. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Ônibus urbano branco e verde parado em ponto de ônibus arborizado, com passageiros embarcando e fila na calçada",
 "fonte_nome": "Folha do Litoral Norte, com informações de Da Praia News (21/12/2026)", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Trânsito · Torres · 23/12, 09:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug2 + ".mp3", "corpo": corpo2,
}
audio(tz["audio"], tz["titulo"] + ". " + " ".join(corpo2), voz="avocado_v2:melody")
novos.append((tz, cards("🚌 Tarifa Zero em Torres — o aprovado", [
 ("✅ Aprovado na Câmara", "Projeto de lei aprovado na segunda-feira (21) e devolvido ao Executivo Municipal"),
 ("💰 Até R$ 3,9 milhões em 2027", "Limite de subsídio de R$ 3.948.118,68 para o exercício de 2027"),
 ("🛣️ R$ 6,65 por quilômetro", "Prefeitura remunera a Torrescar pelo quilômetro efetivamente rodado, com fiscalização e bilhetagem"),
 ("🏛️ Autorização anual", "Emenda da Comissão de Constituição e Justiça: Legislativo autoriza o subsídio todo ano"),
]), "<p>A Câmara de Vereadores de Torres aprovou",
 f"https://portal.livresom.com/images/{slug2}-20261223.webp",
 f"https://portal.livresom.com/images/{slug2}-20261223-og.jpg"))

for art, *_ in reversed(novos):
    dados.insert(2, art)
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
     "      </news:publication>\n      <news:publication_date>2026-12-23T09:00:00-03:00</news:publication_date>\n"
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
