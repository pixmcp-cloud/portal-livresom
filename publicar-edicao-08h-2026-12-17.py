#!/usr/bin/env python3
"""Edição 08h 17/12/2026: crédito suplementar de R$ 2,8 milhões em Sombrio
(item 302, Decreto nº 149/2026 no DOM/SC — R$ 2,7 mi Ensino Fundamental,
R$ 100 mil Turismo, excesso de arrecadação)."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 333, len(artigos)
slug = "sombrio-credito-suplementar-2-8-milhoes-educacao-turismo-decreto-149"
assert slug not in [a["slug"] for a in artigos]
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
raw = BASE / "capas-raw-08h-20261217/media-generation-photo-realistic-news-photograp-0-488c9d9a-24cf-4520-b81e-ba2a1efa6fd7.webp"
out = BASE / f"images/{slug}.webp"
if not out.exists():
    im = Image.open(raw).convert("RGB").resize((1200, 800))
    for q in (80, 74, 68, 62, 56, 50):
        im.save(out, "WEBP", quality=q)
        if out.stat().st_size <= 120_000: break
print("capa", slug, out.stat().st_size, flush=True)
art = {"slug": slug,
 "titulo": "Sombrio abre crédito de R$ 2,8 milhões: R$ 2,7 milhões vão para o Ensino Fundamental e R$ 100 mil para o Turismo",
 "subtitulo": "Decreto nº 149/2026, da prefeita Gislane Dias da Cunha, usa o excesso de arrecadação para reforçar o orçamento vigente do município",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Educação", "categoria_key": "educacao",
 "data": "2026-12-17", "hora": "08:00",
 "resumo": "Sombrio abre crédito suplementar de R$ 2,8 milhões: R$ 2,7 milhões para o Ensino Fundamental e R$ 100 mil para o Turismo"[:160],
 "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "A Prefeitura de Sombrio reforçou o orçamento vigente com um crédito suplementar de 2 milhões e 800 mil reais. O Decreto nº 149/2026, assinado pela prefeita Gislane Dias da Cunha na terça-feira (15) e publicado no Diário Oficial dos Municípios de Santa Catarina, direciona a maior parte do valor para a educação municipal.",
  "São 2 milhões e 700 mil reais para a Gerência de Educação, na dotação de Manutenção do Ensino Fundamental. Os outros 100 mil reais vão para a Diretoria de Turismo, na gestão da pasta. Segundo o decreto, os recursos vêm do excesso de arrecadação — ou seja, do que o município arrecadou acima do previsto — e o crédito já está em vigor desde a publicação.",
  "O reforço chega no fechamento do ano, quando a rede municipal encerra o calendário letivo e a cidade se prepara para a temporada de verão, com a Caravana do Natal Encantado percorrendo os bairros nesta quinta-feira (17), a partir das 19 horas. A Lei Orçamentária que autoriza a abertura do crédito é a nº 2.790, de 17 de dezembro de 2025.",
  "Por Máikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Decreto nº 149/2026, Prefeitura de Sombrio)",
 "fonte_url": "https://staticdom.consorciociga.gov.br/?r=site/autopublicacaoAssinado&id=9106654",
 "destaque": False, "secao": "grid", "ordem": 213,
 "img_alt": "Professora e alunos de escola pública municipal em sala de aula pela manhã",
 "label": "Educação · Sombrio · 17/12, 08:00", "data_cat": "", "data_city": ""}
artigos = [alpha, art] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (art["titulo"] + ". " + " ".join(art["corpo"])).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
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
html = gp.render_artigo(art, artigos)
assert html.count('name="portal:audio"') == 1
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
print("OK edicao 08h 17/12")
