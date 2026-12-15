#!/usr/bin/env python3
"""Matéria avulsa 15/12/2026 01:45 (ordem do Maikon): Joelmo Silveira eleito
presidente da Câmara de Sombrio por 6 a 4. Fonte: @camaradesombrio
(Instagram, 14/12/2026 13h42), foto enviada pelo Maikon."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 255, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

# Capa: foto real enviada pelo Maikon (1220x1219), corte 3:2 enviesado pro
# topo pra preservar rosto e tribuna.
src = Path.home() / "workspace/user/files/1001978449_20_o03h.jpg"
im = Image.open(src).convert("RGB")
w, h = im.size
nh = int(w * 2 / 3)
im = im.crop((0, 30, w, 30 + nh)).resize((1200, 800))
destino = BASE / "images" / "joelmo-silveira-presidente-camara-sombrio-2026.webp"
assert not destino.exists(), destino
for q in (82, 76, 70, 64, 58, 52, 46):
    im.save(destino, "WEBP", quality=q)
    if destino.stat().st_size <= 120_000: break
print(destino.name, destino.stat().st_size, "q", q, flush=True)

joelmo = {"slug": "joelmo-silveira-eleito-presidente-camara-sombrio-6-a-4",
 "titulo": "Joelmo Silveira é eleito presidente da Câmara de Sombrio por 6 votos a 4",
 "subtitulo": "Vereador venceu Donisete Gubert, que concorreu em candidatura avulsa, e comandará a Casa no próximo biênio; Mesa terá Matheus Rocha, Adriano Magrão e Chico do Maracujá",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Política", "categoria_key": "politica",
 "data": "2026-12-15", "hora": "01:45",
 "resumo": "Joelmo Silveira vence Donisete Gubert por 6 a 4 e é o novo presidente da Câmara de Sombrio para o próximo biênio"[:160],
 "imagem": "joelmo-silveira-presidente-camara-sombrio-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Câmara Municipal de Sombrio", "imagem_tipo": "foto",
 "corpo": [
  "O vereador Joelmo Silveira foi eleito presidente da Câmara Municipal de Sombrio para o próximo biênio. Ele venceu a disputa contra Donisete Gubert, que concorreu em candidatura avulsa, por 6 votos a 4.",
  "A Mesa Diretora terá ainda Matheus Rocha como vice-presidente, Adriano Magrão como primeiro secretário e Chico do Maracujá como segundo secretário.",
  "Joelmo se emocionou após o resultado, agradeceu a Deus e afirmou que presidir a Casa é a realização de um sonho, reforçando que ninguém deve desistir dos seus sonhos. Familiares acompanharam a sessão no plenário, assim como o ex-presidente Dimi Cardoso e o vice-prefeito Jeriel Isoppo.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Câmara Municipal de Sombrio. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Câmara Municipal de Sombrio (@camaradesombrio)",
 "fonte_url": "https://www.instagram.com/p/Dg8cgzUD1Hg/",
 "destaque": False, "secao": "grid", "ordem": 134,
 "img_alt": "Vereador Joelmo Silveira discursando na tribuna da Câmara Municipal de Sombrio, com bandeiras ao fundo",
 "cidades_keys": ["sombrio"],
 "label": "Política · Sombrio · 15/12, 01:45", "data_cat": "", "data_city": ""}

novos = [joelmo]
slugs = {a["slug"] for a in artigos}
assert all(r["slug"] not in slugs for r in novos)
artigos = [alpha] + novos + artigos[1:]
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

# Política: Irked Stewpot
vozes = {joelmo["slug"]: "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"}
for r in novos:
    dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
              vozes[r["slug"]], BASE / "audios" / f"{r['slug']}.mp3")
    home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
    html = gp.render_artigo(r, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
    (BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")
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
print("OK joelmo")
