#!/usr/bin/env python3
"""Edição 15h de 16/12/2026. Sincronizada com a main 32badc8b703b
(arquivos editoriais iguais à main). Varredura dos 17 municípios,
Sombrio e Balneário Gaivota primeiro. Publica: Celesc reforça rede do
litoral Sul com viaturas para Gaivota e Arroio do Silva (Diário O
Município/Celesc 16/12), aviso do INMET de tempestade para sábado 19/12
e Torres sede de etapa da WSL em 2027 (Prefeitura de Torres 16/12).
Itens 247/248 da coleta (Criciúma) segurados pela meta 50/10/40.
Capas foto-realistas inéditas conferidas visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 297, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-1500-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

MATERIAS = [
 {
  "slug": "celesc-reforca-rede-litoral-sul-verao-viaturas-gaivota-arroio-silva",
  "titulo": "Celesc reforça rede elétrica do litoral Sul para o verão, com viaturas novas para Gaivota e Arroio do Silva",
  "sub": "Investimento passa de R$ 13 milhões nas regionais de Criciúma e Tubarão; equipes de Sombrio, Araranguá e Criciúma atuarão integradas durante a temporada",
  "cidade": "Balneário Gaivota", "cidade_key": "gaivota",
  "cidades_keys": ["gaivota", "arroio-do-silva", "sombrio", "ararangua"],
  "categoria": "Cidades", "categoria_key": "cidades", "ordem": 178,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-3cc57c26-67b2-406f-9292-44571f281942.webp",
              "eletricista-rede-balneario-litoral-sul-20261216.webp"),
  "alt": "Eletricista em cesta aérea trabalhando em poste da rede elétrica em rua de balneário, com casas e o mar ao fundo",
  "fonte_nome": "Diário O Município, com informações da Celesc (16/12/2026)",
  "fonte_url": "https://diarioomunicipio.com.br/geral/video-com-investimentos-de-mais-de-r-13-milhoes-celesc-reforca-rede-eletrica-do-litoral-sul-para-a-temporada-de-verao-200994",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "A Celesc está reforçando a operação, a manutenção e a infraestrutura da rede elétrica no litoral Sul de Santa Catarina para a temporada de verão, com investimentos superiores a R$ 13 milhões nas regiões atendidas pelas regionais de Criciúma e Tubarão. O planejamento concentra esforços nos municípios litorâneos e nos circuitos que abastecem os balneários, onde o aumento da população e da demanda por energia é mais expressivo nos meses de calor.",
   "Para ampliar a resposta às ocorrências, a companhia prevê aumento de 10% no efetivo de eletricistas próprios e de 33% nas equipes terceirizadas da região litorânea atendida pela Regional Criciúma. A operação contará com três equipes adicionais, chegando a seis equipes extras durante as festas de fim de ano. Duas novas viaturas serão destinadas aos atendimentos de Balneário Gaivota e Balneário Arroio do Silva, além do reforço de equipes de manutenção pesada.",
   "Durante toda a temporada, as equipes das regionais de Criciúma, Araranguá e Sombrio também atuarão de forma integrada, compartilhando profissionais, veículos e equipamentos entre as cidades do extremo sul catarinense.",
   "A preparação inclui ainda inspeções termográficas e correção de pontos quentes em mais de 100 quilômetros de alimentadores e redes das regiões litorâneas, substituições de postes, chaves e transformadores, poda e roçada nos sete alimentadores que abastecem as praias e a instalação de oito novos religadores automáticos, equipamentos que isolam trechos com defeito e agilizam a recomposição do fornecimento.",
   "Em caso de falta de energia, o morador e o turista podem registrar a ocorrência pelos canais oficiais da Celesc: WhatsApp (48) 9986-0196, aplicativo gratuito para Android e iOS, agência web em celesc.com.br e emergências 24 horas pelo 0800 048 0196, com ligação gratuita.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Celesc. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "inmet-aviso-tempestade-sabado-19-dezembro-sombrio-gaivota-litoral-sul",
  "titulo": "INMET emite aviso de tempestade para sábado (19) em Sombrio, Balneário Gaivota e todo o litoral Sul",
  "sub": "Aviso de perigo potencial vale da meia-noite às 23h59 de sábado, com chuva de até 50 milímetros no dia, ventos de 40 a 60 km/h e possibilidade de granizo",
  "cidade": "Sombrio", "cidade_key": "sombrio",
  "cidades_keys": ["sombrio", "gaivota"],
  "categoria": "Clima", "categoria_key": "clima", "ordem": 177,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-d76429ed-4157-4c2c-92d3-0bd8df829c11.webp",
              "temporal-nuvens-escuras-orla-litoral-sul-20261216.webp"),
  "alt": "Nuvens escuras de tempestade sobre praia do litoral, com mar agitado e coqueiros dobrados pelo vento no calçadão",
  "fonte_nome": "Instituto Nacional de Meteorologia — INMET (aviso de tempestade, perigo potencial, para 19/12/2026)",
  "fonte_url": "https://radaralerta.com.br/clima/aviso-tempestade-perigo-potencial-mg-ms-pr-rj-19-12-2026-56721/",
  "voz": "avocado_v2:vdc_5723",
  "corpo": [
   "⏳ Validade deste aviso: sábado, 19/12/2026, das 00h00 às 23h59 (INMET, aviso de tempestade com grau de severidade perigo potencial). Depois disso, considere encerrado e confira a atualização mais recente.",
   "O Instituto Nacional de Meteorologia, o INMET, emitiu aviso de tempestade com grau de severidade de perigo potencial para este sábado (19), abrangendo Sombrio, Balneário Gaivota e os demais municípios do litoral Sul catarinense. O aviso vale da meia-noite às 23h59 de sábado.",
   "Segundo o INMET, há previsão de chuva entre 20 e 30 milímetros por hora ou até 50 milímetros no dia, ventos intensos de 40 a 60 quilômetros por hora e queda de granizo. O risco é considerado baixo para corte de energia elétrica, estragos em plantações, queda de galhos de árvores e alagamentos.",
   "A Defesa Civil de Santa Catarina também indica tempo instável entre sábado (19) e domingo (20), com condições para temporais isolados e chuva pontualmente intensa, especialmente entre as tardes e noites, por causa do calor, da umidade e das instabilidades na atmosfera.",
   "Em caso de rajadas de vento, a orientação é não se abrigar debaixo de árvores, pelo risco de queda e descargas elétricas, e não estacionar veículos próximos a torres de transmissão e placas de propaganda. Emergências: Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193.",
   "Por Maikon Cristian — Portal LivreSom, com informações do INMET e da Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "torres-sede-etapa-wsl-circuito-banco-brasil-surfe-2027",
  "titulo": "Torres vai sediar etapa da WSL no Circuito Banco do Brasil de Surfe 2027",
  "sub": "Prefeitura assinou carta acordo com a World Surf League e a Federação Gaúcha de Surf; etapa vale pelo Qualifying Series, a divisão de acesso da liga mundial",
  "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
  "categoria": "Esporte", "categoria_key": "esporte", "ordem": 176,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-9f9e3192-8d40-423f-932c-9f326d827137.webp",
              "surfista-onda-verde-falesias-torres-20261216.webp"),
  "alt": "Surfista em onda verde com falésias rochosas ao fundo em praia de Torres",
  "fonte_nome": "Prefeitura de Torres/RS (16/12/2026)",
  "fonte_url": "https://torres.rs.gov.br/2026/12/16/esporte-e-turismo-em-alta-torres-vai-sediar-etapa-da-wsl-no-circuito-banco-do-brasil-de-surfe-2027/",
  "voz": "avocado_v2:vdc_13210_pt_br",
  "corpo": [
   "Torres será cidade-sede de uma etapa da World Surf League, a WSL, em 2027. O prefeito Delci Dimer, o vice-prefeito André Pozzi, o secretário municipal de Turismo, Gabriel de Mello, e o secretário municipal da Cultura e do Esporte, Gilberto Thumé Beier, assinaram a Carta Acordo de Intenções e Compromissos para a realização da etapa Torres/RS do Circuito Banco do Brasil de Surfe 2027, promovida pela WSL. O ato contou com o tour manager da liga, Marcel Miranda, e os representantes da Federação Gaúcha de Surf, Uilian Barra e Fernando Cunha.",
   "A etapa é válida pelo Qualifying Series, o QS, divisão de acesso do circuito mundial, e coloca Torres no calendário internacional do surfe profissional. A carta acordo estabelece os compromissos de patrocínio e de suporte institucional para a competição, com apoio logístico, estrutural, de comunicação, segurança, limpeza e trânsito sob responsabilidade da Prefeitura, em atuação conjunta das secretarias de Turismo e da Cultura e do Esporte com a WSL e a Federação Gaúcha.",
   "Segundo a Prefeitura, sediar uma etapa do circuito gera impactos que vão além das baterias no mar: a chegada de atletas, equipes técnicas, visitantes e cobertura especializada movimenta hotelaria, gastronomia, comércio e serviços, além de estimular o esporte entre a juventude local.",
   "Reconhecida como a Mais Bela Praia Gaúcha e Capital Brasileira do Balonismo, Torres integra ainda o Geoparque Mundial da UNESCO Caminhos dos Cânions do Sul e vem se consolidando como palco de grandes eventos esportivos no litoral norte gaúcho, vizinho ao extremo sul catarinense.",
   "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "15:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 15:00",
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
print("OK edicao 15h")
