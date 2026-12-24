#!/usr/bin/env python3
"""Edição 14h quinta 24/12/2026 — coleta das 13:21, itens 760-761 +
varredura fresca: Torres passeios/Carreta da Alegria (761, edital
350/2026 conferido na Prefeitura) e saída temporária de Natal
(Araranguá 13, Criciúma 1; Sejuri via Portal Conexão Sul).
Item 760 (morte Vila Rica/Criciúma) segue em apurar na PM/hospital,
sem confirmação oficial da morte — não publicado."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"      # Stalwart Gong (demais/polícia)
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
novas = []

# ---------- NOVA: TORRES PASSEIOS / CARRETA (item 761) ----------
slug_t = "torres-carreta-alegria-fora-verao-altura-3-70-passeios-roteiros-horarios"
assert slug_t not in por_slug
capa_foto("instagram/capas-1400-20261224/media-generation-foto-jornal-stica-realista-16-0-dd92ed39-fa7d-4807-92dc-e13ad6f8d715.webp", slug_t)
corpo_t = [
 "⏳ Validade deste serviço: temporada de verão 2026/2027 em Torres; roteiros, pontos e horários de referência do Edital nº 350/2026 da Prefeitura, sujeitos à aprovação final do Departamento de Trânsito.",
 "A Carreta da Alegria, atração conhecida das noites de verão de Torres, deve ficar fora da temporada 2026/2027. Segundo o perfil comunitário Torres Eu Amo Eu Cuido, o veículo tem cerca de 4,15 metros de altura, acima do limite de 3,70 metros fixado para os veículos de transporte turístico e recreativo da cidade.",
 "O limite está no Edital de Chamamento Público nº 350/2026, da Prefeitura de Torres, publicado com base no Decreto Municipal nº 226, de 5 de novembro de 2026. O edital exige ficha técnica com lotação, dimensões e altura máxima de 3,70 metros, vistoria municipal com medição da altura de cada veículo, condutores com carteira D ou E e curso de transporte coletivo, seguro e plano operacional com roteiros, horários e tarifa.",
 "Os passeios autorizados têm roteiros de referência definidos no edital. O R1, da Orla Central, vai da Praia Grande pela Avenida Beira-Mar até a Prainha e a Praia da Cal, com embarque na Avenida Beira-Mar, junto à Praia Grande, das 9h às 23h na alta temporada, com restrição das 18h às 22h aos sábados, domingos e feriados. O R2 liga o Centro e a Praça XV à Lagoa do Violão e à Praia da Cal, com referência das 9h às 23h. O R4 vai da Praia Grande aos Molhes e à orla do rio Mampituba, das 9h às 21h, e o R5 liga o Centro à Praia de Itapeva, das 9h às 19h. Os pontos finais de embarque do R4 e do R5 ainda serão definidos, e todos os roteiros dependem da aprovação do Departamento de Trânsito.",
 "Nas regras de operação, a velocidade máxima é de 30 quilômetros por hora nas vias urbanas, o embarque e o desembarque só podem ser feitos nos pontos autorizados e com o veículo parado, é proibido passageiro em pé ou nas partes externas e o som amplificado é vedado depois das 22h. A tarifa é livre, mas precisa ser informada antes ao usuário e afixada no veículo e no ponto, junto com lotação, roteiro e duração do passeio.",
 "O cronograma do chamamento previa homologação a partir de 3 de dezembro e início da operação em 14 de dezembro, depois da vistoria dos veículos e da assinatura do termo de autorização, válido por 12 meses. Segundo a divulgação do perfil comunitário, uma empresa local foi habilitada com dois veículos autorizados; o Portal LivreSom atualizará esta matéria assim que a Prefeitura confirmar os operadores, os veículos em circulação e os preços dos passeios.",
 "Serviço — onde: Torres, nos roteiros da Orla Central, Centro, Lagoa do Violão, Praia da Cal, Molhes, Mampituba e Itapeva. Quando: temporada 2026/2027, nos horários de referência de cada roteiro. Quanto: tarifa definida por cada operador, afixada no veículo e no ponto de embarque. Como o visitante acessa: embarque apenas nos pontos autorizados, com o veículo parado; confira roteiro, duração e preço antes de entrar.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres e do perfil Torres Eu Amo Eu Cuido. Narração: repórter do Portal LivreSom.",
]
art_t = {
 "slug": slug_t,
 "titulo": "Carreta da Alegria fica fora do verão de Torres por altura acima do limite; veja roteiros e horários dos passeios",
 "subtitulo": "Edital da Prefeitura limita veículos turísticos a 3,70 metros de altura; passeios da temporada 2026/2027 têm roteiros pela Orla Central, Lagoa do Violão, Molhes e Itapeva, com som só até as 22h",
 "resumo": "Carreta da Alegria, com cerca de 4,15 m, fica fora do verão de Torres pelo limite de 3,70 m do edital; veja roteiros e horários dos passeios",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Verão", "categoria_key": "verao",
 "data": "2026-12-24", "hora": "14:00",
 "imagem": slug_t + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Veículo turístico aberto com passageiros na avenida beira-mar ao entardecer de verão. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Veículo turístico recreativo aberto e colorido, com turistas sentados, circulando pela avenida beira-mar ao entardecer, com calçadão, praia e mar ao fundo",
 "fonte_nome": "Prefeitura de Torres, Edital nº 350/2026 e Decreto Municipal nº 226/2026; perfil Torres Eu Amo Eu Cuido, 24/12/2026",
 "fontes": [{"titulo": "Prefeitura de Torres — Edital nº 350/2026, chamamento do transporte turístico e recreativo 2026/2027",
             "slug_curto": "TORRES2026-01"},
            {"titulo": "Torres Eu Amo Eu Cuido — Carreta da Alegria fora do verão de Torres, 24/12/2026",
             "slug_curto": "TORRES2026-02"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 2,
 "label": "Verão · Torres · 24/12, 14:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug_t + ".mp3", "corpo": corpo_t,
}
audio(art_t["audio"], art_t["titulo"] + ". " + " ".join(corpo_t[1:]))
novas.append(art_t)
paginas[slug_t] = (cards("🚐 Passeios turísticos de Torres — verão 2026/2027", [
 ("📏 Limite de 3,70 m", "Altura máxima dos veículos no Edital nº 350/2026; a Carreta da Alegria, com cerca de 4,15 m, fica fora da temporada"),
 ("🌊 R1 Orla Central · 9h–23h", "Praia Grande, Avenida Beira-Mar, Prainha e Praia da Cal; restrição das 18h às 22h em sábados, domingos e feriados"),
 ("🏞️ R2 Centro e Lagoa do Violão", "Centro, Praça XV, Lagoa do Violão e Praia da Cal, com referência das 9h às 23h"),
 ("⚓ R4 Molhes · 9h–21h", "Praia Grande, Molhes e orla do rio Mampituba; ponto de embarque a definir"),
 ("🏖️ R5 Itapeva · 9h–19h", "Centro até a Praia de Itapeva; ponto de embarque a definir"),
 ("🔇 Som só até as 22h", "Velocidade máxima de 30 km/h na cidade e tarifa afixada no veículo e no ponto"),
]), "<p>A Carreta da Alegria",
 f"https://portal.livresom.com/images/{slug_t}-20261224.webp",
 f"https://portal.livresom.com/images/{slug_t}-20261224-og.jpg")

# ---------- NOVA: SAÍDA TEMPORÁRIA DE NATAL ----------
slug_s = "saida-temporaria-natal-ararangua-13-criciuma-1-sc-1834-presos"
assert slug_s not in por_slug
capa_foto("instagram/capas-1400-20261224/media-generation-foto-jornal-stica-realista-16-0-85fe3d1e-bde9-41f9-bd38-bc9a8042e34a.webp", slug_s)
corpo_s = [
 "⏳ Validade deste serviço: saídas temporárias de fim de ano entre 19 e 31 de dezembro de 2026, com retornos previstos, na maioria dos casos, entre 25 de dezembro de 2026 e 7 de janeiro de 2027.",
 "Treze presos de Araranguá e um de Criciúma estão entre os 1.834 detentos de Santa Catarina com direito à saída temporária neste fim de ano, segundo dados da Secretaria de Estado da Justiça e Reintegração Social (Sejuri) divulgados nesta quarta-feira (23). No Sul do estado, o maior número é de Tubarão, com 208 beneficiados.",
 "O total catarinense é 15,9% menor que o do Natal de 2025, quando 2.182 detentos deixaram temporariamente o sistema prisional. As saídas começaram no sábado (19) e seguem até 31 de dezembro, com prazos individuais definidos para cada beneficiado — o número reúne todos os autorizados no período, e não significa que todos estejam fora ao mesmo tempo.",
 "A saída temporária depende de autorização do Poder Judiciário e vale para quem cumpre pena em regime semiaberto, já cumpriu o período mínimo exigido — um sexto da pena, para quem é primário, ou um quarto, para reincidente — e apresenta comportamento adequado. A redução do número de beneficiados ocorre depois da Lei Federal nº 14.843, de 2024, que proibiu as saídas para visitas familiares e convívio social em feriados.",
 "Serviço — onde: unidades prisionais de Araranguá, Criciúma e de todo o estado. Quando: saídas entre 19 e 31 de dezembro de 2026 e retornos, na maioria, entre 25 de dezembro e 7 de janeiro de 2027. Quanto: não se aplica. Como o morador busca ajuda: em emergência ou denúncia de crime, ligue 190, da Polícia Militar.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Sejuri divulgadas pelo Portal Conexão Sul. Narração: repórter do Portal LivreSom.",
]
art_s = {
 "slug": slug_s,
 "titulo": "Saída temporária de Natal tem 13 presos de Araranguá e 1 de Criciúma; SC soma 1.834 beneficiados",
 "subtitulo": "Dados da Sejuri divulgados nesta quarta (23) mostram queda de 15,9% em relação ao Natal de 2025; saídas vão até 31 de dezembro e retornos, na maioria, entre 25 de dezembro e 7 de janeiro",
 "resumo": "Araranguá tem 13 e Criciúma 1 dos 1.834 presos com saída temporária de fim de ano em SC, segundo a Sejuri; Tubarão concentra 208",
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "cidades_keys": ["ararangua", "criciuma"],
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-24", "hora": "14:00",
 "imagem": slug_s + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Muro alto com concertina, guarita e portão fechado de unidade prisional vista da rua. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Fachada externa de unidade prisional com muro alto, concertina, guarita e portão de metal fechado, vista de rua vazia em dia nublado",
 "fonte_nome": "Sejuri, dados divulgados em 23/12/2026 pelo Portal Conexão Sul",
 "fontes": [{"titulo": "Portal Conexão Sul, com dados da Sejuri — saída temporária de Natal em SC, 23/12/2026",
             "slug_curto": "SAIDA2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Polícia · Araranguá · 24/12, 14:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug_s + ".mp3", "corpo": corpo_s,
}
audio(art_s["audio"], art_s["titulo"] + ". " + " ".join(corpo_s[1:]),
      siglas=[("Secretaria de Estado da Justiça e Reintegração Social", "Sejuri")])
novas.append(art_s)
paginas[slug_s] = (cards("🔓 Saída temporária de fim de ano — os números do Sul", [
 ("📍 Araranguá: 13", "Presos com direito à saída temporária neste fim de ano, segundo a Sejuri"),
 ("📍 Criciúma: 1", "Um beneficiado no município; Tubarão concentra 208 no Sul do estado"),
 ("📊 SC: 1.834", "Total catarinense, 15,9% menor que os 2.182 do Natal de 2025"),
 ("🗓️ Saídas até 31/12", "Começaram em 19 de dezembro; retornos, na maioria, entre 25/12 e 07/01/2027"),
 ("⚖️ Quem tem direito", "Regime semiaberto, período mínimo de pena cumprido, bom comportamento e autorização judicial"),
 ("🚨 Emergência: 190", "Polícia Militar, para emergência ou denúncia de crime"),
]), "<p>Treze presos de Araranguá",
 f"https://portal.livresom.com/images/{slug_s}-20261224.webp",
 f"https://portal.livresom.com/images/{slug_s}-20261224-og.jpg")

for art in novas:
    dados.insert(1, art)
    por_slug[art["slug"]] = art
print("topo:", [d["slug"] for d in dados[:6]])

# ---------- páginas + sitemaps ----------
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art in novas:
    s = art["slug"]
    pagina = gp.render_artigo(art, dados)
    t_cards, ancora, img_url, og_url = paginas[s]
    assert ancora in pagina, s
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    if img_url and og_url:
        pagina = pagina.replace(img_url, og_url)
    pagina = re.sub(r'("dateModified": ")[^"]+', r"\g<1>2026-12-24T14:00:00-03:00", pagina, count=1)
    travas(pagina, s)
    (BASE / "noticias" / f"{s}.html").write_text(pagina, encoding="utf-8")
    print("pagina", s, len(pagina))
    u = f"https://portal.livresom.com/noticias/{s}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-24T14:00:00-03:00</news:publication_date>\n"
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
