#!/usr/bin/env python3
"""Edição 08h de 16/12/2026: varredura dos 17 municípios (Sombrio e
Balneário Gaivota primeiro) sem fato novo local além do já publicado;
Mesa Diretora de Criciúma segue sem resultado em fonte textual,
Alalunga V sem balanço novo, BR-101 sem interdição nova no trecho sul.
Publica duas matérias verificadas no Diário Oficial dos Municípios/SC
(Passo de Torres, 14/12): suspensão dos prazos administrativos de
20/12/2026 a 06/01/2027 (Decreto 1.054/2026) e contrato do projeto
executivo de desassoreamento e dragagem de 11 hectares do Rio
Mampituba (Contrato 110/2026, R$ 34 mil). Capas foto-realistas
inéditas conferidas visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 286, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-0800-20261216" / raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

FONTE = "Diário Oficial dos Municípios de Santa Catarina (Prefeitura de Passo de Torres, 14/12/2026)"
URL = "https://edicao.dom.sc.gov.br/?r=pesquisa/entidade&id=191&data=2026-12-14"

slug1 = "passo-de-torres-suspende-prazos-administrativos-20-dezembro-6-janeiro-decreto-1054"
img1 = capa("media-generation-foto-jornal-stica-foto-realist-0-5e48224d-c3b5-426b-8874-cd2f40fc691a.webp",
            "prefeitura-litoranea-fachada-bandeiras-porta-fechada-20261216.webp")
titulo1 = "Passo de Torres suspende prazos dos processos administrativos de 20 de dezembro a 6 de janeiro"
sub1 = ("Decreto nº 1.054/2026, do prefeito Valmir Augusto Rodrigues, acompanha o recesso do Judiciário; "
        "quem tem processo em tramitação na Prefeitura ganha o período sem contagem de prazo")
corpo1 = [
 "⏳ Validade deste serviço: suspensão dos prazos administrativos de domingo, 20/12/2026, a quarta-feira, 06/01/2027 (Decreto nº 1.054, de 14/12/2026, Prefeitura de Passo de Torres). Depois disso, considere encerrado e confira a atualização mais recente.",
 "Quem tem processo administrativo em tramitação na Prefeitura de Passo de Torres pode respirar no fim do ano. O Decreto nº 1.054, de 14 de dezembro de 2026, assinado pelo prefeito Valmir Augusto Rodrigues, suspende os prazos dos processos administrativos no âmbito do Poder Executivo municipal no período de 20 de dezembro de 2026 a 6 de janeiro de 2027.",
 "A medida acompanha o recesso forense disciplinado pela Resolução nº 244, de 12 de setembro de 2016, do Conselho Nacional de Justiça, e o artigo 220 do Código de Processo Civil, que suspendem o expediente e os prazos processuais no mesmo intervalo. Na prática, o relógio dos prazos na Prefeitura para durante as festas e volta a correr depois do dia 6 de janeiro.",
 "O decreto foi publicado no Diário Oficial dos Municípios de Santa Catarina na segunda-feira (14). Quem aguarda decisão, recurso ou cumprimento de exigência em processo municipal deve considerar o período suspenso na contagem e retomar o acompanhamento a partir de 7 de janeiro de 2027.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
nova1 = {"slug": slug1, "titulo": titulo1, "subtitulo": sub1, "resumo": sub1[:160],
        "cidade": "Passo de Torres", "cidade_key": "passo-de-torres", "categoria": "Serviço",
        "categoria_key": "servico", "data": "2026-12-16", "hora": "08:00",
        "imagem": img1, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": FONTE, "fonte_url": URL,
        "destaque": False, "secao": "grid", "ordem": 166,
        "img_alt": "Fachada de prefeitura de cidade litorânea com bandeiras do Brasil e de Santa Catarina e porta de vidro fechada",
        "cidades_keys": ["passo-de-torres"],
        "label": "Serviço · Passo de Torres · 16/12, 08:00", "data_cat": "", "data_city": "",
        "corpo": corpo1}

slug2 = "passo-de-torres-projeto-dragagem-desassoreamento-rio-mampituba-11-hectares"
img2 = capa("media-generation-foto-jornal-stica-foto-realist-0-cec8ba46-c9c8-4ead-8243-d46f62356c43.webp",
            "rio-mampituba-engenheiros-margem-ponte-levantamento-20261216.webp")
titulo2 = "Passo de Torres contrata projeto de desassoreamento e dragagem de 11 hectares do Rio Mampituba"
sub2 = ("Contrato nº 110/2026, de R$ 34 mil com a Caten Engenharia, prevê o projeto executivo do trecho; "
        "vigência vai de 14 de dezembro a 14 de março de 2027")
corpo2 = [
 "O Rio Mampituba, que separa Passo de Torres de Torres, no Rio Grande do Sul, vai ganhar um projeto executivo de desassoreamento e dragagem. A Prefeitura de Passo de Torres assinou o Contrato nº 110/2026 com a Caten Engenharia Ltda., no valor de R$ 34 mil, para elaborar o projeto de um trecho de 11 hectares do rio — o equivalente a 110 mil metros quadrados.",
 "O extrato do contrato foi publicado no Diário Oficial dos Municípios de Santa Catarina na segunda-feira (14), com vigência de 14 de dezembro de 2026 a 14 de março de 2027, por dispensa de licitação nº 111/2026. É a etapa de engenharia que define como a dragagem deve ser feita antes de qualquer obra na calha do rio.",
 "O Mampituba é a divisa natural entre Santa Catarina e o Rio Grande do Sul e banha a área central de Passo de Torres, onde ficam a orla, os trapiches e a travessia para Torres. O desassoreamento busca recuperar a profundidade do leito, reduzindo o acúmulo de sedimentos que afeta a navegação e o escoamento das águas em períodos de chuva forte.",
 "Com o projeto executivo pronto, o município terá o desenho técnico para buscar recursos e licenciar a intervenção junto aos órgãos ambientais. O Portal LivreSom atualizará esta matéria assim que a Prefeitura divulgar o cronograma das próximas etapas.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
nova2 = {"slug": slug2, "titulo": titulo2, "subtitulo": sub2, "resumo": sub2[:160],
        "cidade": "Passo de Torres", "cidade_key": "passo-de-torres", "categoria": "Cidades",
        "categoria_key": "cidades", "data": "2026-12-16", "hora": "08:00",
        "imagem": img2, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": FONTE, "fonte_url": URL,
        "destaque": False, "secao": "grid", "ordem": 165,
        "img_alt": "Engenheiros de capacete e colete laranja fazendo levantamento na margem arenosa de rio largo, com ponte ao fundo",
        "cidades_keys": ["passo-de-torres"],
        "label": "Cidades · Passo de Torres · 16/12, 08:00", "data_cat": "", "data_city": "",
        "corpo": corpo2}

novas = [nova1, nova2]
assert not ({n["slug"] for n in novas} & {a["slug"] for a in artigos})
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for nova in novas:
    slug, titulo, corpo = nova["slug"], nova["titulo"], nova["corpo"]
    destino = BASE / "audios" / f"{slug}.mp3"
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        inicio = 1 if corpo[0].startswith("⏳") else 0
        texto = (titulo + ". " + " ".join(corpo[inicio:])).replace("Maikon", "Máikon")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR",
                            "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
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
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 08h")
