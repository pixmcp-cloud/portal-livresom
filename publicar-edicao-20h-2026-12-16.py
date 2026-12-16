#!/usr/bin/env python3
"""Edição 20h de 16/12/2026. Sincronizada com a main 747ad7baa47e
(noticias.json, feed.xml, sitemap.xml, sitemap-news.xml, home-audio.json,
LOG-MESTRE-PORTAL.md, LOG-REGRAS-PORTAL.md, ORDEM-MESTRE-EDITORIAL.md e
gerar-portal.py iguais à main; instagram/rotina-log.md sincronizado da
main antes da edição). Itens 257-260 da coleta (varredura Instagram
AMESC das 19:18), conferidos nas legendas oficiais: Sombrio Saneamento
(água), Prefeitura de Balneário Gaivota (posto de guarda-vidas) e
Polícia Civil de Araranguá (falsos roubos e incineração). Itens 261
(Câmara da Gaivota) e 263 (vespas) seguem em apuração, sem confirmação
primária nesta hora. Capas foto-realistas inéditas conferidas
visualmente. Fonte citada em texto, sem link clicável (ordem de 16/12)."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 311, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-2000-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"
MATERIAS = [
 {
  "slug": "sombrio-agua-pressao-reduzida-bairros-quinta-sexta-melhorias-rede",
  "titulo": "Moradores de quatro bairros de Sombrio podem ficar sem água entre quinta à noite e sexta de manhã",
  "sub": "Melhorias na rede de distribuição reduzem a pressão a partir das 18h de quinta (17), com possibilidade de falta de água a partir das 23h; normalização prevista até as 8h de sexta (18)",
  "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio"],
  "categoria": "Serviço", "categoria_key": "servico", "ordem": 194,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-3299e8bd-fd18-4501-8563-7e66daf18321.webp",
              "equipe-saneamento-obra-noturna-rede-agua-20261216.webp"),
  "alt": "Equipe de saneamento trabalhando à noite em escavação com tubulação de água exposta, cones e caminhão de serviço",
  "fonte_nome": "Sombrio Saneamento, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "⏳ Validade deste aviso: das 18h de quinta-feira (17/12/2026) às 8h de sexta-feira (18/12/2026), conforme a Sombrio Saneamento. Depois disso, considere encerrado e confira a atualização mais recente.",
   "Moradores dos bairros São José, Nova Brasília, Januária e Nova Guarita (margem oeste), em Sombrio, devem se preparar para uma noite de torneira fraca. A Sombrio Saneamento informou que, por causa de melhorias nas redes de distribuição, a pressão da água pode cair a partir das 18h desta quinta-feira (17), com possibilidade de falta de água a partir das 23h.",
   "A previsão da concessionária é concluir os trabalhos e normalizar o abastecimento de forma gradual até as 8h de sexta-feira (18). A equipe vai trabalhar durante a madrugada justamente para reduzir o transtorno para a população.",
   "Quem mora nos bairros afetados deve reservar água para o período e usar o que tiver de forma consciente, principalmente quem não tem caixa d'água. A orientação vale também para o comércio e para quem depende de água para trabalhar na sexta de manhã cedo.",
   "Durante a obra, haverá ainda bloqueio parcial da via lateral da BR-101, no cruzamento com a Rua Zeferino Alves, no bairro São José. Motoristas que passam pelo trecho à noite devem redobrar a atenção à sinalização.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Sombrio Saneamento. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro",
  "titulo": "Novo Posto de Guarda-Vidas Central de Balneário Gaivota será entregue no dia 22 de dezembro",
  "sub": "Entrega das chaves está marcada para as 10h, na Avenida Beira-Mar, no Centro; estrutura de 160 m² tem sala de observação elevada com vista panorâmica da areia e do mar",
  "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
  "categoria": "Cidade", "categoria_key": "cidade", "ordem": 193,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-36eaf822-7b90-4cf4-9f47-b67b59a65f71.webp",
              "posto-guarda-vidas-beira-mar-amanhecer-20261216.webp"),
  "alt": "Posto de guarda-vidas moderno de dois andares com sala de observação envidraçada na beira-mar, guarda-vidas de vermelho e amarelo na areia",
  "fonte_nome": "Prefeitura de Balneário Gaivota, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "⏳ Validade deste aviso: entrega marcada para segunda-feira, 22/12/2026, às 10h, na Avenida Beira-Mar, Centro, conforme a Prefeitura de Balneário Gaivota.",
   "Balneário Gaivota ganha um reforço importante para a temporada de verão: a entrega das chaves do novo Posto de Guarda-Vidas Central já tem data marcada, no dia 22 de dezembro, às 10h, na Avenida Beira-Mar, no Centro.",
   "Com 160 metros quadrados de área construída, a estrutura foi planejada para dar melhores condições de trabalho às equipes de salvamento e mais agilidade no atendimento aos banhistas, justamente no trecho mais movimentado da orla.",
   "Um dos destaques do novo posto é a sala de observação elevada, com visão panorâmica da faixa de areia e do mar. É de lá que os guarda-vidas acompanham o movimento na água, identificam pontos de risco e acionam o resgate com mais rapidez.",
   "A conclusão da obra reforça a segurança e a infraestrutura da orla de Balneário Gaivota para a alta temporada, quando a cidade recebe milhares de moradores e visitantes. Para quem vai à praia, a orientação segue a mesma: procurar os trechos guarnecidos e respeitar as bandeiras de sinalização.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "dic-ararangua-falsos-roubos-fraudes-bancos-seguradoras-arroio-do-silva",
  "titulo": "Esquema de falsos roubos contra bancos e seguradoras passaria de R$ 500 mil, aponta investigação da DIC de Araranguá",
  "sub": "Seis mandados de busca foram cumpridos nesta quarta (16) em Balneário Arroio do Silva; um investigado de 47 anos foi preso em flagrante com revólver de numeração suprimida",
  "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
  "cidades_keys": ["arroio-do-silva", "ararangua"],
  "categoria": "Polícia", "categoria_key": "policia", "ordem": 192,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-cf07a11d-10ac-4420-a9d6-eb4517f37919.webp",
              "operacao-policial-busca-rua-residencial-20261216.webp"),
  "alt": "Policiais de colete escuro cumprindo mandados de busca em rua residencial, com viatura ao fundo",
  "fonte_nome": "Polícia Civil de Santa Catarina, DIC de Araranguá (16/12/2026)",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "A Polícia Civil cumpriu, na manhã desta quarta-feira (16), seis mandados de busca e apreensão em Balneário Arroio do Silva contra seis investigados por crimes patrimoniais. Segundo a Divisão de Investigação Criminal (DIC) de Araranguá, o grupo registrava falsos roubos para pedir indenizações indevidas a bancos e seguradoras.",
   "A investigação começou quando os policiais perceberam uma quantidade incomum de boletins de ocorrência de roubos e extorsões, registrados principalmente pela Delegacia Eletrônica, com supostas vítimas recorrentes e relatos muito parecidos.",
   "De acordo com a Polícia Civil, o esquema teria rendido mais de R$ 500 mil, com o registro de mais de 100 falsos boletins de ocorrência. Durante as buscas desta quarta, foram apreendidos aparelhos celulares e documentos.",
   "Um dos investigados, de 47 anos, foi preso em flagrante pela posse de um revólver calibre 32, com numeração suprimida e municiado com dois cartuchos. Os seis investigados devem ser indiciados por associação criminosa e estelionato; eles são investigados e não há condenação.",
   "Participaram da operação policiais da DIC de Araranguá e das delegacias de Meleiro, Araranguá e Balneário Arroio do Silva. As investigações continuam para identificar outros envolvidos, esclarecer o caminho do dinheiro e recuperar valores obtidos de forma ilegal.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Civil. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "policia-civil-ararangua-incinera-1-5-tonelada-drogas-sangao",
  "titulo": "Polícia Civil de Araranguá incinera uma tonelada e meia de drogas apreendidas",
  "sub": "Maconha e cocaína foram destruídas nesta quarta (16) nos fornos de uma indústria cerâmica em Sangão, com transporte em caminhão basculante cedido pelo município",
  "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua"],
  "categoria": "Polícia", "categoria_key": "policia", "ordem": 191,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-554f597b-20a2-4618-9fdb-21f2fec213cc.webp",
              "incineracao-drogas-forno-ceramica-policia-20261216.webp"),
  "alt": "Forno de cerâmica em chamas durante incineração de pacotes apreendidos, acompanhada por policiais civis e caminhão basculante",
  "fonte_nome": "Polícia Civil de Santa Catarina, Central de Plantão Policial de Araranguá (16/12/2026)",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "Cerca de uma tonelada e meia de drogas apreendidas foi destruída nesta quarta-feira (16) pela Polícia Civil de Araranguá. A incineração, coordenada pelo delegado Jorge Ghiraldo, foi feita pela Central de Plantão Policial (CPP) do município.",
   "Entre os entorpecentes destruídos havia maconha e cocaína, provenientes de apreensões realizadas pelas forças de segurança. O material foi levado para uma indústria cerâmica em Sangão, que disponibilizou os fornos para o procedimento.",
   "Para o transporte da carga, a Polícia Civil contou com o apoio do município, que cedeu um caminhão basculante. A destruição encerra o ciclo das apreensões e impede que a droga volte a circular.",
   "A incineração é a etapa final do trabalho de combate ao tráfico: depois de apreendida, periciada e liberada pela Justiça, a droga é queimada sob acompanhamento policial, com registro de todo o procedimento.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Civil. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "20:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 20:00",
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
print("OK edicao 20h")
