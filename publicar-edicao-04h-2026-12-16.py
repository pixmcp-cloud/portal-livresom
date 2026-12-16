#!/usr/bin/env python3
"""Edição 04h de 16/12/2026: varredura dos 17 municípios sem fato novo em
Sombrio/Gaivota nem nas demais cidades, sem alerta novo de Defesa Civil/INMET
nem interdição nova na BR-101 sul. Publica o item 242 da coleta (tendência
Epagri/Ciram de 20 a 29/12, chuva e temporais isolados frequentes, frentes
frias nos dias 20 e 24-25), conferido na fonte oficial. Capa foto-realista
inédita conferida visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 282, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-0400-20261216" / raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

slug = "tendencia-tempo-20-29-dezembro-chuva-temporais-litoral-sombrio-gaivota"
img = capa("media-generation-foto-jornal-stica-foto-realist-0-9cf757cf-30e9-4ad9-97c3-f782f89fec1a.webp",
           "temporal-praia-litoral-sul-chuva-horizonte-20261216.webp")
titulo = "Tendência de 20 a 29 de dezembro indica chuva e temporais isolados frequentes no litoral de Sombrio e Gaivota"
sub = ("Epagri/Ciram prevê duas frentes frias no período, nos dias 20 e 24–25, com maior instabilidade nas tardes "
       "e noites; temperaturas seguem elevadas, sem indicativo de calor extremo")
corpo = [
 "⏳ Validade desta tendência: de 20/12/2026 a 29/12/2026 (Epagri/Ciram, tendência de +10 dias divulgada em 15/12/2026). Depois disso, considere encerrada e confira a atualização mais recente.",
 "Quem pretende aproveitar a praia em Sombrio e Balneário Gaivota na semana do Natal deve ficar de olho no céu. A tendência de +10 dias da Epagri/Ciram, assinada pela meteorologista Gilsânia Cruz, indica chuva e temporais isolados frequentes em Santa Catarina entre os dias 20 e 29 de dezembro, incluindo o Litoral Sul.",
 "Segundo a Epagri/Ciram, a instabilidade está associada ao aquecimento, a áreas de baixa pressão e à passagem de duas frentes frias: uma no dia 20 e outra novamente nos dias 24 e 25 de dezembro, justamente na véspera e no dia de Natal. A maior instabilidade deve ocorrer especialmente nas tardes e nas noites.",
 "As temperaturas permanecem elevadas no período, com dias mais quentes especialmente no Extremo Oeste, no Litoral e no Vale do Itajaí. Até o momento, não há indicativo de calor extremo, informa a meteorologista.",
 "Para quem tem viagem, evento ao ar livre ou trabalho na rua programados para a semana do Natal, a orientação é acompanhar as atualizações diárias dos órgãos oficiais, porque tendência de dez dias pode mudar de intensidade e de dia conforme as frentes frias se aproximam.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Epagri/Ciram. Narração: repórter do Portal LivreSom."]
nova = {"slug": slug, "titulo": titulo, "subtitulo": sub, "resumo": sub[:160],
        "cidade": "Sombrio", "cidade_key": "sombrio", "categoria": "Clima",
        "categoria_key": "clima", "data": "2026-12-16", "hora": "04:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": "Epagri/Ciram (tendência de +10 dias, meteorologista Gilsânia Cruz)",
        "fonte_url": "https://ciram.epagri.sc.gov.br/index.php/2026/12/15/tendencia-10-dias/",
        "destaque": False, "secao": "grid", "ordem": 161,
        "img_alt": "Nuvens escuras de temporal sobre praia do litoral sul catarinense, com chuva caindo no horizonte e banhistas recolhendo guarda-sóis",
        "cidades_keys": ["sombrio", "gaivota"],
        "label": "Clima · Sombrio · 16/12, 04:00", "data_cat": "", "data_city": "",
        "corpo": corpo}
assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (titulo + ". " + " ".join(corpo[1:])).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vdc_5723"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:200], flush=True)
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
print("OK edicao 04h")
