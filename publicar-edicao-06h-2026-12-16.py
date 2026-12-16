#!/usr/bin/env python3
"""Edição 06h 16/12/2026: Bom dia AMESC (serviço) com Defesa Civil nº 350/2026,
MET Norway, agenda Sombrio/Gaivota, manchetes da madrugada e horóscopo.
Varredura dos 17 municípios sem fato novo além do publicado na madrugada."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 284, len(artigos)
assert not any(a["slug"] == "bom-dia-amesc-2026-12-16" for a in artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

kit = Image.open(BASE / "instagram/capas-referencia/kit-premium/bom-dia-amesc.jpg").convert("RGB")
fundo = kit.resize((1200, 2133)).crop((0, 500, 1200, 1300)).filter(ImageFilter.GaussianBlur(28))
fundo.paste(kit.resize((450, 800)), (375, 0))
d = ImageDraw.Draw(fundo)
fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
d.rounded_rectangle([28, 28, 500, 104], 18, fill=(8, 18, 38))
d.text((52, 44), "PORTAL LIVRESOM", font=fonte, fill=(255, 255, 255))
d.rounded_rectangle([742, 688, 1172, 772], 18, fill=(8, 18, 38))
d.text((782, 706), "QUA 16/12 • 06:00", font=fonte, fill=(255, 205, 80))
destino = BASE / "images/bom-dia-amesc-2026-12-16.webp"
assert not destino.exists()
for q in (82, 76, 70, 64, 58):
    fundo.save(destino, "WEBP", quality=q)
    if destino.stat().st_size <= 120_000: break
print("capa", destino.name, destino.stat().st_size, flush=True)

bom = {"slug": "bom-dia-amesc-2026-12-16",
 "titulo": "Bom dia, AMESC: quarta de nuvens e chuva intermitente no litoral, quinta firme e sexta com temporais e até 35°C — quarta-feira, 16/12",
 "subtitulo": "Defesa Civil prevê circulação marítima hoje em Sombrio e Balneário Gaivota; agenda da casa, manchetes da madrugada e horóscopo do dia",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-16", "hora": "06:00",
 "resumo": "Quarta de nuvens e chuva intermitente no Litoral Sul, quinta firme, sexta com temporais e agenda de Sombrio e Balneário Gaivota"[:160],
 "imagem": "bom-dia-amesc-2026-12-16.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "corpo": [
  "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta quarta-feira, 16 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
  "TEMPO: a quarta-feira começa com muitas nuvens e chuva intermitente no litoral de Sombrio e Balneário Gaivota, por causa da circulação marítima. É o que diz a previsão para os próximos cinco dias número 350 de 2026, elaborada às 5h desta quarta pelo meteorologista Pedro Souza, da Defesa Civil de Santa Catarina, com risco baixo para alagamentos pontuais e mínimas entre 20 e 24 graus no Litoral. O modelo da MET Norway para Balneário Gaivota indica o dia parcialmente nublado, entre 20 e 26 graus, sem chuva significativa. Na quinta-feira (17), uma massa de ar seco deixa o tempo firme em grande parte do estado, com máximas próximas dos 30 graus no Litoral. Na sexta-feira (18), a partir da tarde, voltam os temporais isolados, com raios, rajadas de vento e eventual granizo, e as máximas podem chegar aos 35 graus no Litoral Sul. Validade desta previsão: de quarta-feira, 16, a domingo, 20 de dezembro, segundo a Defesa Civil.",
  "BR-101 E ESTRADAS: até o fechamento desta edição, às 6h, não havia interdição nova confirmada no trecho sul da BR-101, entre Criciúma e Passo de Torres. Com pista molhada pela chuva intermitente, reduza a velocidade e mantenha distância do veículo à frente.",
  "AGENDA DE HOJE — SOMBRIO E BALNEÁRIO GAIVOTA: em Sombrio, o Natal Encantado da Rua Coberta tem programação de 17 a 20 de dezembro, com encerramento no domingo (20) e show nacional da banda Dazaranha às 22h, conforme a Prefeitura. Em Balneário Gaivota, o combate à dengue segue na última etapa do cronograma até sexta-feira (18), com vistoria e recolhimento de materiais que acumulam água na Vila Matias, na Vila Regina e na Lagoa de Fora. A Secretaria de Saúde da Gaivota já divulgou os horários de fim de ano: dia 24 até as 17h, dia 29 feriado municipal e dias 30 e 31 ponto facultativo nos ESFs, no TFD e nas farmácias municipais. E o 6º Natal Dunas Encantadas segue na programação de fim de ano do município, que celebra 31 anos entre 29 e 31 de dezembro, com Réveillon gratuito na beira-mar.",
  "MANCHETES DA MADRUGADA: a Defesa Civil prevê quarta de nuvens e chuva intermitente no litoral, quinta firme e sexta com temporais e até 35 graus no Litoral Sul; a Epagri/Ciram aponta chuva e temporais isolados frequentes entre 20 e 29 de dezembro; a Câmara de Criciúma aprovou multas para o descarte irregular de resíduos; a UTI Neonatal do Hospital Materno Infantil de Criciúma passa por reforma de 1,8 milhão de reais; e Sombrio fechou os balanços de 2026 da Agricultura, do Meio Ambiente e da Casa da Cultura. As matérias completas estão no Portal LivreSom.",
  "HORÓSCOPO: a previsão desta quarta-feira, 16 de dezembro, para os 12 signos já está publicada e narrada na página do Horóscopo do Portal LivreSom, com trabalho, amor, sorte, cor do dia, número da sorte e bicho do dia.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, da MET Norway e das prefeituras de Sombrio e de Balneário Gaivota. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Defesa Civil de Santa Catarina (previsão 5 dias nº 350/2026, 16/12 05h) e MET Norway",
 "fonte_url": "https://www.defesacivil.sc.gov.br/2026/12/16/previsao-para-os-proximos-5-dias-16-12-3/",
 "destaque": False, "secao": "grid", "ordem": 163,
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de quarta-feira, 16 de dezembro, às 6h",
 "label": "Serviço · Sombrio · 16/12, 06:00", "data_cat": "", "data_city": ""}

artigos = [alpha, bom] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino_mp3 = BASE / "audios" / f"{bom['slug']}.mp3"
assert not destino_mp3.exists()
bruto = destino_mp3.with_name(".bruto-" + destino_mp3.name)
texto = (bom["titulo"] + ". " + " ".join(bom["corpo"])).replace("Maikon", "Máikon")
x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                    "--text-stdin", "--language", "pt_BR",
                    "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                   input=texto, capture_output=True, text=True, timeout=900)
assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
print("tts", x.stdout.strip()[:200], flush=True)
y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                    str(bruto), str(destino_mp3)], capture_output=True, text=True, timeout=300)
assert y.returncode == 0, y.stderr[:300]
bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(destino_mp3)], capture_output=True, text=True).stdout)
print(destino_mp3.name, destino_mp3.stat().st_size, round(dur, 2), flush=True)
home[bom["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{bom['slug']}.mp3"}
html = gp.render_artigo(bom, artigos)
assert html.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{bom['slug']}.html").write_text(html, encoding="utf-8")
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
print("OK edicao 06h")
