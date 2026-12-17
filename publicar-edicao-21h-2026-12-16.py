#!/usr/bin/env python3
"""Edição 21h de 16/12/2026. Sincronizada com a main dfc4ca2eed10
(noticias.json, feed.xml, sitemap.xml, home-audio.json, LOG-MESTRE-PORTAL.md,
LOG-REGRAS-PORTAL.md, ORDEM-MESTRE-EDITORIAL.md, gerar-portal.py e
instagram/rotina-log.md iguais à main; sitemap-news.xml local já trazia a
matéria das 20:20 e é regenerado aqui). Itens da coleta: 265 (Gaivota,
Família Acolhedora), 271 (Câmara de Araranguá) e 272 (Serra do Faxinal),
conferidos nas legendas oficiais; 270 = atualização do Alalunga V na URL
original, confirmada na nota da Marinha via g1 RS. Item 273 (Criciúma)
segurado pela meta 50/10/40. Instagram em limite diário (429 às 20h, fila
pronta): matérias entram na fila, sem gerar carrossel. Capas foto-realistas
inéditas conferidas visualmente. Fonte citada em texto, sem link clicável."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 316, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-2100-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"
VOZ_POLITICA = "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"
VOZ_TRANSITO = "avocado_v2:melody"
MATERIAS = [
 {
  "slug": "balneario-gaivota-inaugura-familia-acolhedora-sexta-turimar",
  "titulo": "Balneário Gaivota inaugura o Serviço de Acolhimento em Família Acolhedora nesta sexta, no Turimar",
  "sub": "Ato aberto à população será às 14h, na Rua Espírito Santo, nº 1125; serviço garante proteção, cuidado e lar temporário para crianças e adolescentes em situação de risco",
  "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "cidades_keys": ["gaivota"],
  "categoria": "Cidade", "categoria_key": "cidade", "ordem": 198,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-4ed748f2-c85f-49e5-a359-e006769fd5f1.webp",
              "familia-acolhedora-casa-bairro-entardecer-20261216.webp"),
  "alt": "Mulher de costas segurando a mão de uma criança de mochila, chegando a uma casa simples com jardim em bairro residencial ao entardecer",
  "fonte_nome": "Prefeitura de Balneário Gaivota, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ,
  "corpo": [
   "⏳ Validade deste aviso: inauguração marcada para sexta-feira, 18/12/2026, às 14h, na Rua Espírito Santo, nº 1125, bairro Turimar, conforme a Prefeitura de Balneário Gaivota.",
   "Balneário Gaivota passa a contar com um serviço voltado a quem mais precisa de proteção. A Prefeitura, por meio da Secretaria Municipal de Assistência Social, inaugura nesta sexta-feira (18), às 14h, o Serviço de Acolhimento em Família Acolhedora, na Rua Espírito Santo, nº 1125, no bairro Turimar. Toda a população está convidada.",
   "O serviço é voltado a assegurar proteção, cuidado e um lar temporário para crianças e adolescentes que se encontram em situação de risco, enquanto a situação da família de origem é acompanhada pela rede de assistência do município.",
   "Na inauguração, a comunidade vai conhecer de perto o espaço e o funcionamento do serviço. A proposta é apresentada com os lemas “Acolher é fazer a diferença” e “Acolher também é amar”, reforçando o caráter comunitário e afetivo do acolhimento.",
   "Para o município, a entrega representa mais uma estrutura da rede de proteção social, somando-se ao trabalho da Assistência Social no atendimento a famílias em vulnerabilidade.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "paulinho-souza-reconduzido-presidencia-camara-ararangua-2027-2028",
  "titulo": "Paulinho Souza é reconduzido à presidência da Câmara de Araranguá para o biênio 2027/2028",
  "sub": "Chapa única “Araranguá Mais” recebeu 13 votos na última sessão ordinária de 2026, nesta quarta (16); posse da nova Mesa Diretora será em 4 de janeiro, às 19h",
  "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua"],
  "categoria": "Política", "categoria_key": "politica", "ordem": 197,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-152201e3-35d3-48cd-9d84-b8a0b0e07f7a.webp",
              "plenario-camara-votacao-mesa-diretora-20261216.webp"),
  "alt": "Vereadores de terno em bancada de plenário legislativo votando com as mãos levantadas, bandeiras do Brasil e de Santa Catarina ao fundo",
  "fonte_nome": "Câmara de Vereadores de Araranguá, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ_POLITICA,
  "corpo": [
   "O vereador Paulinho Souza (MDB) foi reconduzido à presidência da Câmara de Vereadores de Araranguá para o biênio 2027/2028. A eleição da nova Mesa Diretora ocorreu nesta quarta-feira (16), durante a 66ª e última sessão ordinária de 2026.",
   "A chapa única, denominada “Araranguá Mais”, recebeu 13 votos favoráveis, em votação aberta e nominal, com uma ausência, do vereador Nelson Soares, e uma abstenção, de Jorge Ghiraldo. O prefeito Cesar Cesa e o vice-prefeito Tano Costa acompanharam a sessão, que também marcou o encerramento dos trabalhos legislativos do ano e coincidiu com o aniversário de Paulinho Souza.",
   "A Mesa eleita reúne representantes de diferentes partidos: presidente Paulinho Souza (MDB), 1º vice-presidente Carlos da Funerária (Republicanos), 2º vice-presidente Neno Fontoura (PSD), 1º secretário Douglas Michels (PP) e 2º secretário Samuca (União Brasil). O entendimento entre os parlamentares prevê a alternância entre a primeira e a segunda vice-presidências, com a mudança prevista para 2028.",
   "Ao agradecer a confiança dos colegas, Paulinho destacou o compromisso de dar continuidade ao trabalho legislativo, manter o diálogo e o respeito entre os poderes e a parceria com o Executivo, buscando resultados para a comunidade e o desenvolvimento do município.",
   "A posse da nova Mesa Diretora está marcada para 4 de janeiro de 2027, às 19h, em sessão solene no Plenário Altícimo Tournier. A primeira sessão ordinária de 2027 está prevista para 1º de fevereiro.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Câmara de Vereadores de Araranguá. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "serra-do-faxinal-morro-dos-cabritos-siga-e-pare-18-dezembro-4-janeiro",
  "titulo": "Travessia do Morro dos Cabritos, na Serra do Faxinal, abre de 18 de dezembro a 4 de janeiro em sistema Siga e Pare",
  "sub": "Passagem em Praia Grande funcionará das 8h às 16h, com circulação organizada nos dois sentidos; motoristas devem respeitar a sinalização e planejar o deslocamento",
  "cidade": "Praia Grande", "cidade_key": "praia-grande", "cidades_keys": ["praia-grande"],
  "categoria": "Trânsito", "categoria_key": "transito", "ordem": 196,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-93b79231-2fae-415d-bd8e-e9a8d9266de1.webp",
              "serra-canyons-siga-e-pare-fila-carros-20261216.webp"),
  "alt": "Trabalhador de colete laranja com placa Pare/Siga em estrada de serra entre cânions verdes, com fila de carros aguardando a travessia",
  "fonte_nome": "Prefeitura de Praia Grande, comunicado oficial de 16/12/2026",
  "fonte_url": "", "voz": VOZ_TRANSITO,
  "corpo": [
   "⏳ Validade deste aviso: travessia aberta de 18/12/2026 a 04/01/2027, das 8h às 16h, em sistema Siga e Pare, conforme a Prefeitura de Praia Grande. Depois disso, considere encerrado e confira a atualização mais recente.",
   "Quem vai subir ou descer a Serra do Faxinal no fim de ano ganha uma janela de passagem. A Prefeitura de Praia Grande anunciou que a travessia do Morro dos Cabritos estará aberta ao público entre 18 de dezembro de 2026 e 4 de janeiro de 2027.",
   "Durante esse período, a passagem funcionará em sistema Siga e Pare, das 8h às 16h. A medida permite a circulação de veículos pelo trecho, com organização do fluxo nos dois sentidos, um de cada vez.",
   "Motoristas devem respeitar a sinalização e as orientações das equipes no local e planejar o deslocamento considerando os horários de funcionamento da travessia, já que fora desse período o trecho não estará liberado.",
   "A Serra do Faxinal é uma das ligações mais procuradas por moradores e visitantes entre o litoral sul catarinense e a região dos cânions, especialmente na alta temporada de verão.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Praia Grande. Narração: repórter do Portal LivreSom."]},
]

# --- Atualização Alalunga V (item 270), mesma URL/data, sem duplicar ---
alalunga = next(a for a in artigos if a["slug"] == "alalunga-v-sete-dias-15-desaparecidos-familias-ato-quinta-itajai")
assert "Atualização — 16/12/2026" not in " ".join(alalunga["corpo"])
alalunga["titulo"] = "Alalunga V: Marinha suspende as buscas pelos 15 desaparecidos após sete dias; famílias fazem ato nesta quinta em Itajaí"
alalunga["subtitulo"] = "Decisão foi anunciada no início da noite desta quarta (16), após operação com cerca de 100 militares em 16 mil km²; monitoramento por satélite e inquérito continuam"
alalunga["resumo"] = alalunga["subtitulo"][:160]
alalunga["fonte_nome"] = "Marinha do Brasil, nota de 16/12/2026, via g1 RS; Portal Norte SC (16/12/2026)"
alalunga["audio"] = alalunga["slug"] + "-v2.mp3"
atualizacao = ("Atualização — 16/12/2026, às 21h: a Marinha do Brasil anunciou, no início da noite desta quarta-feira (16), "
  "a suspensão das buscas ativas pelos 15 tripulantes desaparecidos do Alalunga V. Foram sete dias de operação ininterrupta, "
  "com cerca de 100 militares e uma área de 16 mil quilômetros quadrados percorrida. Segundo a Marinha, a decisão considera "
  "as estimativas de sobrevivência dos desaparecidos, as condições ambientais e oceanográficas da região e o esgotamento das "
  "áreas de maior probabilidade de localização, seguindo protocolos internacionais de busca e salvamento marítimo. O Aviso aos "
  "Navegantes e o monitoramento por satélite seguem em vigor, as buscas podem ser retomadas se surgirem elementos concretos e o "
  "inquérito administrativo sobre as causas do naufrágio continua. O ato das famílias nesta quinta-feira (17), às 9h, em frente "
  "à sede da Marinha em Itajaí, está mantido.")
alalunga["corpo"] = [alalunga["corpo"][0], atualizacao] + alalunga["corpo"][1:-1] + [
  "Por Maikon Cristian — Portal LivreSom, com informações da Marinha do Brasil e do Portal Norte SC. Narração: repórter do Portal LivreSom."]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "21:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 21:00",
        "data_cat": "", "data_city": "", "corpo": m["corpo"]})

slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
def gerar_audio(slug, titulo, corpo, voz, destino):
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (titulo + ". " + " ".join(corpo)).replace("Maikon", "Máikon")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", voz],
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
    return dur

for m, nova in zip(MATERIAS, novas):
    slug = m["slug"]; destino = BASE / "audios" / f"{slug}.mp3"
    dur = gerar_audio(slug, m["titulo"], m["corpo"], m["voz"], destino)
    home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
    html = gp.render_artigo(nova, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
    (BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")

destino = BASE / "audios" / alalunga["audio"]
dur = gerar_audio(alalunga["slug"], alalunga["titulo"], alalunga["corpo"], VOZ, destino)
home[alalunga["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{alalunga['audio']}"}
html = gp.render_artigo(alalunga, artigos)
assert html.count('name="portal:audio"') == 1 and alalunga["audio"] in html
(BASE / "noticias" / f"{alalunga['slug']}.html").write_text(html, encoding="utf-8")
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
print("OK edicao 21h")
