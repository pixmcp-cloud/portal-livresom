#!/usr/bin/env python3
"""Edição 00h 14/12/2026: relatos dos sobreviventes do Alalunga V ao Fantástico
(item 170 da coleta 23:21, fonte conferida) + horóscopo de 14/12 renovado
(12 signos, voz Homespun Basket). Voz Polícia: Stalwart Gong."""
import importlib.util, json, subprocess, shutil
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
for a in artigos: a["destaque"] = False
alpha["destaque"] = True; alpha["ordem"] = 99

# imagem foto-realista inédita gerada e conferida visualmente -> 1200x800 webp <=120KB
raw = BASE / "images/media-generation-alalunga-v-sobreviventes-janga-0-26749910-7774-45dd-bfe9-1a0462661ff6.webp"
img_nome = "alalunga-v-sobreviventes-jangada-improvisada-buscas.webp"
im = Image.open(raw).convert("RGB")
w, h = im.size; alvo = 3/2
if w/h > alvo:
    nw = int(h*alvo); im = im.crop(((w-nw)//2, 0, (w-nw)//2+nw, h))
else:
    nh = int(w/alvo); im = im.crop((0, (h-nh)//2, w, (h-nh)//2+nh))
im = im.resize((1200, 800))
for q in (82, 76, 70, 64, 58):
    im.save(BASE / "images" / img_nome, "WEBP", quality=q)
    if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q)

slug = "alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15"
titulo = ("Sobreviventes do Alalunga V relatam que não houve tempo de pegar coletes; "
          "buscas pelos 15 continuam")
sub = ("Reportagem do Fantástico ouviu pescadores, familiares e equipes de resgate neste "
       "domingo (13); grupo se salvou em jangada improvisada com cilindros de gás e madeira")
rec = {"slug": slug, "titulo": titulo, "subtitulo": sub,
 "cidade": "Sul de SC", "cidade_key": "sul-de-sc",
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-14", "hora": "00:00", "resumo": sub[:160],
 "imagem": img_nome, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Os sobreviventes do naufrágio do pesqueiro Alalunga V contaram, em reportagem do Fantástico exibida neste domingo (13), como conseguiram se manter vivos no mar até o resgate. Segundo os pescadores, ondas fortes viraram a embarcação a cerca de 74 quilômetros da costa gaúcha, na altura de Tramandaí, e a água invadiu tudo em menos de um minuto — sem tempo de pegar os coletes salva-vidas.",
  "Um dos sobreviventes relatou ainda que o bote de emergência estava preso ao barco por um cabo de aço, o que dificultou a retirada do equipamento. Sem os coletes e sem o bote, parte da tripulação se agarrou a objetos que flutuavam e improvisou uma jangada com dois cilindros de gás vazios e pedaços de madeira. Foi sobre essa estrutura que o grupo permaneceu à deriva por cerca de 36 horas, até ser avistado e resgatado pelo pesqueiro Eduarda II, que já participava das buscas.",
  "O balanço segue inalterado: o Alalunga V, que saiu de Itajaí em 12 de novembro para a pesca do atum com 25 pessoas a bordo, naufragou na quarta-feira (9). Dez tripulantes foram resgatados com vida na quinta-feira (10); o mestre da embarcação, de 53 anos, morreu depois, já em terra, e outros 15 pescadores continuam desaparecidos. Cinco sobreviventes já receberam alta hospitalar e quatro seguiam internados, sem risco de morrer, conforme a última atualização médica divulgada no domingo.",
  "As buscas pelos 15 desaparecidos continuam sem previsão de encerramento, com cerca de 70 militares da Marinha e da Força Aérea Brasileira mobilizados em uma área de aproximadamente 6 mil quilômetros quadrados no litoral do Rio Grande do Sul. Destroços avistados no mar são fotografados e filmados para orientar as buscas e a investigação, sem retirada de material até o momento da reportagem. As causas do naufrágio ainda são desconhecidas e seguem sob apuração.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Fantástico/g1. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Fantástico/g1 (reportagem de 13/12/2026, 20h55)",
 "fonte_url": "https://webradioclip.orplay.com.br/news/viewAuto/sem-coletes-e-a-deriva-por-36-horas-em-jangada-improvisada-como-pescadores-sobreviveram-a-naufragio-no-rs-15-seguem-desaparecidos",
 "destaque": False, "secao": "grid", "ordem": 97,
 "img_alt": "Jangada improvisada de madeira e cilindros de gás flutuando em mar agitado, com helicóptero de busca ao fundo",
 "cidades_keys": [],
 "label": "Polícia · Sul de SC · 14/12, 00:00",
 "data_cat": "", "data_city": ""}
assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, rec] + artigos[1:]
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

texto = (titulo + ". " + " ".join(rec["corpo"])).replace("Maikon", "Máikon")
dur = tts(texto, "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{slug}.mp3")
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
html = gp.render_artigo(rec, artigos)
assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")

# Horóscopo 14/12/2026
shutil.copy("/tmp/horoscopo-14.json", BASE / "horoscopo.json")
subprocess.run(["python3", "scripts/gerar-horoscopo-html.py", "--json", "horoscopo.json",
                "--index", "horoscopo.html"], cwd=BASE, check=True)
pagina = (BASE / "horoscopo.html").read_text(encoding="utf-8")
assert "14/12/2026" in pagina and "13/12/2026" not in pagina.split("HOROSCOPO-INICIO")[1].split("HOROSCOPO-FIM")[0]
dados = json.loads((BASE / "horoscopo.json").read_text(encoding="utf-8"))
pasta = BASE / "audios/horoscopo/2026-12-14"; pasta.mkdir(parents=True, exist_ok=True)
signs = {}
for s in dados["signos"]:
    partes = [f"Horóscopo do Portal LivreSom para segunda-feira, 14 de dezembro de 2026. {s['nome']}, de {s['datas']}."]
    for t in s["topicos"]:
        partes.append(f"{t['rotulo']}: {t['texto']}")
    partes.append("Narração: repórter do Portal LivreSom.")
    d = tts(" ".join(partes), "avocado_v2:myrtle", pasta / f"{s['slug']}.mp3")
    signs[s["slug"]] = {"src": f"/audios/horoscopo/2026-12-14/{s['slug']}.mp3", "seconds": round(d)}
(BASE / "horoscopo-audio.json").write_text(
    json.dumps({"edition": "2026-12-14", "signs": signs}, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
print("CONCLUIDO")
