#!/usr/bin/env python3
"""Edição 13h 17/12/2026: Desafio da Costa de Torres (novo, Esporte) +
atualização da Abertura do Verão de Torres com a Operação Verão Total
(governador Eduardo Leite, fonte primária estado.rs.gov.br) na URL original."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 341, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-13h-20261217"
slug = "torres-desafio-da-costa-travessia-natacao-molhes-guarita-sabado"
assert slug not in [a["slug"] for a in artigos]
out = BASE / f"images/{slug}.webp"
if not out.exists():
    im = Image.open(RAW / "media-generation-photo-realistic-news-photograp-0-189a1984-acae-450f-8205-ac55de7aaf69.webp").convert("RGB").resize((1200, 800))
    for q in (80, 74, 68, 62, 56, 50):
        im.save(out, "WEBP", quality=q)
        if out.stat().st_size <= 120_000: break
print("capa", slug, out.stat().st_size, flush=True)
art = {"slug": slug, "data": "2026-12-17", "hora": "13:00",
 "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
 "titulo": "Desafio da Costa leva nadadores da Praia dos Molhes à Guarita neste sábado, em Torres",
 "subtitulo": "Travessia de natação em mar aberto tem briefing às 5h30 na SAPT e largada às 6h20, sem cronometragem nem caráter de competição",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Esporte", "categoria_key": "esporte",
 "resumo": "Desafio da Costa, travessia de natação em mar aberto em Torres, é neste sábado (19), dos Molhes à Guarita, com largada às 6h20",
 "corpo": [
  "⏳ Validade deste serviço: Desafio da Costa de Torres neste sábado, 19 de dezembro de 2026, com briefing às 5h30 e largada às 6h20; em caso de necessidade, a prova pode ser transferida para o domingo, 20 de dezembro.",
  "Torres recebe neste sábado (19) o Desafio da Costa, travessia de natação em mar aberto que liga a Praia dos Molhes à Praia da Guarita, passando por alguns dos cartões-postais do litoral gaúcho: o Morro do Farol, a Prainha, as Furnas e a Praia da Cal.",
  "O ponto de encontro para o briefing é às 5h30, na Sociedade Amigos da Praia de Torres, a SAPT, com largada prevista para as 6h20. Se as condições exigirem, a prova pode ser transferida para o domingo (20).",
  "A travessia não tem cronometragem nem caráter de competição. Os nadadores podem usar nadadeiras, escolher a extensão que desejam percorrer e retornar ao barco de apoio, a Marina III, a qualquer momento.",
  "A segurança é feita por equipe especializada, com apoio de caiaques e do barco, além da exigência de boia de sinalização individual para cada participante.",
  "Serviço — Desafio da Costa: sábado, 19 de dezembro, briefing às 5h30 na SAPT e largada às 6h20, da Praia dos Molhes à Praia da Guarita, em Torres. Inscrições a R$ 300, com vagas limitadas.",
  "Por Máikon Cristian — Portal LivreSom, com informações do Da Praia News. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Da Praia News",
 "fonte_url": "https://www.folhadolitoralnorte.com.br/noticia/4881f5bb-093b-4b03-a901-94c77c95232f",
 "ordem": 221,
 "img_alt": "Nadadores de águas abertas com boias laranja e caiaques de apoio ao amanhecer, com formações rochosas e farol ao fundo",
 "label": "Esporte · Torres · 17/12, 13:00"}
art["resumo"] = art["resumo"][:160]

# Atualização na URL original: Operação Verão Total no mesmo ato de sábado
upd = next(a for a in artigos if a["slug"] == "abertura-verao-torres-parque-guarita-19-dezembro")
assert "Operação Verão Total" not in " ".join(upd["corpo"])
upd["subtitulo"] = "Governador Eduardo Leite e vice Gabriel Souza lançam a Operação Verão Total 2026/2027 no ato de sábado (19), às 10h, na praia da Guarita"
upd["resumo"] = "Abertura do Verão de Torres, sábado (19) às 10h na Guarita, terá o lançamento da Operação Verão Total com o governador Eduardo Leite"[:160]
upd["corpo"] = upd["corpo"][:-1] + [
 "Atualização — 17/12/2026, 13h: o ato de sábado (19), às 10h, na praia da Guarita, também marca o lançamento da Operação Verão Total 2026/2027 do governo do Rio Grande do Sul, com a presença do governador Eduardo Leite e do vice-governador Gabriel Souza, conforme o Portal do Estado do Rio Grande do Sul.",
 "A operação mobiliza dezenas de órgãos estaduais para reforçar os serviços públicos, a segurança e a oferta de atividades aos veranistas durante a temporada de calor, com estrutura ampliada de atendimento ao público e parceria da Prefeitura de Torres. O secretário-chefe da Casa Civil, Ranolfo Vieira Júnior, que coordena a Operação Verão neste ano, e outros secretários também participam do lançamento.",
 "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres e do Portal do Estado do Rio Grande do Sul. Narração: repórter do Portal LivreSom."]
upd["audio"] = "abertura-verao-torres-parque-guarita-19-dezembro-v3.mp3"

artigos = [alpha, art] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
jobs = [(art, "avocado_v2:vdc_13210_pt_br", f"{slug}.mp3"),
        (upd, "avocado_v2:vdc_5723_pt_br_2324b424", upd["audio"])]
for a, voz, audio_nome in jobs:
    destino = BASE / "audios" / audio_nome
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (a["titulo"] + ". " + " ".join(p for p in a["corpo"] if not p.startswith("⏳")))
        texto = texto.replace("Maikon", "Máikon").replace("R$ 300", "trezentos reais")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                            "--language", "pt_BR", "--voice", voz],
                           input=texto, capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", audio_nome, x.stdout.strip()[:300], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
    print(audio_nome, destino.stat().st_size, round(dur, 2), flush=True)
    home[a["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{audio_nome}"}
    html = gp.render_artigo(a, artigos)
    assert html.count('name="portal:audio"') == 1 and audio_nome in html
    (BASE / "noticias" / f"{a['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas|maikon)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 13h 17/12")
