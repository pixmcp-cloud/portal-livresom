#!/usr/bin/env python3
"""Edição 08h quinta 24/12/2026 — cinema de Sombrio (item 733, grade lida
slide a slide no carrossel oficial) + resultado do Concurso de Decoração
Natalina de Morro Grande (item 740, reel oficial lido: casas 1º/2º/3º
mostradas, nomes ainda não divulgados pela Prefeitura)."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais categorias)
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))

def audio(nome, texto, voz=VOZ):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto.replace("Maikon", "Máikon"),
                       capture_output=True, text=True, timeout=900)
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
slugs = {d["slug"] for d in dados}
novos = []

# ---------- SOMBRIO: CINEMA 25–30/12 (item 733) ----------
slug = "sombrio-cinema-programacao-25-30-dezembro-vingadores-duna-angry-birds"
assert slug not in slugs
capa_foto("instagram/capas-0800-20261224/media-generation-foto-jornal-stica-realista-16-0-0f0f36f2-c52f-4977-a54f-22758eb1faf1.webp", slug)
corpo = [
 "⏳ Validade deste serviço: programação do Cine Mais Arte Sombrio de sexta-feira, 25, a quarta-feira, 30 de dezembro de 2026, divulgada pelo cinema nesta quarta-feira (23). Depois do dia 30, confira a grade da semana seguinte.",
 "Quem fica em Sombrio no feriado de Natal tem cinema a partir desta sexta-feira (25): o Cine Mais Arte Sombrio, no Shopping Outlet Japonês, divulgou a programação da semana de 25 a 30 de dezembro, com três filmes em cartaz, todos dublados — \"Vingadores: Doutor Destino\" e \"Duna — Parte Três\", com classificação de 14 anos, e a pré-estreia de \"Angry Birds 3: O Filme\", classificação de 6 anos, na quarta-feira (30). O ingresso custa R$ 28 a inteira e R$ 14 a meia-entrada, nos formatos 2D e 3D, e nas sessões promocionais todos pagam meia-entrada.",
 "\"Vingadores: Doutor Destino\" é o filme com mais sessões da semana. Em 2D dublado, ele passa na sexta-feira (25), dia de Natal, às 17h, às 18h e às 21h; no sábado (26) e no domingo (27), às 14h10, às 17h, às 18h e às 21h; e na terça-feira (29) e na quarta-feira (30), nos mesmos horários — 14h10, 17h, 18h e 21h —, todos em sessão promocional, com meia-entrada para todo mundo. Em 3D dublado, o filme tem uma sessão por dia: sexta-feira (25) às 20h15, sábado (26) e domingo (27) às 20h45, e terça-feira (29) e quarta-feira (30) às 20h45, também promocional.",
 "\"Duna — Parte Três\", em 2D dublado, passa no sábado (26) e no domingo (27), às 15h, e volta na terça-feira (29), às 15h, em sessão promocional. Já \"Angry Birds 3: O Filme\", a opção para as crianças, entra na quarta-feira (30), em 2D dublado, às 14h e às 16h, as duas sessões promocionais, com meia-entrada para todos.",
 "A grade divulgada não traz sessões na segunda-feira (28). Os ingressos são vendidos pelo link da bio do perfil oficial do cinema no Instagram, @cinema.sombrio, e a recomendação é garantir o lugar com antecedência para as sessões do feriado e do fim de semana, que costumam lotar.",
 "Serviço — onde: Cine Mais Arte Sombrio, no Shopping Outlet Japonês, em Sombrio. Quando: de sexta-feira, 25, a quarta-feira, 30 de dezembro de 2026, nos horários acima, sem sessões divulgadas para a segunda-feira (28). Quanto: inteira R$ 28 e meia-entrada R$ 14, em 2D e 3D; nas sessões promocionais, todos pagam meia-entrada. Como o morador acessa: ingressos pelo link da bio do @cinema.sombrio no Instagram.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Cine Mais Arte Sombrio. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": slug,
 "titulo": "Cinema de Sombrio divulga programação de 25 a 30 de dezembro: Vingadores, Duna e Angry Birds; veja sessões e ingressos",
 "subtitulo": "Cine Mais Arte Sombrio, no Shopping Outlet Japonês, tem sessões já no dia de Natal; inteira custa R$ 28, meia R$ 14, e nas sessões promocionais todos pagam meia",
 "resumo": "Programação do cinema de Sombrio de 25 a 30/12: Vingadores: Doutor Destino em 2D e 3D, Duna — Parte Três e Angry Birds 3 na quarta (30), com sessões promocionais a R$ 14",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "data": "2026-12-24", "hora": "08:00",
 "imagem": slug + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Sala de cinema com poltronas vermelhas, pipoca e óculos 3D. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Sala de cinema com fileiras de poltronas vermelhas, tela azul acesa ao fundo e balde de pipoca com óculos 3D sobre o apoio de braço",
 "fonte_nome": "Cine Mais Arte Sombrio, programação divulgada em 23/12/2026",
 "fontes": [{"titulo": "Cine Mais Arte Sombrio — programação de 25 a 30/12/2026", "slug_curto": "CINEMASOMBRIO2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 2,
 "label": "Cultura · Sombrio · 24/12, 08:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(art["audio"], art["titulo"] + ". " + " ".join(corpo))
novos.append((art, cards("🎬 Cinema de Sombrio — 25 a 30 de dezembro", [
 ("🦸 Vingadores: Doutor Destino · 14 anos", "2D dublado: sex (25) 17h, 18h e 21h; sáb/dom 14h10, 17h, 18h e 21h; ter/qua mesmos horários, tudo promo. 3D dublado: sex 20h15; sáb/dom 20h45; ter/qua 20h45 promo"),
 ("🏜️ Duna — Parte Três · 14 anos", "2D dublado no sábado (26) e domingo (27), às 15h, e na terça (29), às 15h promo"),
 ("🐦 Angry Birds 3: O Filme · 6 anos", "Pré-estreia na quarta (30), 2D dublado às 14h e às 16h, sessões promocionais"),
 ("🎟️ Ingressos R$ 28 / R$ 14", "Inteira R$ 28 e meia R$ 14 em 2D e 3D; nas sessões promo todos pagam meia. Ingressos pelo link da bio do @cinema.sombrio"),
]), "<p>Quem fica em Sombrio",
 f"https://portal.livresom.com/images/{slug}-20261224.webp",
 f"https://portal.livresom.com/images/{slug}-20261224-og.jpg"))

# ---------- MORRO GRANDE: CONCURSO NATALINO (item 740) ----------
slug2 = "morro-grande-concurso-decoracao-natalina-resultado-premios-3-1-mil"
assert slug2 not in slugs
capa_foto("instagram/capas-0800-20261224/media-generation-foto-jornal-stica-realista-16-0-bf6f2988-d382-42df-8593-0c7d5d7f975e.webp", slug2)
corpo2 = [
 "⏳ Validade deste serviço: resultado da segunda edição do Concurso Municipal de Decoração Natalina de Morro Grande, divulgado pela Prefeitura nesta quinta-feira, 24 de dezembro de 2026; as decorações vencedoras ficam montadas até o dia 25 de dezembro.",
 "Morro Grande já conhece as casas e comércios mais bem decorados para o Natal de 2026: a Prefeitura divulgou na manhã desta quinta-feira (24), véspera de Natal, o resultado da segunda edição do Concurso Municipal de Decoração Natalina, em vídeo nas redes sociais oficiais do município. A divulgação mostra, em imagens noturnas, as decorações classificadas em 1º, 2º e 3º lugares, com agradecimento aos moradores que participaram e deixaram a cidade mais bonita para as festas. Os prêmios somam R$ 3.100 em dinheiro: R$ 1.500 para o 1º lugar, R$ 1.000 para o 2º e R$ 600 para o 3º, pagos por depósito em conta aos vencedores.",
 "O concurso foi instituído pela Lei Municipal nº 1.139/2026 e aberto a residências e estabelecimentos comerciais de Morro Grande, com inscrições de 17 de novembro a 3 de dezembro. As decorações precisavam estar prontas e funcionando a partir de 4 de dezembro, permanecendo montadas até o dia 25, e a comissão julgadora, designada pela Secretaria Municipal de Esporte e Cultura, visitou os imóveis entre 4 e 20 de dezembro, avaliando espírito natalino, criatividade e originalidade, beleza e inovação, iluminação e impacto visual da decoração durante o dia e à noite. O resultado nesta quinta-feira (24) segue o prazo previsto no regulamento, e as decisões da comissão são irrecorríveis.",
 "O Portal LivreSom atualizará esta matéria assim que a Prefeitura de Morro Grande divulgar os nomes dos vencedores de cada colocação.",
 "Serviço — onde: residências e comércios de Morro Grande; o resultado está nas redes sociais oficiais da Prefeitura. Quando: divulgado nesta quinta-feira, 24 de dezembro de 2026, com as decorações montadas até o dia 25. Quanto: prêmios de R$ 1.500, R$ 1.000 e R$ 600, total de R$ 3.100, pagos por depósito em conta. Como o morador acompanha: pelas redes oficiais da Prefeitura de Morro Grande.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Morro Grande e do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom.",
]
art2 = {
 "slug": slug2,
 "titulo": "Morro Grande divulga resultado do Concurso de Decoração Natalina; prêmios somam R$ 3,1 mil",
 "subtitulo": "Prefeitura mostrou em vídeo as casas classificadas em 1º, 2º e 3º lugares da segunda edição do concurso; vencedor leva R$ 1.500",
 "resumo": "Resultado do Concurso de Decoração Natalina de Morro Grande divulgado nesta quinta (24): prêmios de R$ 1.500, R$ 1.000 e R$ 600, total de R$ 3.100",
 "cidade": "Morro Grande", "cidade_key": "morro-grande", "cidades_keys": ["morro-grande"],
 "categoria": "Cultura", "categoria_key": "cultura",
 "data": "2026-12-24", "hora": "08:00",
 "imagem": slug2 + "-20261224.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Casa decorada com luzes de Natal à noite. Imagem ilustrativa",
 "imagem_tipo": "ilustrativa",
 "img_alt": "Casa residencial à noite toda decorada com luzes coloridas de Natal na fachada, telhado e jardim, com renas iluminadas e árvore de Natal no gramado",
 "fonte_nome": "Prefeitura de Morro Grande, divulgação de 24/12/2026; regulamento do concurso no Diário Oficial dos Municípios de SC",
 "fontes": [
   {"titulo": "Prefeitura de Morro Grande — resultado da II Edição do Concurso de Decoração Natalina, 24/12/2026", "slug_curto": "NATALMORROGRANDE2026-01"},
   {"titulo": "Regulamento do Concurso Municipal de Decoração Natalina de Morro Grande — segunda edição (DOM/SC)", "slug_curto": "NATALMORROGRANDE2026-02"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Cultura · Morro Grande · 24/12, 08:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug2 + ".mp3", "corpo": corpo2,
}
audio(art2["audio"], art2["titulo"] + ". " + " ".join(corpo2))
novos.append((art2, cards("🎄 Concurso de Decoração Natalina — Morro Grande", [
 ("🥇 1º lugar · R$ 1.500", "Maior prêmio da segunda edição do concurso, pago por depósito em conta"),
 ("🥈 2º lugar · R$ 1.000", "Segunda melhor decoração, segundo a comissão julgadora"),
 ("🥉 3º lugar · R$ 600", "Terceira colocação; prêmios somam R$ 3.100 no total"),
 ("🏠 Decorações até 25/12", "Casas e comércios vencedores ficam montados até o dia de Natal; resultado nas redes oficiais da Prefeitura"),
]), "<p>Morro Grande já conhece",
 f"https://portal.livresom.com/images/{slug2}-20261224.webp",
 f"https://portal.livresom.com/images/{slug2}-20261224-og.jpg"))

# inserir depois da Alpha: Sombrio (cinema) primeiro, depois Morro Grande
for art_, *_ in reversed(novos):
    dados.insert(1, art_)
print("topo:", [d["slug"] for d in dados[:5]])

sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
for art_, t_cards, ancora, img_url, og_url in novos:
    pagina = gp.render_artigo(art_, dados)
    assert ancora in pagina, art_["slug"]
    pagina = pagina.replace(ancora, t_cards + ancora, 1)
    pagina = pagina.replace(img_url, og_url)
    travas(pagina, art_["slug"])
    (BASE / "noticias" / f"{art_['slug']}.html").write_text(pagina, encoding="utf-8")
    print("pagina", art_["slug"], len(pagina))
    u = f"https://portal.livresom.com/noticias/{art_['slug']}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-24T08:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art_['titulo'])}</news:title>\n"
     f"      <news:keywords>{art_['cidade']}, {art_['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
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
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
