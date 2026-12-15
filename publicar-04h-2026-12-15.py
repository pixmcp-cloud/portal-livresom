#!/usr/bin/env python3
"""Edição 04h 15/12/2026: nomeação Kiria Finger Garcia (item 211 da coleta).
Fonte: Diário Oficial dos Municípios/SC, Decreto 212/2026, ato 9096641."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 256, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

src = Path("/tmp/portal-04h/media-generation-kiria-finger-garcia-arroio-sil-0-3ca95b47-f897-47da-b065-316d7a3269af.webp")
im = Image.open(src).convert("RGB")
w, h = im.size
nh = int(w * 2 / 3)
im = im.crop((0, max(0,(h-nh)//2), w, max(0,(h-nh)//2) + nh)).resize((1200, 800))
destino = BASE / "images" / "kiria-finger-garcia-secretaria-desenvolvimento-social-arroio-silva-2026.webp"
assert not destino.exists(), destino
for q in (82, 76, 70, 64, 58, 52, 46):
    im.save(destino, "WEBP", quality=q)
    if destino.stat().st_size <= 120_000: break
print(destino.name, destino.stat().st_size, "q", q, flush=True)

r = {"slug": "kiria-finger-garcia-secretaria-desenvolvimento-social-arroio-silva",
 "titulo": "Kiria Finger Garcia é nomeada secretária de Desenvolvimento Social de Balneário Arroio do Silva",
 "subtitulo": "Nomeação foi feita pelo Decreto nº 212, de 14 de dezembro de 2026, assinado pelo prefeito Jorge Luiz Freitas e publicado no Diário Oficial dos Municípios",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
 "categoria": "Política", "categoria_key": "politica",
 "data": "2026-12-15", "hora": "04:00",
 "resumo": "Decreto nº 212/2026 nomeia Kiria Finger Garcia para comandar a Secretaria de Desenvolvimento Social de Balneário Arroio do Silva"[:160],
 "imagem": destino.name, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "A Prefeitura de Balneário Arroio do Silva tem nova secretária de Desenvolvimento Social. Kiria Finger Garcia foi nomeada para o cargo pelo Decreto nº 212, de 14 de dezembro de 2026, assinado pelo prefeito Jorge Luiz Freitas.",
  "O ato foi publicado no Diário Oficial dos Municípios de Santa Catarina na tarde desta segunda-feira (14), às 17h10. No mesmo dia, outro decreto municipal, o de nº 211/2026, cessou os efeitos do Decreto nº 243, de 13 de dezembro de 2021.",
  "A Secretaria de Desenvolvimento Social é a pasta responsável pelas políticas de assistência social do município, com atendimento às famílias em situação de vulnerabilidade e os programas sociais da rede municipal.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Decreto nº 212/2026)",
 "fonte_url": "https://diariomunicipal.sc.gov.br/atos/9096641",
 "destaque": False, "secao": "grid", "ordem": 135,
 "img_alt": "Mão assinando documento oficial sobre mesa de repartição pública, com bandeiras do Brasil e de Santa Catarina ao fundo",
 "cidades_keys": ["arroio-do-silva"],
 "label": "Política · Balneário Arroio do Silva · 15/12, 04:00", "data_cat": "", "data_city": ""}

novos = [r]
slugs = {a["slug"] for a in artigos}
assert all(x["slug"] not in slugs for x in novos)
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

for x in novos:
    dur = tts((x["titulo"] + ". " + " ".join(x["corpo"])).replace("Maikon", "Máikon"),
              "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k", BASE / "audios" / f"{x['slug']}.mp3")
    home[x["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{x['slug']}.mp3"}
    html = gp.render_artigo(x, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{x['slug']}.mp3" in html
    (BASE / "noticias" / f"{x['slug']}.html").write_text(html, encoding="utf-8")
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
print("OK 04h")
