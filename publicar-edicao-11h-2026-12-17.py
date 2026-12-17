#!/usr/bin/env python3
"""Edição 11h 17/12/2026: itens 305 (Sombrio, luto PCSC, velório hoje) e
306 (Gaivota, Sem Marcação/ACIBG hoje 20h) da coleta das 10:21."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 335, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-11h-20261217"
novos = [
 {"slug": "sombrio-luto-policial-civil-edevaldo-scheffer-ramos-velorio-guarita",
  "raw": RAW / "media-generation-photo-realistic-news-photograp-0-37545442-34b6-4efa-80d0-6d7324e1349b.webp",
  "titulo": "Sombrio se despede do policial civil Edevaldo Scheffer Ramos; velório é nesta quinta, das 13h às 17h, na Guarita",
  "subtitulo": "Agente lotado na Delegacia de Polícia de Sombrio morreu na quarta-feira (16); 19ª Delegacia Regional de Araranguá divulgou nota de pesar",
  "cidade": "Sombrio", "cidade_key": "sombrio",
  "categoria": "Serviço", "categoria_key": "servico",
  "resumo": "Velório do policial civil Edevaldo Scheffer Ramos nesta quinta (17), das 13h às 17h, no Salão Paroquial da Guarita, em Sombrio",
  "corpo": [
   "⏳ Validade deste serviço: velório nesta quinta-feira, 17 de dezembro de 2026, das 13h às 17h, no Salão Paroquial da Guarita, em Sombrio.",
   "Sombrio se despede nesta quinta-feira (17) do policial civil Edevaldo Scheffer Ramos, lotado na Delegacia de Polícia do município. Ele morreu na quarta-feira (16), e a 19ª Delegacia Regional de Polícia de Araranguá divulgou nota de pesar pela perda do colega.",
   "O velório acontece das 13h às 17h, no Salão Paroquial da Guarita, onde familiares, amigos e colegas de farda podem prestar as últimas homenagens. A Polícia Civil manifestou solidariedade à família neste momento de luto.",
   "O Portal LivreSom se solidariza com familiares, amigos e colegas de trabalho de Edevaldo Scheffer Ramos.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Polícia Civil de Santa Catarina. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Polícia Civil de Santa Catarina (@pcsc.ararangua)",
  "fonte_url": "https://www.instagram.com/p/DhDOl_-psfW/",
  "ordem": 216,
  "img_alt": "Pessoas de roupa escura chegando a salão paroquial com flores brancas na entrada para um velório",
  "label": "Serviço · Sombrio · 17/12, 11:00"},
 {"slug": "balneario-gaivota-sem-marcacao-acibg-comercio-associativismo-quinta-20h",
  "raw": RAW / "media-generation-photo-realistic-news-photograp-0-80ac04e9-c4ed-4082-9615-5163e6da9421.webp",
  "titulo": "Comércio e associativismo em pauta: presidente da ACIBG é o convidado do Sem Marcação nesta quinta, às 20h, na Gaivota",
  "subtitulo": "Moacir Lenzi Sant'Ana conversa ao vivo no programa da Gaiva TV sobre o momento do comércio de Balneário Gaivota na abertura da temporada",
  "cidade": "Balneário Gaivota", "cidade_key": "balneario-gaivota",
  "categoria": "Comércio", "categoria_key": "comercio",
  "resumo": "Presidente da ACIBG, Moacir Lenzi Sant'Ana, fala de comércio e associativismo no Sem Marcação desta quinta (17), às 20h, ao vivo",
  "corpo": [
   "⏳ Validade desta agenda: programa nesta quinta-feira, 17 de dezembro de 2026, às 20h, com transmissão ao vivo pelo YouTube da Gaiva TV.",
   "O comércio de Balneário Gaivota entra em pauta nesta quinta-feira (17), às 20h, no programa Sem Marcação, da Gaiva TV. O convidado é Moacir Lenzi Sant'Ana, presidente da Associação Empresarial de Balneário Gaivota, a ACIBG.",
   "A conversa gira em torno do comércio local e do associativismo, em plena abertura da temporada de verão, quando a cidade recebe o maior movimento do ano e os empresários se preparam para as festas de fim de ano na beira-mar.",
   "A transmissão é ao vivo pelo canal da Gaiva TV no YouTube, aberta para comerciantes, associados e moradores acompanharem e participarem.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Gaiva TV. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Gaiva TV (@gaiva.tv)",
  "fonte_url": "https://www.instagram.com/p/DhDK7RgDlGE/",
  "ordem": 215,
  "img_alt": "Apresentadora e convidado conversando em estúdio de TV local com microfones e vista da praia ao fundo",
  "label": "Comércio · Balneário Gaivota · 17/12, 11:00"},
]
arts = []
for n in novos:
    slug = n.pop("slug"); raw = n.pop("raw")
    assert slug not in [a["slug"] for a in artigos]
    out = BASE / f"images/{slug}.webp"
    if not out.exists():
        im = Image.open(raw).convert("RGB").resize((1200, 800))
        for q in (80, 74, 68, 62, 56, 50):
            im.save(out, "WEBP", quality=q)
            if out.stat().st_size <= 120_000: break
    print("capa", slug, out.stat().st_size, flush=True)
    art = {"slug": slug, "data": "2026-12-17", "hora": "11:00",
           "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
           "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
           "destaque": False, "secao": "grid", "data_cat": "", "data_city": "", **n}
    art["resumo"] = art["resumo"][:160]
    arts.append(art)
artigos = [alpha] + arts + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for art in arts:
    slug = art["slug"]
    destino = BASE / "audios" / f"{slug}.mp3"
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (art["titulo"] + ". " + " ".join(art["corpo"][1:])).replace("Maikon", "Máikon")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                            "--language", "pt_BR", "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                           input=texto, capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", slug, x.stdout.strip()[:300], flush=True)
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
print("OK edicao 11h 17/12")
