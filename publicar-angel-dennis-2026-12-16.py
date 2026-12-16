#!/usr/bin/env python3
"""Matéria pro feed (16/12/2026), autoria de Jorge Pimentel:
Angel Dennis no Seminário Internacional do Desporto Escolar 2026,
em Foz do Iguaçu, com ligação local (projeto de vôlei da APAV, em
Meleiro). Texto fiel ao enviado, fotos enviadas pelo Maikon.
Fonte só citada em texto, sem link. Sincronizada com a main 4ee3595."""
import importlib.util, json, subprocess, re
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 299, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

SLUG = "angel-dennis-emociona-seminario-internacional-desporto-escolar-meleiro"
TITULO = "Angel Dennis emociona público em Seminário Internacional do Desporto Escolar"
SUB = "Atleta olímpico e campeão mundial, treinador do projeto de vôlei da APAV em Meleiro, contou sua trajetória de superação no evento em Foz do Iguaçu, a convite de Giba"
CORPO = [
 "O atleta olímpico e campeão mundial Angel Dennis participa do Seminário Internacional do Desporto Escolar 2026, em Foz do Iguaçu, a convite do também campeão mundial Giba do vôlei. O evento reúne personalidades, dirigentes e gestores esportivos de diferentes partes do mundo para compartilhar experiências e discutir o esporte escolar.",
 "Durante o seminário, Dennis emocionou os presentes ao contar sua trajetória de superação e determinação no esporte. Sua história inspira atletas e profissionais e também se reflete no trabalho como treinador e comandante do projeto de vôlei da APAV, em Meleiro.",
 "A participação representa uma oportunidade enriquecedora de troca de conhecimentos e reforça seu compromisso com a formação de crianças e jovens por meio do esporte.",
 "O seminário é promovido pela Confederação Brasileira do Desporto Escolar (CBDE), em parceria com a Federação Internacional do Esporte Escolar (ISF).",
 "Por Jorge Pimentel — Portal LivreSom. Narração: repórter do Portal LivreSom."]

GALERIA = [
 ("angel-dennis-premiados-palco-seminario-20261216.webp",
  "Premiados com troféus no palco do seminário, em Foz do Iguaçu"),
 ("angel-dennis-trofeus-global-sports-20261216.webp",
  "Angel Dennis, ao centro, com troféu do evento"),
 ("angel-dennis-global-sports-experience-20261216.webp",
  "Angel Dennis, à direita, com troféu em frente ao painel do evento"),
 ("angel-dennis-trofeu-seminario-escolar-20261216.webp",
  "Angel Dennis com o troféu recebido no seminário")]

nova = {"slug": SLUG, "titulo": TITULO, "subtitulo": SUB, "resumo": SUB[:160],
    "cidade": "Meleiro", "cidade_key": "meleiro", "cidades_keys": ["meleiro"],
    "categoria": "Esporte", "categoria_key": "esporte",
    "data": "2026-12-16", "hora": "15:19",
    "imagem": "angel-dennis-seminario-desporto-escolar-20261216.webp",
    "img_w": 960, "img_h": 1280,
    "imagem_credito": "Divulgação", "imagem_tipo": "foto",
    "fonte_nome": "Confederação Brasileira do Desporto Escolar (CBDE) e Federação Internacional do Esporte Escolar (ISF)",
    "fonte_url": "",
    "destaque": False, "secao": "grid", "ordem": 179,
    "img_alt": "Angel Dennis segurando troféu no palco do Seminário Internacional do Desporto Escolar, em Foz do Iguaçu",
    "label": "Esporte · Meleiro · 16/12, 15:19",
    "data_cat": "", "data_city": "",
    "autor": "Jorge Pimentel", "autor_url": "/pimentel.html",
    "autor_foto": "/jorge-pimentel-colunista-20261215-480.webp",
    "galeria": [{"imagem": g, "legenda": leg, "credito": "Divulgação"}
                for g, leg in GALERIA],
    "corpo": CORPO}
assert SLUG not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{SLUG}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (TITULO + ". " + " ".join(CORPO)).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vdc_13210_pt_br"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:300], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
home[SLUG] = {"seconds": round(dur, 2), "src": f"/audios/{SLUG}.mp3"}
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

html = gp.render_artigo(nova, artigos)
assert html.count('name="portal:audio"') == 1 and f"{SLUG}.mp3" in html
assert "jorge-pimentel-colunista-20261215-480.webp" in html
assert 'href="/pimentel.html"' in html
# Galeria de fotos enviadas, responsiva, antes das relacionadas
figs = "".join(
    f'<figure style="margin:0"><img src="../images/{g}" alt="{leg}" '
    f'loading="lazy" style="width:100%;height:auto;border-radius:12px;display:block">'
    f'<figcaption style="font-size:.85em;opacity:.8;margin-top:6px">{leg}. '
    f'Foto: Divulgação</figcaption></figure>' for g, leg in GALERIA)
galeria = ('<section aria-label="Galeria de fotos" style="margin:24px 0">'
           '<h2 style="margin:0 0 12px">Galeria</h2>'
           '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px">'
           + figs + "</div></section>\n")
marca = "<!-- ============ NOTÍCIAS RELACIONADAS ============ -->"
assert marca in html
html = html.replace(marca, galeria + marca, 1)
(BASE / "noticias" / f"{SLUG}.html").write_text(html, encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|maikon|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK materia angel dennis")
