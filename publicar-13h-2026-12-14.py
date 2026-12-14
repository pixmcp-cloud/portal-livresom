#!/usr/bin/env python3
"""Edição 13h 14/12/2026: (1) nova — Câmara de Passo de Torres concede
abono de R$ 5.500 aos servidores (item 184, Resolução nº 006/2026
conferida no texto integral do DOM/SC); (2) atualização sem duplicar —
INMET mantém aviso laranja nesta segunda (14) até 23h59 (item 190),
atualizando a matéria do aviso de segunda; (3) atualização sem
duplicar — Alalunga V: destroços localizados e dois sobreviventes
aguardam transferência para Itajaí (item 191, g1 RS conferido),
atualizando a matéria das 00h. Vozes: Política, Clima e Polícia."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 233, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def processar(raw, img_nome):
    im = Image.open(raw).convert("RGB")
    w, h = im.size; alvo = 3/2
    if w/h > alvo:
        nw = int(h*alvo); im = im.crop(((w-nw)//2, 0, (w-nw)//2+nw, h))
    else:
        nh = int(w/alvo); im = im.crop((0, (h-nh)//2, w, (h-nh)//2+nh))
    im = im.resize((1200, 800))
    for q in (82, 76, 70, 64, 58, 52):
        im.save(BASE / "images" / img_nome, "WEBP", quality=q)
        if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
    print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q, flush=True)

img1 = "camara-passo-de-torres-abono-servidores-5500.webp"
processar(BASE / "images/media-generation-media-generation-raw-abono-cam-0-e4d3fa12-77ca-46a7-b49d-4c2725ee94b5.webp", img1)

slug1 = "camara-passo-de-torres-abono-5500-servidores-dezembro"
titulo1 = ("Câmara de Passo de Torres concede abono de R$ 5.500 aos "
           "servidores, pago em parcela única em dezembro")
sub1 = ("Resolução nº 006/2026 vale para efetivos e comissionados em "
        "exercício na data da publicação; valor não se incorpora à remuneração")
rec1 = {"slug": slug1, "titulo": titulo1, "subtitulo": sub1,
 "cidade": "Passo de Torres", "cidade_key": "passo-de-torres",
 "categoria": "Política", "categoria_key": "politica",
 "data": "2026-12-14", "hora": "13:00", "resumo": sub1[:160],
 "imagem": img1, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Os servidores da Câmara de Vereadores de Passo de Torres vão receber um abono salarial de R$ 5.500,00 ainda neste mês de dezembro. O benefício foi concedido pela Resolução nº 006/2026, de 8 de dezembro, promulgada pelo presidente da Casa, Ademilson Batista da Silva, e publicada no Diário Oficial dos Municípios de Santa Catarina no dia 10.",
  "Têm direito ao abono os servidores efetivos e comissionados que estavam em efetivo exercício das funções na data da publicação da resolução. O pagamento será feito em parcela única, dentro do mês de dezembro de 2026, observados os limites da Lei de Responsabilidade Fiscal, a Lei Complementar nº 101/2000.",
  "Pelo texto da resolução, o abono não se incorpora à remuneração dos servidores e não serve de base de cálculo para quaisquer vantagens, benefícios ou contribuições. A medida foi aprovada pela Mesa Diretora da Câmara com fundamento no artigo 8º da Lei Federal nº 14.341, de maio de 2022, e entrou em vigor na data da publicação.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Resolução nº 006/2026 da Câmara de Passo de Torres, publicada em 10/12/2026)",
 "fonte_url": "https://diariomunicipal.sc.gov.br/arquivosbd/atos/2026/12/1796838884_resolucaono0062026202612081439_assinado.pdf",
 "destaque": False, "secao": "grid", "ordem": 112,
 "img_alt": "Mesa diretora de câmara municipal com microfones, cadeiras vazias e bandeiras do Brasil e de Santa Catarina ao fundo",
 "cidades_keys": ["passo-de-torres"],
 "label": "Política · Passo de Torres · 14/12, 13:00",
 "data_cat": "", "data_city": ""}

# --- atualização INMET segunda: laranja até 23h59 (item 190) ---
slug2 = "inmet-aviso-laranja-tempestade-segunda-14-litoral-sul"
rec2 = next(a for a in artigos if a["slug"] == slug2)
rec2["titulo"] = ("INMET mantém aviso laranja de tempestade nesta segunda-feira "
                  "(14) até as 23h59 em Sombrio, Balneário Gaivota e toda a região")
rec2["subtitulo"] = ("Aviso de perigo prevê chuva de até 100 milímetros no dia, "
                     "ventos de 60 a 100 km/h e granizo; na terça-feira (15) o "
                     "aviso laranja continua")
rec2["resumo"] = rec2["subtitulo"][:160]
rec2["corpo"] = [
 "⏳ Validade deste alerta: segunda-feira, 14/12/2026, até as 23h59 (INMET). Depois disso, considere encerrado e confira a atualização mais recente.",
 "Atualização — 14/12/2026 hr13:00: o Instituto Nacional de Meteorologia (INMET) mantém o aviso de tempestade de grau laranja, o nível de perigo, para esta segunda-feira (14) até as 23h59 em Sombrio, Balneário Gaivota e os demais municípios do sul catarinense. O aviso, publicado na noite de domingo (13), cobre 1.260 municípios do Paraná, de Santa Catarina, do Rio Grande do Sul, de São Paulo e de Mato Grosso do Sul, com todos os 295 municípios catarinenses na área de abrangência.",
 "A previsão do aviso é de chuva entre 30 e 60 milímetros por hora ou de 50 a 100 milímetros ao longo do dia, ventos intensos de 60 a 100 quilômetros por hora e queda de granizo. Segundo o INMET, há risco de corte de energia elétrica, estragos em plantações, queda de árvores e alagamentos.",
 "A Defesa Civil de Santa Catarina, na Atenção Meteorológica nº 221/2026 atualizada às 10h10 desta segunda-feira, mantém o tempo instável no estado entre hoje e a madrugada de terça-feira (15), com temporais acompanhados de raios, chuva pontualmente intensa, fortes rajadas de vento e eventual queda de granizo. Para a terça-feira, segue valendo o aviso laranja do INMET até as 23h59, já divulgado pelo Portal LivreSom.",
 "Em caso de rajadas de vento, a recomendação oficial é não se abrigar debaixo de árvores, por causa do risco de queda e de descargas elétricas, e não estacionar veículos perto de torres de transmissão e placas de propaganda. Durante os temporais, busque um local abrigado, longe de janelas, e nunca atravesse ruas alagadas. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
 "Por Maikon Cristian — Portal LivreSom, com informações do INMET e da Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom."]
rec2["fonte_nome"] = ("INMET (aviso laranja de 14/12/2026, publicado em 13/12/2026 às 21h, "
                      "via RadarAlerta) e Defesa Civil de Santa Catarina "
                      "(Atenção Meteorológica nº 221/2026, atualizada em 14/12/2026 às 10h10)")
rec2["fonte_url"] = "https://radaralerta.com.br/clima/aviso-tempestade-perigo-ms-pr-rs-sc-14-12-2026-56705/"

# --- atualização Alalunga V (item 191) ---
slug3 = "alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15"
rec3 = next(a for a in artigos if a["slug"] == slug3)
bloco = ("Atualização — 14/12/2026 hr13:00: a Marinha localizou destroços do "
         "Alalunga V no mar, na altura de Tramandaí (RS), a cerca de 74 "
         "quilômetros da costa. Neste domingo (13), um bote e uma roupa de "
         "pesca foram recolhidos pelo Navio Rebocador de Alto-Mar Tritão; no "
         "fim de semana, as equipes já haviam encontrado um colete "
         "salva-vidas, uma caixa de madeira, um tapete e destroços de "
         "madeira, identificados durante sobrevoos de aeronaves da Força "
         "Aérea Brasileira. As buscas pelos 15 tripulantes desaparecidos "
         "chegaram ao quarto dia nesta segunda-feira (14), sem interrupção, "
         "com cerca de 70 militares, embarcações e aeronaves em uma área de "
         "aproximadamente 6 mil quilômetros quadrados. Dos 10 resgatados, "
         "cinco já retornaram para Santa Catarina e quatro seguem internados "
         "em Tramandaí, com melhora no estado de saúde, incluindo o paciente "
         "que está na Unidade de Terapia Intensiva. Dois dos sobreviventes "
         "devem ser transferidos para um hospital de Itajaí, cidade de "
         "origem do grupo, e a transferência aguarda uma posição do governo "
         "de Santa Catarina. O balanço segue inalterado: 25 pessoas a bordo, "
         "10 resgatadas, um morto e 15 desaparecidas. As circunstâncias do "
         "naufrágio são investigadas pela Polícia Federal e pela Marinha, "
         "segundo o g1 RS.")
assert not any("hr13:00" in p for p in rec3["corpo"])
rec3["corpo"] = rec3["corpo"][:-1] + [bloco, rec3["corpo"][-1]]
rec3["fonte_nome"] = ("Fantástico/g1 (13/12/2026) e g1 RS (14/12/2026), "
                      "com informações da Marinha do Brasil")

assert slug1 not in {a["slug"] for a in artigos}
artigos = [alpha, rec1] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=600)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300])
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    return dur

dur = tts((rec1["titulo"] + ". " + " ".join(rec1["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k", BASE / "audios" / f"{slug1}.mp3")
home[slug1] = {"seconds": round(dur, 2), "src": f"/audios/{slug1}.mp3"}
html = gp.render_artigo(rec1, artigos)
assert html.count('name="portal:audio"') == 1 and f"{slug1}.mp3" in html
(BASE / "noticias" / f"{slug1}.html").write_text(html, encoding="utf-8")

dur = tts((rec2["titulo"] + ". " + " ".join(rec2["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723", BASE / "audios" / f"{slug2}-v2.mp3")
home[slug2] = {"seconds": round(dur, 2), "src": f"/audios/{slug2}-v2.mp3"}
html = gp.render_artigo(rec2, artigos)
html = html.replace(f"/audios/{slug2}.mp3", f"/audios/{slug2}-v2.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slug2}-v2.mp3" in html
(BASE / "noticias" / f"{slug2}.html").write_text(html, encoding="utf-8")

dur = tts((rec3["titulo"] + ". " + " ".join(rec3["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{slug3}-v3.mp3")
home[slug3] = {"seconds": round(dur, 2), "src": f"/audios/{slug3}-v3.mp3"}
html = gp.render_artigo(rec3, artigos)
html = html.replace(f"/audios/{slug3}.mp3", f"/audios/{slug3}-v3.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slug3}-v3.mp3" in html
(BASE / "noticias" / f"{slug3}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 13h")
