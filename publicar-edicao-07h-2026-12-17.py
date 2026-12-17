#!/usr/bin/env python3
"""Edição 07h 17/12/2026: calendário fiscal 2027 de Sombrio (item 300, DOM/SC),
gestão do Pronto-Socorro do Hospital Dom Joaquim (item 301, DOM/SC) e press
trip Viver Torres o Ano Inteiro (item 291, ABRAJET-RS)."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 330, len(artigos)
slugs = ["sombrio-calendario-fiscal-2027-iptu-cota-unica-15-marco-desconto-20",
         "sombrio-hospital-dom-joaquim-pronto-socorro-4-milhoes-instituto-maria-schmitt",
         "torres-press-trip-viver-torres-ano-inteiro-jornalistas-turismo-quinta-sexta"]
assert not any(a["slug"] in slugs for a in artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

raw = {slugs[0]: "capas-raw-07h-20261217/media-generation-photo-realistic-news-photograp-0-1b02f4ce-6b0b-4a1b-a4df-b8fc9af7120a.webp",
       slugs[1]: "capas-raw-07h-20261217/media-generation-photo-realistic-news-photograp-0-55a39ec5-8972-4b41-870d-ab4a27b19e22.webp",
       slugs[2]: "capas-raw-07h-20261217/media-generation-photo-realistic-news-photograp-0-29f1770b-c2a2-4fe8-9fa8-7058fe5aae18.webp"}
for slug, rel in raw.items():
    out = BASE / f"images/{slug}.webp"
    if out.exists(): print("capa existe", slug, out.stat().st_size, flush=True); continue
    im = Image.open(BASE / rel).convert("RGB").resize((1200, 800))
    for q in (80, 74, 68, 62, 56, 50):
        im.save(out, "WEBP", quality=q)
        if out.stat().st_size <= 120_000: break
    print("capa", slug, out.stat().st_size, flush=True)

fiscal = {"slug": slugs[0],
 "titulo": "Sombrio define o calendário fiscal de 2027: IPTU em cota única com 20% de desconto vence em 15 de março",
 "subtitulo": "Decreto da prefeita Gislane Dias da Cunha fixa os vencimentos do IPTU, da taxa de coleta de lixo, do alvará e do ISS; valor venal dos imóveis é atualizado em 4,82%",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-17", "hora": "07:00",
 "resumo": "Sombrio publica o calendário fiscal de 2027: IPTU em cota única com 20% de desconto até 15 de março ou em seis parcelas"[:160],
 "imagem": f"{slugs[0]}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Quem tem imóvel em Sombrio já pode se programar para os tributos municipais de 2027. A prefeita Gislane Dias da Cunha assinou, na terça-feira (15), o Decreto nº 148/2026, que estabelece o calendário fiscal do município para o próximo ano, publicado no Diário Oficial dos Municípios de Santa Catarina.",
  "O IPTU em cota única, com 20% de desconto, vence em 15 de março de 2027. Quem preferir parcelar poderá dividir o imposto em seis parcelas sem desconto, com vencimentos em 15 de março, 15 de abril, 17 de maio, 15 de junho, 15 de julho e 16 de agosto de 2027.",
  "A Taxa de Coleta de Lixo segue o mesmo desenho: cota única com 20% de desconto em 15 de março de 2027 ou quatro parcelas sem desconto, de março a junho. A Taxa de Licença e Funcionamento e a Taxa de Alvará Sanitário — inclusive para farmácias e drogarias — vencem em cota única também em 15 de março de 2027. O ISSQN fixo será cobrado em quatro parcelas, de março a junho, e o ISSQN homologado vence no dia 20 do mês seguinte ao fato gerador.",
  "No mesmo pacote, o Decreto nº 146/2026 atualizou em 4,82% os valores venais dos imóveis constantes das tabelas do Código Tributário Municipal, que servem de base para o cálculo do IPTU, além do valor de referência para taxas e para o ISSQN. O Decreto nº 147/2026 fixou os valores das tarifas dos serviços públicos municipais para 2027. Os três decretos produzem efeitos a partir de 1º de janeiro de 2027.",
  "Por Máikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Decretos nº 146, 147 e 148/2026, Prefeitura de Sombrio)",
 "fonte_url": "https://staticdom.consorciociga.gov.br/?r=pesquisa/entidade&id=265&data=2026-12-15",
 "destaque": False, "secao": "grid", "ordem": 212,
 "img_alt": "Morador conferindo o carnê do IPTU e o calendário na mesa da cozinha de casa",
 "label": "Serviço · Sombrio · 17/12, 07:00", "data_cat": "", "data_city": ""}

hospital = {"slug": slugs[1],
 "titulo": "Pronto-Socorro do Hospital Dom Joaquim terá gestão do Instituto Maria Schmitt, com R$ 4 milhões por oito meses",
 "subtitulo": "Fundo Municipal de Saúde de Sombrio homologou a contratação para atendimento 24 horas dos pacientes classificados como Verde e Azul, pelo SUS",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-17", "hora": "07:00",
 "resumo": "Sombrio homologa R$ 4 milhões para o Instituto Maria Schmitt gerir o Pronto-Socorro do Hospital Dom Joaquim por oito meses"[:160],
 "imagem": f"{slugs[1]}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "O Fundo Municipal de Saúde de Sombrio homologou a contratação do Instituto Maria Schmitt de Desenvolvimento de Ensino, Assistência Social e Saúde para a gestão e a operacionalização do Hospital Dom Joaquim. O ato, da Inexigibilidade de Licitação nº 025/2026, foi publicado na terça-feira (15) no Diário Oficial dos Municípios de Santa Catarina, com valor homologado de 4 milhões de reais e vigência de oito meses.",
  "O contrato é voltado ao fortalecimento da porta de entrada do Pronto-Socorro do hospital, com prestação complementar de serviços de saúde pelo Sistema Único de Saúde, o SUS, para pacientes classificados como Verde e Azul na triagem — os casos de menor gravidade. A estrutura prevê equipe médica e multiprofissional, estrutura assistencial integrada e serviços de apoio para atendimento ininterrupto, 24 horas por dia, todos os dias da semana.",
  "A contratação segue o plano de trabalho vinculado ao convênio simplificado firmado com o Estado, por meio do processo estadual SCC nº 12830/2026. Para o morador de Sombrio e da região, a medida mantém reforçada a porta de entrada do Pronto-Socorro, com atendimento contínuo para os casos classificados como Verde e Azul.",
  "Por Máikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Inexigibilidade nº 025/2026, Fundo Municipal de Saúde de Sombrio)",
 "fonte_url": "https://staticdom.consorciociga.gov.br/?r=site/autopublicacaoAssinado&id=9106845",
 "destaque": False, "secao": "grid", "ordem": 211,
 "img_alt": "Ambulância e profissionais de saúde na entrada de pronto-socorro ao amanhecer",
 "label": "Saúde · Sombrio · 17/12, 07:00", "data_cat": "", "data_city": ""}

torres = {"slug": slugs[2],
 "titulo": "Torres recebe jornalistas de turismo nesta quinta e sexta para mostrar a cidade além do verão",
 "subtitulo": "Press trip “Viver Torres o Ano Inteiro!”, do Conselho de Entidades com a ABRAJET-RS, apresenta hotelaria, gastronomia, turismo náutico e empreendedorismo",
 "cidade": "Torres", "cidade_key": "torres",
 "categoria": "Cidades", "categoria_key": "cidades",
 "data": "2026-12-17", "hora": "07:00",
 "resumo": "Torres recebe nesta quinta e sexta a press trip Viver Torres o Ano Inteiro, com jornalistas de turismo do RS"[:160],
 "imagem": f"{slugs[2]}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Torres recebe, nesta quinta e sexta-feira (17 e 18), jornalistas de turismo de Porto Alegre e da Região Metropolitana para a press trip “Viver Torres o Ano Inteiro!”. A ação é do Conselho de Entidades de Torres, o CET, com a Associação Brasileira de Jornalistas de Turismo do Rio Grande do Sul, a ABRAJET-RS, que também abriu espaço para jornalistas convidados fora do seu quadro de associados.",
  "Em dois dias de imersão, o roteiro apresenta a infraestrutura, o desenvolvimento urbano, a qualidade de vida, a gastronomia, a hotelaria, o turismo náutico, o empreendedorismo local e os novos empreendimentos da cidade. A proposta é mostrar Torres além do tradicional veraneio, como destino para viver, investir e receber visitantes em todas as estações do ano.",
  "“Quem conhece Torres sabe que a nossa cidade tem muito a oferecer além do verão. O que queremos com este press trip é justamente mostrar isso: movimentar a hotelaria, os restaurantes e o comércio também fora da temporada”, afirmou Ivone Ferraz, presidente do Sindicato de Hotéis, Restaurantes, Bares e Similares do Litoral Norte. Para o presidente da ABRAJET-RS, Fábio Juchen, o convite reconhece o trabalho do empresariado e do setor público da cidade, que mantém programação ativa o ano inteiro — com destaque, neste fim de ano, para o Réveillon à beira-mar, no dia 31 de dezembro, com show nacional da banda Os Paralamas do Sucesso.",
  "Por Máikon Cristian — Portal LivreSom, com informações da ABRAJET-RS. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "ABRAJET-RS (Associação Brasileira de Jornalistas de Turismo do Rio Grande do Sul)",
 "fonte_url": "https://abrajetrs.com.br/press-trip-viver-torres-o-ano-inteiro/",
 "destaque": False, "secao": "grid", "ordem": 210,
 "img_alt": "Jornalistas de turismo com câmeras e blocos de notas em mirante sobre as falésias e o mar de Torres",
 "label": "Cidades · Torres · 17/12, 07:00", "data_cat": "", "data_city": ""}

novas = [fiscal, hospital, torres]
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
vozes = {slugs[0]: "avocado_v2:vdc_5723_pt_br_2324b424",
         slugs[1]: "avocado_v2:qvd_03311",
         slugs[2]: "avocado_v2:vdc_5723_pt_br_2324b424"}
for art in novas:
    destino_mp3 = BASE / "audios" / f"{art['slug']}.mp3"
    if destino_mp3.exists():
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", str(destino_mp3)], capture_output=True, text=True).stdout)
        print("audio existe", destino_mp3.name, destino_mp3.stat().st_size, round(dur, 2), flush=True)
        home[art["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{art['slug']}.mp3"}
        html = gp.render_artigo(art, artigos)
        assert html.count('name="portal:audio"') == 1
        (BASE / "noticias" / f"{art['slug']}.html").write_text(html, encoding="utf-8")
        continue
    bruto = destino_mp3.with_name(".bruto-" + destino_mp3.name)
    texto = (art["titulo"] + ". " + " ".join(art["corpo"])).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", vozes[art["slug"]]],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", art["slug"], x.stdout.strip()[:200], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino_mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino_mp3)], capture_output=True, text=True).stdout)
    print(destino_mp3.name, destino_mp3.stat().st_size, round(dur, 2), flush=True)
    home[art["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{art['slug']}.mp3"}
    html = gp.render_artigo(art, artigos)
    assert html.count('name="portal:audio"') == 1
    (BASE / "noticias" / f"{art['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 07h 17/12")
