#!/usr/bin/env python3
"""Edição 16h de 16/12/2026. Sincronizada com a main b3398ce1f020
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
assert len(artigos) == 300, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-1600-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

MATERIAS = [
 {
  "slug": "casa-da-cultura-sombrio-850-alunos-21-oficinas-balanco-2026",
  "titulo": "Casa da Cultura de Sombrio atende mais de 850 alunos em 21 oficinas em 2026",
  "sub": "Balanço da Gerência Municipal de Cultura reúne música, dança, artesanato e projetos como Grupo Açor Sul, Som Voz e Harmonia e Cia Liberty",
  "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
  "categoria": "Cultura", "categoria_key": "cultura", "ordem": 182,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-094266f5-fa58-4c46-9915-41f0af6b9c1f.webp",
              "casa-cultura-aula-violao-ballet-sombrio-20261216.webp"),
  "alt": "Crianças com violões em aula de música e bailarinas na barra ao fundo em salão de casa de cultura",
  "fonte_nome": "Prefeitura de Sombrio (15/12/2026)",
  "fonte_url": "https://www.sombrio.sc.gov.br/2026/12/15/balanco-2026-casa-da-cultura-de-sombrio-atende-centenas-de-alunos-em-21-oficinas-e-fortalece-a-identidade-cultural-do-municipio/",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "A Casa da Cultura de Sombrio atendeu mais de 850 crianças, jovens e adultos ao longo de 2026, em 21 oficinas individuais e coletivas de diferentes linguagens artísticas. O balanço foi divulgado pela Prefeitura, por meio da Gerência Municipal de Cultura.",
   "Entre as atividades oferecidas estão artesanato, yoga, ballet, jazz, ritmos, aeróbica, canto e aulas de instrumentos musicais, como violão, teclado, violino, bateria, percussão, guitarra e baixo.",
   "A Casa da Cultura também mantém projetos de vivência coletiva e apresentações dentro e fora do município. O Grupo Açor Sul Catarinense, reconhecido como Ponto de Cultura desde 2003, conta com 32 integrantes e difunde as tradições açorianas pela música e pela dança. O projeto Som, Voz e Harmonia Teen e Kids reúne cerca de 50 alunos, de 7 a 17 anos, e o projeto instrumental Trilha do Tempo, desenvolvido há três anos, tem seis alunos e dois professores.",
   "A Cia Liberty de Dança atende jovens de 13 a 25 anos, representa Sombrio em festivais de Santa Catarina e do Rio Grande do Sul e participou em 2026 do Festival de Dança de Joinville. O Grupo Açor Sul e integrantes do Centro de Integração da Terceira Idade, o CITI, participaram da Festa da Cultura Açoriana de Santa Catarina, em Itapema, onde a mestra artesã sombriense Dona Pedrinha recebeu o Troféu Açorianidade.",
   "Em agosto, a 10ª Feira Tear da Leitura, realizada na Casa da Cultura, recebeu cerca de dois mil visitantes. A Gerência de Cultura atua ainda na organização das festividades municipais, nas decorações temáticas de Páscoa e Natal e nos desfiles e apresentações das celebrações. A gerente municipal de Cultura, Rosângela Garcia, destaca que a Casa da Cultura atende diferentes gerações e preserva os saberes e as tradições que fazem parte da história de Sombrio.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Sombrio. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "ponte-boca-do-pique-meleiro-65-por-cento-conclusao-2027",
  "titulo": "Ponte de Boca do Pique, em Meleiro, chega a 65% de execução e tem conclusão prevista para 2027",
  "sub": "Fundações estão 100% concluídas; estrutura preparatória vai receber o maior kit ponte da Defesa Civil estadual, em substituição às três pontes destruídas",
  "cidade": "Meleiro", "cidade_key": "meleiro", "cidades_keys": ["meleiro"],
  "categoria": "Cidades", "categoria_key": "cidades", "ordem": 181,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-df45da49-7002-476b-a6e8-c142f3348362.webp",
              "ponte-concreto-obra-rio-meleiro-20261216.webp"),
  "alt": "Guindaste amarelo içando armação sobre pilar de concreto de ponte em obra sobre rio, com mata verde nas margens",
  "fonte_nome": "Portal Litoral Sul (16/12/2026)",
  "fonte_url": "https://portallitoralsul.com.br/noticia/59979/ponte-de-boca-do-pique-chega-a-65-execucao-e-tem-conclusao-prevista-para",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "A construção da estrutura preparatória da nova ponte na comunidade de Boca do Pique, em Meleiro, alcançou 65% de execução acumulada em relação ao orçamento original da obra, conforme o boletim de medição atualizado divulgado nesta quarta-feira (16).",
   "De acordo com o boletim, o grupo de fundações está 100% concluído. Também avançam os serviços de execução dos pilares, das cortinas de contenção e das cabeceiras, etapas importantes para a continuidade da construção.",
   "A obra utiliza o maior kit ponte disponibilizado pela Secretaria de Estado da Proteção e Defesa Civil ao município. A nova estrutura está sendo construída em substituição às três antigas pontes existentes no local, que foram destruídas, e a expectativa da administração municipal é concluir e entregar a estrutura em 2027, pronta para receber o kit com estrutura de pista do Governo de Santa Catarina.",
   "O engenheiro e coordenador da Defesa Civil de Meleiro, João Francisco Nazário, o Chico, explica que a execução exige atenção às condições do rio: como a obra é realizada sobre o leito, quando o nível da água sobe os trabalhos precisam ser interrompidos, o que interfere no cronograma. As chuvas intensas e a elevação do rio, associadas aos efeitos do El Niño, já impactaram o andamento em alguns períodos.",
   "O prefeito Anderson Scarduelli, o Nino, ressaltou a importância da obra para os moradores de Boca do Pique e afirmou que a expectativa é avançar nas etapas restantes e entregar a estrutura à comunidade em 2027.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Portal Litoral Sul. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "br-101-laguna-bloqueio-total-quinta-17-noite-icamento-vigas-passarela",
  "titulo": "BR-101 Sul terá bloqueio total em Laguna na noite de quinta (17) para içamento de vigas de passarela",
  "sub": "Interdição no km 297 vai das 21h de quinta às 6h de sexta (18), com desvio pelas vias marginais nos dois sentidos; aviso vale para quem viaja ao norte a partir da AMESC",
  "cidade": "Região", "cidade_key": "regiao", "cidades_keys": [],
  "categoria": "Trânsito", "categoria_key": "transito", "ordem": 180,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-40eacf56-3f2b-4370-b660-ea372d2d89b7.webp",
              "icamento-viga-passarela-rodovia-noite-20261216.webp"),
  "alt": "Guindaste içando viga de concreto de passarela sobre rodovia duplicada à noite, com cones e carros desviando pela marginal",
  "fonte_nome": "Motiva Costeira, concessionária da BR-101 Sul (16/12/2026)",
  "fonte_url": "https://rodovias.motiva.com.br/costeira/noticias/2026/dezembro/motiva-costeira-realizara-icamento-de-vigas-de-passarela-na-br-1/",
  "voz": "avocado_v2:melody",
  "corpo": [
   "⏳ Validade deste aviso: das 21h de quinta-feira, 17/12/2026, às 6h de sexta-feira, 18/12/2026 (Motiva Costeira). Depois disso, considere encerrado e confira a atualização mais recente.",
   "Quem vai viajar pela BR-101 Sul em direção ao norte na noite desta quinta-feira (17) deve programar a viagem: a Motiva Costeira fará interdição temporária no km 297 da rodovia, em Laguna, para o içamento das vigas de uma nova passarela.",
   "A intervenção está prevista das 21h de quinta (17) até as 6h de sexta-feira (18), com bloqueio total das pistas principais nos sentidos Norte e Sul. Durante esse período, o tráfego será desviado para as respectivas vias marginais, em ambos os sentidos.",
   "A concessionária orienta os motoristas a redobrarem a atenção ao trafegar pelo trecho, respeitarem a sinalização e seguirem as orientações das equipes que estarão no local. A intervenção é necessária para garantir a segurança dos trabalhadores e dos motoristas durante os serviços e, em caso de condições climáticas não favoráveis, as atividades poderão ser remarcadas.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Motiva Costeira. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "16:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 16:00",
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
print("OK edicao 16h")
