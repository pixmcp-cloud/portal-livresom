#!/usr/bin/env python3
"""Alerta laranja 14/12/2026 ~17h (ordem do Maikon): capa premium nova +
bloco de atualização + áudio -v4 na matéria do INMET de hoje, sem duplicar."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 242, len(artigos)

# capa premium nova (nome novo, cache) WebP <=120KB
img_nome = "inmet-aviso-laranja-tempestade-segunda-14-litoral-sul-v3.webp"
im = Image.open(BASE / "video/alerta-laranja-20261214/capa-alerta-laranja-site.jpg").convert("RGB")
assert im.size == (1200, 800)
for q in (84, 78, 72, 66, 60, 54):
    im.save(BASE / "images" / img_nome, "WEBP", quality=q)
    if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q, flush=True)

slug = "inmet-aviso-laranja-tempestade-segunda-14-litoral-sul"
rec = next(a for a in artigos if a["slug"] == slug)
bloco = ("Atualização — 14/12/2026 hr17:00: o alerta laranja segue valendo nesta "
 "segunda-feira (14) até as 23h59 e continua na terça-feira (15), com rajadas de "
 "vento de 60 a 100 quilômetros por hora, chuva forte e queda de granizo em "
 "Sombrio, Balneário Gaivota, Criciúma e todo o Sul catarinense. A Defesa Civil "
 "mantém risco moderado a alto de destelhamentos, queda de árvores, danos na rede "
 "elétrica e alagamentos até a madrugada de terça. No Oeste do estado, Chapecó "
 "acumulou 144,4 milímetros de chuva em 24 horas, e em São Carlos o temporal de "
 "domingo destruiu completamente uma casa. A instabilidade segue até quarta-feira "
 "(16), e o tempo firma na quinta-feira (17). Em emergência, acione a Defesa Civil "
 "pelo 199 ou o Corpo de Bombeiros pelo 193.")
assert bloco not in rec["corpo"]
rec["corpo"] = rec["corpo"][:-1] + [bloco, rec["corpo"][-1]]
rec["imagem"] = img_nome
rec["img_alt"] = ("Capa do alerta laranja: rua sob tempestade com palmeiras dobrando "
                  "ao vento e enxurrada, chamada de ventos de até 100 km/h no Sul de SC")
rec["urgente"] = True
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

dur = tts((rec["titulo"] + ". " + " ".join(rec["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723", BASE / "audios" / f"{slug}-v4.mp3")
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}-v4.mp3"}
html = gp.render_artigo(rec, artigos)
html = html.replace(f"/audios/{slug}.mp3", f"/audios/{slug}-v4.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slug}-v4.mp3" in html
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK alerta laranja 17h")
