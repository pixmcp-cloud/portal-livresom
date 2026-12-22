#!/usr/bin/env python3
"""Edição das 05h de terça, 22/12/2026 — coleta 23:21 de 21/12:
616 Sombrio PM tráfico São Francisco (nova, fonte primária @pmscsombrio),
617 AtlasIntel SC gestão mais bem avaliada (nova, números confirmados em
UOL/InfoMoney: gestão 60,8% ótimo/bom, aprovação Jorginho 69,9%, 53.488
entrevistas 05/10–18/12, margem 1–4 p.p.). Segurado: 613 (homicídio Torres/
prisões Araranguá, sem confirmação primária localizada na madrugada)."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"
POLITICA = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"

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

ARTS = [
 dict(slug="sombrio-pm-prende-homem-trafico-bairro-sao-francisco-cocaina-maconha",
  src=IMG/"media-generation-photo-realistic-news-photograp-0-7cf2e7b3-8025-48e5-864e-63341b19abdf.webp",
  titulo="PM prende homem por tráfico de drogas no bairro São Francisco, em Sombrio, e apreende cocaína e maconha",
  subtitulo="Abordagem durante patrulhamento ostensivo na noite de segunda (21) teve apoio do Canil e do cão de faro Argo; preso foi levado à Delegacia de Polícia Civil de Araranguá",
  resumo="Um homem foi preso por tráfico de drogas na noite de segunda (21), no bairro São Francisco, em Sombrio; com apoio do cão de faro Argo, a PM apreendeu 12 porções de cocaína, três pés de maconha e uma porção de maconha",
  cidade="Sombrio", cidade_key="sombrio", categoria="Polícia", categoria_key="policia", voz=PADRAO,
  alt="Policial militar com cão de faro farejando a calçada de uma rua residencial à noite, com viatura de luzes vermelhas e azuis ao fundo",
  fonte="Polícia Militar de Sombrio (21/12/2026)",
  cards=cards("🚔 Prisão no bairro São Francisco, em Sombrio", [
    ("📍 Bairro São Francisco", "Abordagem durante patrulhamento ostensivo na noite de segunda (21)"),
    ("🐕 Cão de faro Argo", "Canil apoiou a ação e localizou a droga apreendida"),
    ("💊 12 porções de cocaína", "Também foram apreendidos três pés de maconha e uma porção de maconha"),
    ("🏛️ Delegacia de Araranguá", "Preso encaminhado à Delegacia de Polícia Civil de Araranguá")]),
  marcador="Com o apoio do Canil",
  corpo=[
   "Um homem foi preso por tráfico de drogas na noite desta segunda-feira (21), no bairro São Francisco, em Sombrio, segundo a Polícia Militar. Durante patrulhamento ostensivo, a guarnição abordou o suspeito, que teria dispensado um objeto contendo porções de cocaína ao perceber a aproximação dos policiais.",
   "Com o apoio do Canil e do cão de faro Argo, foram apreendidas 12 porções de cocaína, três pés de maconha e uma porção de maconha. O homem foi preso em flagrante e encaminhado à Delegacia de Polícia Civil de Araranguá para os procedimentos cabíveis.",
   "A idade do preso e o horário exato da abordagem não foram informados pela Polícia Militar. O Portal LivreSom não divulga a identidade do suspeito e acompanha o caso, que segue para apuração da Polícia Civil.",
   "Serviço — onde: bairro São Francisco, em Sombrio, com encaminhamento à Delegacia de Polícia Civil de Araranguá. Quando: noite de segunda-feira, 21 de dezembro de 2026. Como afeta o morador: não houve interdição nem risco em andamento informado no bairro.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar de Sombrio. Narração: repórter do Portal LivreSom."]),
 dict(slug="santa-catarina-gestao-mais-bem-avaliada-brasil-atlasintel-jorginho-mello",
  src=IMG/"media-generation-photo-realistic-news-photograp-0-a0e27d04-f648-4852-8e50-ac9e7b9f4ac2.webp",
  titulo="Santa Catarina tem a gestão estadual mais bem avaliada do Brasil no ranking AtlasIntel; Jorginho Mello é o 4º governador mais aprovado",
  subtitulo="60,8% dos catarinenses consideram a gestão estadual ótima ou boa, e o estado lidera em oito das dez áreas pesquisadas; aprovação pessoal do governador é de 69,9%",
  resumo="Santa Catarina lidera a avaliação das gestões estaduais no Ranking de Governadores 2026 da AtlasIntel, com 60,8% de ótimo ou bom; Jorginho Mello aparece em 4º na aprovação pessoal, com 69,9%",
  cidade="Santa Catarina", cidade_key="regiao", categoria="Política", categoria_key="politica", voz=POLITICA,
  alt="Vista aérea de Florianópolis ao entardecer, com a ponte Hercílio Luz sobre a baía e o centro da capital catarinense ao fundo",
  fonte="Ranking de Governadores 2026 da AtlasIntel, divulgado em 21/12/2026 (repercussão da UOL e do InfoMoney)",
  cards=cards("📊 Ranking AtlasIntel 2026 — Santa Catarina", [
    ("🏆 60,8% ótimo ou bom", "Gestão estadual mais bem avaliada do Brasil, à frente do Piauí (59,6%)"),
    ("👤 Jorginho Mello: 69,9%", "4º governador mais aprovado do país, atrás de PI, GO e MT"),
    ("🥇 8 de 10 áreas", "SC lidera em saúde, educação, infraestrutura e outras cinco áreas"),
    ("🗳️ 53.488 entrevistas", "Coleta de 5 de outubro a 18 de dezembro, margem de 1 a 4 pontos por estado")]),
  marcador="Na aprovação pessoal",
  corpo=[
   "Santa Catarina tem a gestão estadual mais bem avaliada do país no Ranking de Governadores 2026 da AtlasIntel, divulgado nesta segunda-feira (21). Segundo o levantamento, 60,8% dos catarinenses consideram a gestão do governador Jorginho Mello (PL) ótima ou boa — o maior índice entre os 27 estados, à frente do Piauí, com 59,6%. O estado também lidera a avaliação em oito das dez áreas pesquisadas, entre elas saúde, educação, infraestrutura, combate à pobreza, responsabilidade fiscal, transparência, meio ambiente e impostos. Em segurança pública, Santa Catarina aparece em segundo lugar, com 67%, atrás de Goiás, com 77%.",
   "Na aprovação pessoal dos governadores, Jorginho Mello aparece em quarto lugar, com 69,9% de aprovação. O ranking é liderado por Rafael Fonteles (PT), do Piauí, com 72,6%, seguido por Daniel Vilela (MDB), de Goiás, com 71,9%, e Otaviano Pivetta (Republicanos), de Mato Grosso, com 70,5%.",
   "O levantamento ouviu 53.488 pessoas nas 27 unidades da Federação, por recrutamento digital aleatório (metodologia Atlas RDR), com coleta entre 5 de outubro e 18 de dezembro de 2026 e margem de erro de 1 a 4 pontos percentuais por estado, com nível de confiança de 95%.",
   "Serviço — onde: Santa Catarina e todo o Brasil. Quando: ranking divulgado na segunda-feira, 21 de dezembro de 2026, com coleta de outubro a dezembro. Como afeta o morador da AMESC: a avaliação mede a percepção sobre a gestão estadual que comanda a saúde, a segurança e a infraestrutura usadas todos os dias no sul do estado.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Ranking de Governadores 2026 da AtlasIntel, repercutido pela UOL e pelo InfoMoney. Narração: repórter do Portal LivreSom."]),
]

for i, a in enumerate(ARTS):
    slug = a["slug"]
    assert slug not in {d["slug"] for d in dados}, slug
    capa(slug, a["src"])
    art = {
     "slug": slug, "titulo": a["titulo"], "subtitulo": a["subtitulo"], "resumo": a["resumo"],
     "cidade": a["cidade"], "cidade_key": a["cidade_key"], "cidades_keys": [a["cidade_key"]],
     "categoria": a["categoria"], "categoria_key": a["categoria_key"],
     "data": "2026-12-22", "hora": "05:00",
     "imagem": slug + "-20261222.webp", "img_w": 1200, "img_h": 675,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "img_alt": a["alt"], "fonte_nome": a["fonte"], "fonte_url": "",
     "destaque": False, "secao": "grid", "ordem": ordem_max + (len(ARTS) - i),
     "label": f"{a['categoria']} · {a['cidade']} · 22/12, 05:00", "data_cat": "", "data_city": "",
     "autor": "Maikon Cristian", "autor_url": "/maikon.html",
     "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
     "audio": slug + ".mp3", "corpo": a["corpo"],
    }
    audio(art["audio"], a["voz"], art["titulo"] + ". " + " ".join(a["corpo"]))
    dados.insert(1 + i, art)
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1
    assert f"<p>{a['marcador']}" in pagina
    pagina = pagina.replace(f"<p>{a['marcador']}", a["cards"] + f"<p>{a['marcador']}", 1)
    pagina = pagina.replace(f"https://portal.livresom.com/images/{slug}-20261222.webp",
                            f"https://portal.livresom.com/images/{slug}-20261222-og.jpg")
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2"):
        assert marca not in pagina, (slug, marca)
    assert "portal-player-editorial" in pagina, slug
    (BASE / "noticias" / f"{slug}.html").write_text(pagina, encoding="utf-8")
    print("pagina", slug, len(pagina))
    u = f"https://portal.livresom.com/noticias/{slug}.html"
    if u not in sm:
        sm = sm.replace("</urlset>", f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-22</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>", 1)
    entrada = ("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-22T05:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx = sn.find("  <url>"); assert idx > 0
    if u not in sn:
        sn = sn[:idx] + entrada + sn[idx:]

(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(sn, encoding="utf-8")
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:5]])
