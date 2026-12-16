#!/usr/bin/env python3
"""Edição 13h de 16/12/2026: primeira edição regional após o
descongelamento (GPT terminou, repasse 12:36). Sincronizada com a
main 1457983bcc0e. Varredura dos 17 municípios, Sombrio e Balneário
Gaivota primeiro, sem fato novo local além do já publicado (balanço
de Esporte de Sombrio e fiscalização de verão de Torres já saíram em
15/12 — duplicidade evitada). Publica: alerta MetSul/James Hansen
sobre o Super El Niño (guardado pelo Maikon às 12:08), vitória
judicial dos médicos do Hospital Regional de Araranguá (SIMESC,
16/12) e eleição de Geovana Benedet Zanette presidente da Câmara de
Criciúma para 2027 (15/12, confirmada em fonte textual). Capas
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
assert len(artigos) == 289, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome, crop=None):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-1300-20261216" / raw).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

MATERIAS = [
 {
  "slug": "super-el-nino-james-hansen-alerta-2026-ano-mais-quente-metsul",
  "titulo": "Super El Niño não é só natural e 2026 pode ser o ano mais quente já registrado, alerta James Hansen",
  "sub": "Análise do climatologista da Universidade Columbia, divulgada pela MetSul Meteorologia, aponta oceanos mais aquecidos e maior potencial para tempestades, chuvas extremas e inundações; 2027 poderá superar a marca",
  "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
  "categoria": "Clima", "categoria_key": "clima", "ordem": 170,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-28f7927d-f0f5-4a65-8f89-f84b1b82f71e.webp",
              "praia-verao-calor-multidao-mar-20261216.webp", crop=(620, 0, 1200, 800)),
  "alt": "Praia movimentada em dia de verão com guarda-sóis, banhistas e mar azul sob céu com nuvens",
  "fonte_nome": "MetSul Meteorologia (16/12/2026)",
  "fonte_url": "https://metsul.com/2026-12-16-el-nino-clima-james-hansen/",
  "voz": "avocado_v2:vdc_5723",
  "corpo": [
   "O atual Super El Niño não é apenas um fenômeno natural: ele estaria sendo intensificado pelo aquecimento global provocado pelas atividades humanas. O alerta é do climatologista James Hansen, da Universidade Columbia, em análise divulgada nesta quarta-feira (16) pela MetSul Meteorologia. Segundo Hansen, 2026 deverá ser o ano mais quente já registrado e 2027 poderá superar a marca, com oceanos mais aquecidos e maior potencial para tempestades, chuvas extremas e inundações.",
   "O trabalho, assinado por Hansen e pelos pesquisadores Pushker Kharecha, Dylan Morgan e Jasen Vest, sustenta que o episódio atual, de intensidade excepcional, tem características que a maioria dos modelos climáticos não explica adequadamente. Na avaliação dos autores, a intensidade do aquecimento resulta da combinação do El Niño, fenômeno natural, com um planeta que acumula energia em excesso por efeito das emissões de gases de efeito estufa.",
   "Hansen considera que os modelos podem estar subestimando a velocidade do aquecimento global e a sensibilidade do sistema climático. Enquanto muitos modelos trabalham com sensibilidade próxima de 3°C para a duplicação do dióxido de carbono, ele considera mais realista uma faixa entre 4°C e 4,5°C. O pesquisador também aponta que a velocidade de crescimento do forçamento climático líquido praticamente dobrou nos últimos 10 a 15 anos.",
   "Pelos dados do Instituto Goddard de Estudos Espaciais da Nasa, o GISS, analisados na pesquisa, os registros acumulados até novembro já haviam ultrapassado o resultado de 2024, até então o ano mais quente da série instrumental, com anomalia de aproximadamente 2°C em novembro em relação à referência de 1880 a 1920. A média de setembro a novembro ficou próxima de 1,8°C na mesma referência.",
   "O desequilíbrio energético da Terra, segundo Hansen, supera 1 watt por metro quadrado em média global: o planeta recebe mais energia do que consegue devolver ao espaço, acumulando calor principalmente nos oceanos. Com a superfície do mar mais quente, aumenta a evaporação e o vapor de água disponível na atmosfera, ingrediente fundamental para tempestades e episódios de chuva intensa, inclusive longe do Pacífico equatorial. Para o litoral sul catarinense, o recado prático é acompanhar os boletins da Defesa Civil e dos serviços de meteorologia durante a temporada de verão.",
   "Por Maikon Cristian — Portal LivreSom, com informações da MetSul Meteorologia. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "medicos-hospital-regional-ararangua-vitoria-judicial-fgts-multas-simesc",
  "titulo": "Médicos do Hospital Regional de Araranguá garantem na Justiça indenização de 40% do FGTS e multas trabalhistas",
  "sub": "Ação coletiva do SIMESC, ajuizada em 2018 após o fim do contrato de gestão da SPDM, está em fase de execução, com cálculos homologados e execução coletiva autorizada desde 2024",
  "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua"],
  "categoria": "Saúde", "categoria_key": "saude", "ordem": 169,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-d7303139-8d8f-4cb7-b359-a0cfee66935a.webp",
              "medicos-jaleco-corredor-hospital-20261216.webp"),
  "alt": "Médicos de jaleco branco conversando em corredor de hospital, um deles com prancheta nas mãos",
  "fonte_nome": "SIMESC — Sindicato dos Médicos do Estado de Santa Catarina (16/12/2026)",
  "fonte_url": "https://www.simesc.org.br/noticias/detalhes.aspx?noticia=84596",
  "voz": "avocado_v2:qvd_03311",
  "corpo": [
   "Os médicos que atuaram no Hospital Regional de Araranguá durante a gestão da Associação Paulista para o Desenvolvimento da Medicina, a SPDM, têm assegurado na Justiça o direito à indenização de 40% sobre o FGTS e às multas trabalhistas previstas nos artigos 467 e 477 da CLT. A conquista da Assessoria Jurídica Trabalhista do Sindicato dos Médicos do Estado de Santa Catarina, o SIMESC, foi divulgada nesta quarta-feira (16).",
   "A ação coletiva foi ajuizada pelo sindicato em fevereiro de 2018, após o encerramento do contrato de gestão hospitalar, quando médicos tiveram os contratos de trabalho rescindidos sem o pagamento integral dos direitos trabalhistas. A decisão favorável transitou em julgado em 2023 e, em 2024, o SIMESC conquistou também o direito de promover coletivamente a execução dos créditos, sem que cada profissional precise ingressar com uma nova ação individual.",
   "O processo está em fase de execução, com os cálculos já homologados judicialmente e discussão recursal sobre os critérios de apuração dos valores. Segundo o assessor jurídico do SIMESC, o advogado trabalhista Alberto Gonçalves Jr., a execução conduzida pelo próprio sindicato evita que cada médico tenha de entrar com uma nova ação, e o trabalho agora é garantir o efetivo recebimento dos valores.",
   "O diretor jurídico do SIMESC, Mahmud Khalil Zardeh, atribuiu a conquista à organização da categoria médica e à estrutura jurídica mantida pela entidade. A assessoria trabalhista do sindicato segue acompanhando o processo e orientando os médicos beneficiados pela ação.",
   "Por Maikon Cristian — Portal LivreSom, com informações do SIMESC. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "geovana-benedet-zanette-presidente-camara-criciuma-2027-mesa-diretora",
  "titulo": "Geovana Benedet Zanette é eleita presidente da Câmara de Criciúma para 2027",
  "sub": "Chapa da vereadora do PSD venceu por 12 votos a 4 a candidatura de Obadias Benones (PL); posse da nova Mesa Diretora está prevista para 1º de janeiro de 2027",
  "cidade": "Criciúma", "cidade_key": "criciuma", "cidades_keys": ["criciuma"],
  "categoria": "Política", "categoria_key": "politica", "ordem": 168,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-19feeebd-fb85-42ff-b131-f4a8c66192aa.webp",
              "plenario-camara-municipal-votacao-20261216.webp"),
  "alt": "Plenário de câmara municipal durante votação, com vereadores de mão levantada e mesa diretora ao fundo",
  "fonte_nome": "SCTODODIA (16/12/2026)",
  "fonte_url": "https://sctd.com.br/politica/camara-de-criciuma-elege-nova-presidente-para-2027-veja-quem-assume/",
  "voz": "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
  "corpo": [
   "A vereadora Geovana Benedet Zanette, do PSD, foi eleita presidente da Câmara de Vereadores de Criciúma para 2027. A votação ocorreu na terça-feira (15) e a chapa liderada por ela recebeu 12 votos favoráveis, contra quatro da candidatura encabeçada por Obadias Benones, do PL.",
   "A nova Mesa Diretora terá Daniel Cipriano, do PSDB, como vice-presidente, Neri Xavier dos Santos, do União, como primeiro-secretário, e Valdeci Bittencourt, o Amaral, do PSD, como segundo-secretário.",
   "Após a eleição, Geovana agradeceu o apoio dos parlamentares e destacou que pretende dar continuidade aos projetos em andamento, acompanhar as melhorias na estrutura do Legislativo, incluindo a nova sede, e ampliar a participação da comunidade nas atividades da Câmara.",
   "A posse dos integrantes eleitos está prevista para 1º de janeiro de 2027, em horário que ainda será definido. A Mesa Diretora será responsável pela condução dos trabalhos administrativos e legislativos da Casa durante o próximo ano.",
   "Por Maikon Cristian — Portal LivreSom, com informações do SCTODODIA. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "13:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 13:00",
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
print("OK edicao 13h")
