#!/usr/bin/env python3
"""Edição 17h de 16/12/2026. Sincronizada com a main 31d87272b942
(noticias.json/feed/home-audio/sitemaps iguais à main; Log Mestre
sincronizado da main antes da edição). Varredura dos 17 municípios,
Sombrio e Balneário Gaivota primeiro: sem fato novo da tarde em
Sombrio/Gaivota além dos balanços já publicados; entra o balanço da
Casa da Cultura de Sombrio (Prefeitura, 15/12), a ponte de Boca do
Pique em Meleiro a 65% (Portal Litoral Sul, 16/12 11h, coleta item
249) e o bloqueio da BR-101 em Laguna na noite de quinta 17
(Motiva Costeira, coleta item 250, com validade). Capas
foto-realistas inéditas conferidas visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 303, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-1700-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

MATERIAS = [
 {
  "slug": "alesc-praia-grande-capital-canyons-balonismo-morro-grande-paleotocas",
  "titulo": "Alesc aprova Praia Grande como Capital dos Canyons e do Balonismo e Morro Grande como Capital das Paleotocas",
  "sub": "Projetos aprovados na última sessão do ano ampliam o título de Praia Grande, de 2004, e reconhecem os geossítios de Morro Grande; textos seguem para sanção do governador",
  "cidade": "Praia Grande", "cidade_key": "praia-grande", "cidades_keys": ["praia-grande", "morro-grande"],
  "categoria": "Política", "categoria_key": "politica", "ordem": 185,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-29a3c371-0ff6-41d5-a497-4104f4b06670.webp",
              "canion-balao-amanhecer-praia-grande-20261216.webp"),
  "alt": "Balão colorido sobre cânion verde com cachoeira e rio ao amanhecer",
  "fonte_nome": "Assembleia Legislativa de Santa Catarina (Alesc, 16/12/2026)",
  "fonte_url": "https://www.alesc.sc.gov.br/agencia/noticia/propostas-aprovadas-reconhecem-manifestacoes-culturais-protegem-tradicoes-e-valorizam-potencialidades-turisticas-de-sc/",
  "voz": "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
  "corpo": [
   "A Assembleia Legislativa de Santa Catarina aprovou, na última sessão do ano, o reconhecimento de Praia Grande como Capital Catarinense dos Canyons e do Balonismo e de Morro Grande como Capital Catarinense das Paleotocas. As duas propostas seguem agora para a sanção do governador do Estado.",
   "O Projeto de Lei 0681/2026, do deputado Carlos Humberto, amplia a denominação já atribuída a Praia Grande como Capital Catarinense dos Canyons, título instituído em 2004, e incorpora o balonismo à identidade turística do município. Praia Grande é uma das principais portas de acesso aos parques nacionais de Aparados da Serra e da Serra Geral e atrai visitantes pelas paisagens dos cânions e pelo turismo de natureza e aventura; o balonismo, segundo a Alesc, consolidou-se como um dos atrativos que projetam o município nacionalmente.",
   "Na mesma sessão, o Projeto de Lei 0703/2026, do deputado José Milton Scheffer, denominou Morro Grande como Capital Catarinense das Paleotocas. Integrante do Geoparque Mundial da UNESCO Caminhos dos Cânions do Sul, o município abriga registros da megafauna pré-histórica, com destaque para as Paleotocas das Três Barras e a Paleotoca da Aparência, estruturas subterrâneas escavadas por animais pré-históricos e importantes geossítios para pesquisas sobre a história geológica e paleontológica da região.",
   "A Alesc cita ainda, entre as referências do patrimônio de Morro Grande, as atividades do Museu da Terra e da Cultura e a realização, em novembro de 2026, do Encontro Regional de Paleontologia dos Estados do Paraná e Santa Catarina. Com as aprovações, a Assembleia encerrou o ano legislativo contemplando cultura, tradições e potencialidades turísticas catarinenses.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Assembleia Legislativa de Santa Catarina. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "direito-ulbra-torres-21-por-cento-melhores-enade-2025-18-rs",
  "titulo": "Direito da Ulbra Torres fica entre os 21% mais bem avaliados do país no Enade 2025",
  "sub": "Curso ocupou a 18ª posição no Rio Grande do Sul entre 1.439 cursos avaliados; Administração e Psicologia também tiveram conceito 4",
  "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
  "categoria": "Educação", "categoria_key": "educacao", "ordem": 184,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-0378bf9c-7572-4707-b7b9-dbd3e0e87ae6.webp",
              "estudantes-direito-livros-universidade-torres-20261216.webp"),
  "alt": "Estudantes universitários com livros de Direito comemorando em frente a prédio de universidade",
  "fonte_nome": "Ulbra Torres (14/12/2026)",
  "fonte_url": "https://www.ulbra.br/torres/imprensa/noticia/33861/direito-da-ulbra-torres-fica-a-frente-de-quase-80-dos-cursos-do-pais",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "O curso de Direito da Ulbra Torres ficou entre os 21% mais bem avaliados do país no Enade 2025, o Exame Nacional de Desempenho dos Estudantes. Entre os 1.439 cursos de Direito avaliados no Brasil, o curso ocupou a 18ª posição no Rio Grande do Sul, em resultado da prova feita por 44 estudantes concluintes do campus.",
   "Administração e Psicologia também tiveram conceito 4, numa escala de 1 a 5. Com isso, a Ulbra Torres alcançou conceito 4 em todos os cursos avaliados nesta edição do exame, aplicado pelo Inep, órgão ligado ao Ministério da Educação, a estudantes no fim da graduação.",
   "A diretora da unidade, Francele Moreira Morisco, celebrou o desempenho e afirmou que o resultado demonstra a qualidade do trabalho das equipes, destacando o Direito entre os 21% melhores do Brasil e na 18ª posição gaúcha.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Ulbra Torres. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "santa-rosa-do-sul-ponto-facultativo-24-31-dezembro-decreto-188",
  "titulo": "Santa Rosa do Sul decreta ponto facultativo nas repartições municipais em 24 e 31 de dezembro",
  "sub": "Decreto nº 188, de 14 de dezembro, vale para as vésperas de Natal e de Ano Novo, ambas numa quinta-feira",
  "cidade": "Santa Rosa do Sul", "cidade_key": "santa-rosa-do-sul", "cidades_keys": ["santa-rosa-do-sul"],
  "categoria": "Cidades", "categoria_key": "cidades", "ordem": 183,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-4120f987-4be4-498e-9837-cd3a04341d69.webp",
              "prefeitura-decoracao-natal-entardecer-20261216.webp"),
  "alt": "Fachada de prefeitura de cidade pequena decorada com guirlandas e luzes de Natal ao entardecer",
  "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina, Decreto nº 188/2026 (14/12/2026)",
  "fonte_url": "https://staticdom.consorciociga.gov.br/?r=pesquisa/entidade&id=234&data=2026-12-14",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "⏳ Validade deste aviso: dias 24 e 31 de dezembro de 2026, vésperas de Natal e de Ano Novo (Decreto nº 188/2026, Prefeitura de Santa Rosa do Sul). Depois disso, considere encerrado.",
   "A Prefeitura de Santa Rosa do Sul decretou ponto facultativo em todas as repartições públicas municipais nos dias 24 e 31 de dezembro de 2026. As duas datas caem numa quinta-feira e são, respectivamente, as vésperas de Natal e de Ano Novo.",
   "A medida consta do Decreto nº 188, de 14 de dezembro de 2026, publicado no Diário Oficial dos Municípios de Santa Catarina. Quem precisar de atendimento municipal deve se programar para os dias úteis anteriores às vésperas.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "17:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 17:00",
        "data_cat": "", "data_city": "", "corpo": m["corpo"]})

slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for m, nova in zip(MATERIAS, novas):
    slug = m["slug"]; destino = BASE / "audios" / f"{slug}.mp3"
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (m["titulo"] + ". " + " ".join(m["corpo"])).replace("Maikon", "Máikon")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", m["voz"]],
                           input=texto, capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", slug, x.stdout.strip()[:300], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
    html = gp.render_artigo(nova, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
    (BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|maikon|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 17h")
