#!/usr/bin/env python3
"""Edição 06h 15/12/2026: Bom dia AMESC do dia + atualização do alerta de terça
com o boletim Defesa Civil nº 349/2026 (item 214 da coleta, 15/12 05h)."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 259, len(artigos)
assert not any(a["slug"] == "bom-dia-amesc-2026-12-15" for a in artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

# Capa de programa premium (kit oficial), variação com data do dia, 1200x800
kit = Image.open(BASE / "instagram/capas-referencia/kit-premium/bom-dia-amesc.jpg").convert("RGB")
fundo = kit.resize((1200, 2133)).crop((0, 500, 1200, 1300)).filter(ImageFilter.GaussianBlur(28))
arte = kit.resize((450, 800))
fundo.paste(arte, (375, 0))
d = ImageDraw.Draw(fundo)
fonte = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
d.rounded_rectangle([28, 28, 500, 104], 18, fill=(8, 18, 38))
d.text((52, 44), "PORTAL LIVRESOM", font=fonte, fill=(255, 255, 255))
d.rounded_rectangle([742, 688, 1172, 772], 18, fill=(8, 18, 38))
d.text((782, 706), "TER 15/12 • 06:00", font=fonte, fill=(255, 205, 80))
destino = BASE / "images/bom-dia-amesc-2026-12-15.webp"
assert not destino.exists()
for q in (82, 76, 70, 64, 58):
    fundo.save(destino, "WEBP", quality=q)
    if destino.stat().st_size <= 120_000: break
print("capa", destino.name, destino.stat().st_size, flush=True)

bom = {"slug": "bom-dia-amesc-2026-12-15",
 "titulo": "Bom dia, AMESC: terça instável com risco baixo no sul, bloqueio na SC-447 e nova Mesa da Câmara de Sombrio — terça-feira, 15/12",
 "subtitulo": "Defesa Civil mantém chuva intermitente hoje e tempo firme na quinta; simulado na BR-101 às 9h, agenda de Sombrio e Balneário Gaivota e manchetes da madrugada",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-15", "hora": "06:00",
 "resumo": "Terça instável com risco baixo no Litoral Sul, bloqueio na SC-447, simulado na BR-101 e agenda de Sombrio e Balneário Gaivota"[:160],
 "imagem": "bom-dia-amesc-2026-12-15.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "corpo": [
  "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta terça-feira, 15 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
  "TEMPO: a terça-feira segue instável em Santa Catarina, com chuva intermitente e temporais bastante isolados, especialmente na metade leste do estado. É o que diz a previsão para os próximos cinco dias número 349 de 2026, elaborada às 5h desta terça pela meteorologista Jéssica Silva, da Defesa Civil de Santa Catarina. O risco moderado de tempestades severas localizadas é para o Litoral Norte; nas demais regiões, incluindo o Litoral Sul de Sombrio e Balneário Gaivota, o risco é baixo. Segue valendo até as 23h59 de hoje o aviso laranja de tempestade do INMET para Sombrio, Balneário Gaivota e toda a região, com os detalhes na matéria do Portal sobre o alerta de terça. Na quarta-feira (16), os temporais isolados continuam no leste, com risco baixo; na quinta-feira (17), uma massa de ar seco deixa o tempo firme em grande parte do estado, com chuva fraca isolada no litoral. A Epagri/Ciram prevê temperatura em torno de 23 graus no sul nesta terça, com vento de noroeste a sudoeste e rajadas de 40 a 50 quilômetros por hora no Litoral. Validade desta previsão: de terça-feira, 15, a sábado, 19 de dezembro, segundo a Defesa Civil.",
  "BR-101 E ESTRADAS: quem usa a SC-447 entre Balneário Arroio do Silva e Araranguá precisa programar a viagem hoje: a rodovia terá bloqueio total nos dois sentidos na ponte sobre o Rio Sangradouro, das 9h30 às 10h30 e das 14h30 às 15h30, para a instalação de uma passarela metálica para pedestres e ciclistas. Na BR-101, a partir das 9h, a Motiva Costeira realiza o terceiro Simulado de Atendimento a Acidentes com Produto Perigoso e Múltiplas Vítimas no quilômetro 389, em Criciúma, na pista sentido Norte, próximo ao contorno da Quarta Linha — movimentação de equipes de emergência no local é o simulado. Até o fechamento desta edição, às 6h, não havia interdição nova confirmada no trecho sul da BR-101, entre Criciúma e Passo de Torres. Com pista molhada, reduza a velocidade e mantenha distância.",
  "AGENDA DE HOJE — SOMBRIO E BALNEÁRIO GAIVOTA: em Sombrio, a Câmara de Vereadores elegeu a nova Mesa Diretora para o próximo biênio: Joelmo Silveira será o presidente, eleito por 6 votos a 4 contra Donisete Gubert, com Matheus Rocha de vice-presidente, Adriano Magrão de primeiro secretário e Chico do Maracujá de segundo secretário. O Natal Encantado da Rua Coberta segue com programação de 17 a 20 de dezembro, com encerramento no domingo (20) e show nacional da banda Dazaranha às 22h, conforme a Prefeitura. Em Balneário Gaivota, o combate à dengue está na última etapa do cronograma: de segunda (14) a sexta-feira (18), as ações de vistoria e recolhimento de materiais que acumulam água passam pela Vila Matias, pela Vila Regina e pela Lagoa de Fora. A Secretaria de Saúde da Gaivota já divulgou os horários de fim de ano: dia 24 até as 17h, dia 29 feriado municipal e dias 30 e 31 ponto facultativo nos ESFs, no TFD e nas farmácias municipais. E o 6º Natal Dunas Encantadas segue na programação de fim de ano do município, que celebra 31 anos entre 29 e 31 de dezembro, com Réveillon gratuito na beira-mar.",
  "MANCHETES DA MADRUGADA: Joelmo Silveira é eleito presidente da Câmara de Sombrio por 6 votos a 4; Kiria Finger Garcia é nomeada secretária de Desenvolvimento Social de Balneário Arroio do Silva; Ermo contrata uniformes e tênis escolares por 23.275 reais; Torres abre contratação para repasse à Escolinha do Mimi com emenda de bancada; e os prefeitos da AMESC se reúnem na quinta-feira (17), em Araranguá, para eleger os conselhos do CISAMESC. As matérias completas estão no Portal LivreSom.",
  "HORÓSCOPO: a previsão desta terça-feira, 15 de dezembro, para os 12 signos já está publicada e narrada na página do Horóscopo do Portal LivreSom, com trabalho, amor, sorte, cor do dia, número da sorte e bicho do dia.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, do INMET, da Epagri/Ciram e das prefeituras de Sombrio e de Balneário Gaivota. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Defesa Civil de Santa Catarina (previsão 5 dias nº 349/2026, 15/12 05h), INMET e Epagri/Ciram",
 "fonte_url": "https://www.defesacivil.sc.gov.br/2026/12/15/previsao-para-os-proximos-5-dias-15-12-3/",
 "destaque": False, "secao": "grid", "ordem": 138,
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de terça-feira, 15 de dezembro, às 6h",
 "label": "Serviço · Sombrio · 15/12, 06:00", "data_cat": "", "data_city": ""}

# Atualização do alerta de terça (mesmo fato, sem duplicar)
alerta = next(a for a in artigos if a["slug"] == "inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota")
atualizacao = ("Atualização — 15/12/2026 hr06:00: na previsão para os próximos cinco dias número 349 de 2026, "
 "elaborada às 5h desta terça-feira (15) pela meteorologista Jéssica Silva, a Defesa Civil de Santa Catarina "
 "mantém o tempo instável no estado, com chuva intermitente e temporais bastante isolados, especialmente na "
 "metade leste. O risco moderado de tempestades severas localizadas é para o Litoral Norte; nas demais regiões, "
 "incluindo o Litoral Sul de Sombrio e Balneário Gaivota, o risco é baixo. Na quarta-feira (16) seguem temporais "
 "isolados no leste, com risco baixo; na quinta-feira (17), uma massa de ar seco deixa o tempo firme em grande "
 "parte de Santa Catarina, com chuva fraca isolada no litoral e sem risco associado. Na sexta-feira (18) o tempo "
 "segue firme na maior parte do dia, com a instabilidade voltando entre a noite de sexta e o sábado (19). "
 "O aviso laranja do INMET para esta terça segue valendo até as 23h59.")
assert atualizacao not in alerta["corpo"]
# insere antes do fechamento
alerta["corpo"] = alerta["corpo"][:-1] + [atualizacao] + alerta["corpo"][-1:]

artigos = [alpha, bom] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", destino.name, x.stdout.strip()[:200], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    return dur

# Bom dia: voz padrão (Stalwart Gong)
dur = tts((bom["titulo"] + ". " + " ".join(bom["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{bom['slug']}.mp3")
home[bom["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{bom['slug']}.mp3"}
html = gp.render_artigo(bom, artigos)
assert html.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{bom['slug']}.html").write_text(html, encoding="utf-8")

# Alerta atualizado: áudio -v5 na voz Clima (Solemn Pillar)
slug_a = alerta["slug"]
dur = tts((alerta["titulo"] + ". " + " ".join(alerta["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723", BASE / "audios" / f"{slug_a}-v5.mp3")
home[slug_a] = {"seconds": round(dur, 2), "src": f"/audios/{slug_a}-v5.mp3"}
html = gp.render_artigo(alerta, artigos)
html = html.replace(f"/audios/{slug_a}.mp3", f"/audios/{slug_a}-v5.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slug_a}-v5.mp3" in html
(BASE / "noticias" / f"{slug_a}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas brasil-e-mundo")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK 06h")
