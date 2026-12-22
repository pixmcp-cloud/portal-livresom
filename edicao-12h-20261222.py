#!/usr/bin/env python3
"""Edição das 12h de terça, 22/12/2026 — coleta 11:21:
633 Jacinto Machado: Vanio de Melo (MDB) eleito presidente da Câmara por
5 votos a 4 (nova, Política, crédito Jarbas Vieira; grafia conferida no
DOM/SC e no MDB-SC: Vanio de Melo, um L só);
634 atualização da Noite do Panetone de Turvo na mesma URL: 15 ganhadores
do sorteio final do Compre Aqui 2026, áudio -v3.
Segurados: 632 (furto Gaivota sem confirmação PM/loja, crianças envolvidas),
629/630/631 (Criciúma cota 10%). Balneabilidade IMA segue relatório nº 3,
de 18/12, já publicado. Sombrio/Gaivota sem fato novo verificado nesta hora
além do guarda-vidas entregue às 11:30."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
POLITICA = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"  # Irked Stewpot
DEFAULT = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (demais)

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
                  "&lt;style", "&lt;div", "&lt;h2",
                  "/leitor-noticias.", "/portal-player-editorial."):
        assert marca not in pagina, (slug, marca)
    assert "/portal-leitor-compacto.css?v=4" in pagina, slug
    assert "/portal-leitor-compacto.js?v=4" in pagina, slug
    assert pagina.count('name="portal:audio"') == 1, slug

def capa(slug, src):
    im = Image.open(src).convert("RGB").resize((1200, 675))
    webp = BASE / "images" / f"{slug}-20261222.webp"
    og = BASE / "images" / f"{slug}-20261222-og.jpg"
    if not webp.exists():
        for q in (72, 66, 60, 54, 48, 42, 36):
            im.save(webp, "WEBP", quality=q, method=6)
            if webp.stat().st_size <= 120000: break
    if not og.exists():
        im.resize((1200, 630)).save(og, "JPEG", quality=82, optimize=True)
    print("capa", slug, webp.stat().st_size, og.stat().st_size)
    assert webp.stat().st_size <= 122880

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
ordem_max = max(d.get("ordem", 0) for d in dados)
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
IMG = Path.home() / "workspace/imagine_media"

# ---- matéria nova: Jacinto Machado, presidente da Câmara (item 633) ----
slug = "jacinto-machado-vanio-de-melo-presidente-camara-5-votos-4"
assert slug not in {d["slug"] for d in dados}
capa(slug, IMG / "media-generation-photo-realistic-news-photograp-0-2a20e56a-ea91-46ec-9cc8-9daedcb9d82c.webp")
corpo = [
 "O vereador Vanio de Melo, do MDB, foi eleito presidente da Câmara de Vereadores de Jacinto Machado com cinco votos, contra quatro do vereador Huéliton Giusti, do PL, segundo o Jarbas Vieira nesta terça-feira (22).",
 "Conforme o veículo, dois vereadores do MDB compuseram chapa com o PL na disputa, e mesmo assim Vanio de Melo garantiu a maioria dos nove votos da Casa. O vice-presidente eleito é Alan De Noni, do Progressistas, e o atual presidente da Câmara é Agrício Abel.",
 "A presidência da Câmara comanda as sessões, organiza a pauta de votações e representa o Legislativo municipal. Para o morador, é a Mesa Diretora que define o ritmo de tramitação dos projetos que chegam à Casa, do orçamento às indicações dos bairros e das comunidades do interior.",
 "Serviço — onde: Câmara de Vereadores de Jacinto Machado. O que foi decidido: Vanio de Melo, do MDB, presidente eleito por 5 votos a 4, com Alan De Noni, do Progressistas, como vice-presidente, segundo o Jarbas Vieira. Como o morador acompanha: pelas sessões e pelos canais oficiais da Câmara. O Portal LivreSom atualizará esta matéria assim que a Câmara confirmar a composição completa da Mesa Diretora e a data da posse.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Jarbas Vieira. Narração: repórter do Portal LivreSom."]
art = {
 "slug": slug,
 "titulo": "Jacinto Machado: Vanio de Melo é eleito presidente da Câmara por 5 votos a 4",
 "subtitulo": "Vereador do MDB venceu Huéliton Giusti, do PL, na disputa pela presidência; Alan De Noni, do Progressistas, é o vice-presidente eleito, segundo o Jarbas Vieira",
 "resumo": "Vanio de Melo (MDB) foi eleito presidente da Câmara de Jacinto Machado por 5 votos a 4 contra Huéliton Giusti (PL), segundo o Jarbas Vieira; Alan De Noni (Progressistas) é o vice",
 "cidade": "Jacinto Machado", "cidade_key": "jacinto-machado", "cidades_keys": ["jacinto-machado"],
 "categoria": "Política", "categoria_key": "politica",
 "data": "2026-12-22", "hora": "12:00",
 "imagem": slug + "-20261222.webp", "img_w": 1200, "img_h": 675,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Plenário de câmara municipal com vereadores sentados em mesa curva com microfones, bandeiras do Brasil e de Santa Catarina ao fundo e público nas cadeiras",
 "fonte_nome": "Jarbas Vieira (22/12/2026)", "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": ordem_max + 1,
 "label": "Política · Jacinto Machado · 22/12, 12:00", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
audio(art["audio"], POLITICA, art["titulo"] + ". " + " ".join(corpo))
dados.insert(1, art)
pagina = gp.render_artigo(art, dados)
t_cards = cards("🏛️ Presidência da Câmara de Jacinto Machado", [
 ("🗳️ 5 votos a 4", "Vanio de Melo, do MDB, venceu Huéliton Giusti, do PL"),
 ("👤 Presidente eleito", "Vanio de Melo comanda a Câmara no próximo período da Mesa"),
 ("🤝 Vice-presidente", "Alan De Noni, do Progressistas, compõe a Mesa eleita"),
 ("📍 Como acompanhar", "Sessões e canais oficiais da Câmara de Jacinto Machado"),
])
pagina = pagina.replace("<p>O vereador Vanio de Melo", t_cards + "<p>O vereador Vanio de Melo", 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}-20261222.webp",
                        f"https://portal.livresom.com/images/{slug}-20261222-og.jpg")
travas(pagina, slug)
(BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
u = f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
    sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-22</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
 "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
 "      </news:publication>\n      <news:publication_date>2026-12-22T12:00:00-03:00</news:publication_date>\n"
 f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
 f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
idx = sn.find("  <url>"); assert idx > 0
if u not in sn:
    sn = sn[:idx] + entrada + sn[idx:]

# ---- atualização Noite do Panetone de Turvo (item 634, mesma URL) ----
tslug = "turvo-noite-panetone-20-dezembro-salao-paroquial"
a = next(d for d in dados if d["slug"] == tslug)
ganhadores = [
 ("1º prêmio — moto elétrica", "Jerusa Luiz Scarabelot"),
 ("2º prêmio — geladeira duplex", "Ines Patel Figueredo"),
 ("3º prêmio — notebook 256 GB SSD", "Edilênia Maccarini Frezza"),
 ("4º prêmio — secadora de roupas 12 kg", "Joarez Cibien"),
 ("5º prêmio — secadora de roupas 12 kg", "Nadir Scarabelot"),
 ("6º prêmio — cervejeira 82 litros", "Cesar Marcon"),
 ("7º prêmio — máquina de lavar roupas 15 kg", "Ines Patel Figueredo"),
 ("8º prêmio — smart TV 55 polegadas", "Ivete Maria de Souza Sorato"),
 ("9º prêmio — smart TV 55 polegadas", "Daniela Mauricio Pescador"),
 ("10º prêmio — ar-condicionado 12.000 BTUs", "Edvani Bortoluzzi Sasso"),
 ("11º prêmio — bicicleta 21 marchas", "Edmilson Monteiro Bet"),
 ("12º prêmio — micro-ondas 34 litros", "Gisele Pereira Zeferino"),
 ("13º prêmio — celular smartphone 256 GB", "Valmir Bosa"),
 ("14º prêmio — forno elétrico 44 litros", "Solano Favarin"),
 ("15º prêmio — robô aspirador", "Adriana Cadorin"),
]
lista = "; ".join(f"{p}: {n}" for p, n in ganhadores) + "."
atualizacao = ("Atualização — 22/12/2026 hr12:00: o sorteio final da campanha Compre Aqui 2026, realizado no domingo (20) durante a Noite do Panetone no Salão Paroquial de Turvo, já tem os 15 ganhadores divulgados, segundo o Jarbas Vieira nesta terça-feira (22). Foram cerca de 112 mil cupons concorrendo, trocados por consumidores que compraram no comércio local e apresentaram as notas fiscais. A segunda edição da campanha, promovida pela Administração Municipal por meio da Secretaria de Indústria e Comércio (SIACO), distribuiu cerca de R$ 70 mil em premiação, com 30 prêmios em quatro sorteios entre setembro e dezembro. Os ganhadores do sorteio final foram — " + lista + " Serviço — onde: Salão Paroquial de Turvo, no encerramento do Turvo Sonhos de Natal. Quando: domingo, 20 de dezembro de 2026, com divulgação dos ganhadores nesta terça-feira (22). Como o ganhador retira o prêmio: o Portal LivreSom atualizará esta matéria assim que a Prefeitura de Turvo confirmar o prazo e o local de retirada.")
if not a["corpo"][0].startswith("Atualização — 22/12/2026 hr12:00"):
    a["corpo"].insert(0, atualizacao)
a["titulo"] = "Turvo: Compre Aqui 2026 sorteia 15 prêmios na Noite do Panetone; veja os ganhadores"
a["subtitulo"] = "Sorteio final da campanha reuniu cerca de 112 mil cupons no Salão Paroquial; moto elétrica ficou com Jerusa Luiz Scarabelot, segundo o Jarbas Vieira"
a["resumo"] = "Os 15 ganhadores do sorteio final do Compre Aqui 2026 de Turvo foram divulgados; campanha distribuiu cerca de R$ 70 mil em 30 prêmios entre setembro e dezembro"
a["fonte_nome"] = "Jarbas Vieira (22/12/2026) e Prefeitura de Turvo"
a["audio"] = tslug + "-v3.mp3"
audio(a["audio"], DEFAULT, a["titulo"] + ". " + atualizacao +
      " Por Maikon Cristian — Portal LivreSom, com informações do Jarbas Vieira e da Prefeitura de Turvo. Narração: repórter do Portal LivreSom.")
pagina = gp.render_artigo(a, dados)
g_cards = cards("🎁 Ganhadores do Compre Aqui 2026 — sorteio final de Turvo",
                [(f"🏆 {p}", n) for p, n in ganhadores])
pagina = pagina.replace("<p>Atualização — 22/12/2026 hr12:00", g_cards + "<p>Atualização — 22/12/2026 hr12:00", 1)
travas(pagina, tslug)
(BASE / "noticias" / f"{tslug}.html").write_text(pagina, encoding="utf-8")
print("pagina turvo atualizada", len(pagina))

(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
