#!/usr/bin/env python3
"""Continuação da edição 06h: TTS (retry após sobrecarga), páginas, sitemaps."""
import importlib.util, json, subprocess, re, time
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
assert len(artigos) == 260 and artigos[1]["slug"] == "bom-dia-amesc-2026-12-15"
bom = artigos[1]
alerta = next(a for a in artigos if a["slug"] == "inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota")
assert any("hr06:00" in p for p in alerta["corpo"])
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    if destino.exists():
        dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(destino)],capture_output=True,text=True).stdout)
        print("existe", destino.name, destino.stat().st_size, round(dur,2), flush=True); return dur
    bruto = destino.with_name(".bruto-" + destino.name)
    for tentativa in range(1, 5):
        x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin",
                            "--language","pt_BR","--voice",voz],
                           input=texto, capture_output=True, text=True, timeout=900)
        if x.returncode == 0 and bruto.exists(): break
        print("tts falhou", tentativa, x.stderr[:200], flush=True)
        if bruto.exists(): bruto.unlink()
        time.sleep(45 * tentativa)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300])
    print("tts", destino.name, x.stdout.strip()[:200], flush=True)
    y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(destino)],capture_output=True,text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur,2), flush=True)
    return dur

dur = tts((bom["titulo"]+". "+" ".join(bom["corpo"])).replace("Maikon","Máikon"),
          "avocado_v2:vdc_5723_pt_br_2324b424", BASE/"audios"/f"{bom['slug']}.mp3")
home[bom["slug"]] = {"seconds": round(dur,2), "src": f"/audios/{bom['slug']}.mp3"}
html = gp.render_artigo(bom, artigos); assert html.count('name="portal:audio"') == 1
(BASE/"noticias"/f"{bom['slug']}.html").write_text(html, encoding="utf-8")

slug_a = alerta["slug"]
dur = tts((alerta["titulo"]+". "+" ".join(alerta["corpo"])).replace("Maikon","Máikon"),
          "avocado_v2:vdc_5723", BASE/"audios"/f"{slug_a}-v5.mp3")
home[slug_a] = {"seconds": round(dur,2), "src": f"/audios/{slug_a}-v5.mp3"}
html = gp.render_artigo(alerta, artigos).replace(f"/audios/{slug_a}.mp3", f"/audios/{slug_a}-v5.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slug_a}-v5.mp3" in html
(BASE/"noticias"/f"{slug_a}.html").write_text(html, encoding="utf-8")

(BASE/"home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
antes = (BASE/"sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam: novo = novo.replace("</urlset>", "".join(faltam)+"</urlset>")
(BASE/"sitemap.xml").write_text(novo, encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK finalizar 06h, bm preservadas", len(faltam))
