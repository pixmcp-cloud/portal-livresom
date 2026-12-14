#!/usr/bin/env python3
"""Matéria nova (ordem Maikon 14/12 18:13/18:15): moradores e turistas
apreciam a decoração de Natal de Balneário Gaivota. Vídeo @specknews."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 244, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

# capa inédita: frame real do vídeo (multidão diante do portal iluminado)
raw = BASE / "video/natal-dunas-aereo-20261214/frame-9.jpg"
im = Image.open(raw).convert("RGB")
w, h = im.size
# recorte 3:2 centrado na faixa do portal + multidão
nh = int(w * 2 / 3)
top = int(h * 0.34)
im = im.crop((0, top, w, top + nh)).resize((1200, 800))
img_nome = "natal-gaivota-decoracao-moradores-turistas-2026.webp"
for q in (82, 76, 70, 64, 58, 52):
    im.save(BASE / "images" / img_nome, "WEBP", quality=q)
    if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q, flush=True)

slug = "moradores-turistas-decoracao-natal-balneario-gaivota"
titulo = "Moradores e turistas lotam a beira-mar para apreciar a decoração de Natal de Balneário Gaivota"
sub = "Portal de entrada iluminado com “Feliz Natal”, laços de luz e a orla cheia de famílias passeando e fotografando viraram o retrato das noites do Natal Dunas Encantadas"
corpo = [
 "A decoração de Natal de Balneário Gaivota virou programa de fim de tarde para moradores e turistas. Na beira-mar, o portal de entrada iluminado, com o letreiro “Feliz Natal” aceso e laços vermelhos de luz ao longo da passarela, reúne famílias inteiras passeando, fotografando e registrando o momento com o celular.",
 "As imagens aéreas mostram a dimensão da festa: a multidão se espalha pela praça e pelas ruas do entorno, com a orla iluminada de ponta a ponta e o movimento seguindo noite adentro. É o clima do Natal Dunas Encantadas, que acendeu as luzes da cidade com a chegada do Papai Noel e segue atraindo visitantes de toda a região.",
 "Para quem ainda não foi, vale o passeio: a decoração fica na área central da beira-mar, com espaço para caminhar com as crianças, tirar fotos e aproveitar o comércio do entorno. Balneário Gaivota mostra, mais uma vez, por que o Natal virou um dos cartões-postais do verão no sul de Santa Catarina.",
 "Por Maikon Cristian — Portal LivreSom. Vídeo: @specknews (Rodrigo Speck), no Instagram. Narração: repórter do Portal LivreSom.",
]
r = {"slug": slug, "titulo": titulo, "subtitulo": sub,
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota",
 "categoria": "Cidade", "categoria_key": "cidade",
 "data": "2026-12-14", "hora": "18:20", "resumo": sub[:160],
 "imagem": img_nome, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Foto: frame do vídeo de @specknews / Instagram",
 "imagem_tipo": "real", "corpo": corpo,
 "fonte_nome": "@specknews (Rodrigo Speck) — Instagram",
 "fonte_url": "https://www.instagram.com/reel/Dg6LP3ise4z/",
 "destaque": False, "secao": "grid", "ordem": 123,
 "img_alt": "Multidão diante do portal de entrada de Balneário Gaivota iluminado com letreiro Feliz Natal e laços vermelhos de luz à noite",
 "cidades_keys": ["gaivota"],
 "label": "Cidade · Balneário Gaivota · 14/12, 18:20", "data_cat": "", "data_city": ""}
assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, r] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
bruto = destino.with_name(".bruto-" + destino.name)
assert not destino.exists()
x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                    "--text-stdin", "--language", "pt_BR",
                    "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                   input=(titulo + ". " + " ".join(corpo)).replace("Maikon", "Máikon"),
                   capture_output=True, text=True, timeout=600)
assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300])
y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                    str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
assert y.returncode == 0, y.stderr[:300]
bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration", "-of", "csv=p=0", str(destino)],
                           capture_output=True, text=True).stdout)
print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

html = gp.render_artigo(r, artigos)
assert html.count('name="portal:audio"') == 1
video_html = ('<h2>Assista: a decoração de Natal de Balneário Gaivota vista de cima</h2>'
 '<video controls playsinline preload="metadata" poster="../images/' + img_nome + '" '
 'style="width:100%;max-width:480px;display:block;margin:16px auto;border-radius:12px">'
 '<source src="../video/natal-dunas-aereo-specknews-20261214.mp4" type="video/mp4">'
 'Seu navegador não suporta vídeo.</video>'
 '<p><em>Vídeo: <a href="https://www.instagram.com/reel/Dg6LP3ise4z/" target="_blank" rel="noopener">@specknews</a> '
 '(Rodrigo Speck), no Instagram.</em></p>')
assert "</article>" in html
html = html.replace("</article>", video_html + "</article>", 1)
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK materia nova natal gaivota")
