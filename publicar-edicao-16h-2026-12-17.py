#!/usr/bin/env python3
"""Edição 16h 17/12/2026: parque infantil de Timbé do Sul (ordem de
serviço assinada em 14/12; Prefeitura via Portal Litoral Sul e contrato
140/2026 no DOM/SC). Sem fato novo verificado de Sombrio/Gaivota nesta
hora; itens 316-319 seguem em apuração/segurados. Fonte citada em
texto, sem link de saída."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 347, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-16h-20261217"
CAPA = "media-generation-photo-realistic-news-photograp-0-8a43e4d8-4c5f-4351-9f26-86455b60ece7.webp"
slug = "timbe-do-sul-parque-infantil-centro-609-metros-497-mil-ordem-servico"
nova = {"slug": slug, "data": "2026-12-17", "hora": "16:00",
 "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "titulo": "Timbé do Sul vai ganhar parque infantil de 609 m² no centro, com investimento de R$ 497 mil",
 "subtitulo": "Ordem de serviço foi assinada na segunda-feira (14); espaço na Rua Zelindo Savi, ao lado da Câmara, terá três playgrounds, área coberta, bancos, iluminação e cercamento total",
 "cidade": "Timbé do Sul", "cidade_key": "timbe-do-sul",
 "cidades_keys": ["timbe-do-sul"], "categoria": "Cidades", "categoria_key": "cidades",
 "resumo": "Timbé do Sul assinou a ordem de serviço do parque infantil do centro: 609 m² na Rua Zelindo Savi, três playgrounds e investimento de R$ 497 mil"[:160],
 "corpo": [
  "Timbé do Sul vai ganhar um novo espaço de lazer para as crianças e as famílias no centro da cidade. A ordem de serviço para a construção do parque infantil foi assinada na manhã de segunda-feira (14), na Prefeitura, e a obra deve começar nos próximos dias, segundo a administração municipal.",
  "O parque será construído na Rua Zelindo Savi, ao lado da Câmara de Vereadores, numa área de 609 metros quadrados. O projeto prevê três playgrounds para diferentes faixas etárias, área de apoio com cobertura, bancos, iluminação, lixeiras lúdicas e cercamento total do espaço.",
  "O investimento é de 497 mil reais: 398 mil de recursos destinados pela deputada federal Julia Zanatta e 99 mil de contrapartida do município, com recursos próprios. O contrato da obra, de número 140 de 2026, foi publicado no Diário Oficial dos Municípios de Santa Catarina em novembro, com vigência de seis meses.",
  "Para o prefeito Vilmar Maffiolette, a obra é um investimento na qualidade de vida da população, com um lugar seguro e acolhedor para as crianças brincarem e para pais e avós aproveitarem momentos em família. O vereador Mauro P. Ghellere, que acompanhou a busca pelo recurso, destacou que o centro ainda não tinha um espaço como esse e que o muro hoje em branco deve receber desenhos lúdicos.",
  "O projeto também reserva um espaço para a agricultura familiar, com possibilidade de venda de produtos locais dentro do parque, incentivando os produtores do município. A expectativa da Prefeitura é que o novo parque vire ponto de encontro das famílias timbeenses.",
  "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Timbé do Sul e do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Prefeitura de Timbé do Sul, via Portal Litoral Sul; Diário Oficial dos Municípios de Santa Catarina (contrato nº 140/2026)",
 "fonte_url": "", "ordem": 227,
 "img_alt": "Parque infantil novo e colorido com escorregadores, balanços, piso emborrachado, cercamento e área coberta com bancos, com morros verdes ao fundo",
 "label": "Cidades · Timbé do Sul · 17/12, 16:00"}
assert slug not in [a["slug"] for a in artigos]
out = BASE / f"images/{slug}.webp"
if not out.exists():
    im = Image.open(RAW / CAPA).convert("RGB").resize((1200, 800))
    for q in (80, 74, 68, 62, 56, 50):
        im.save(out, "WEBP", quality=q)
        if out.stat().st_size <= 120_000: break
print("capa", slug, out.stat().st_size, flush=True)
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = nova["titulo"] + ". " + " ".join(nova["corpo"])
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                       input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:200], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
print(slug, destino.stat().st_size, round(dur, 2), flush=True)
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
html = gp.render_artigo(nova, artigos)
assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas|maikon)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 16h 17/12")
