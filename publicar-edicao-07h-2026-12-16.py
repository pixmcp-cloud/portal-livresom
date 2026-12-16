#!/usr/bin/env python3
"""Edição 07h de 16/12/2026: varredura dos 17 municípios (Sombrio e
Balneário Gaivota primeiro) sem fato urgente novo; Mesa Diretora de
Criciúma ainda sem resultado em fonte textual, Alalunga V sem balanço
novo. Publica serviço verificado na coluna Pelo Estado/ADI de 16/12:
100 vagas de operador de produção na Seara de Forquilhinha, com nove
feirões de recrutamento de 15 a 18/12 em seis municípios, entre eles
Balneário Gaivota, Balneário Arroio do Silva, Meleiro, Araranguá e
Criciúma. Capa foto-realista inédita conferida visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 285, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-0700-20261216" / raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

slug = "seara-100-vagas-operador-producao-feiroes-gaivota-arroio-meleiro-ararangua-criciuma"
img = capa("media-generation-foto-jornal-stica-foto-realist-0-ac03badd-67a8-4a8d-93e0-68551fdd49d4.webp",
           "feirao-recrutamento-emprego-fila-candidatos-documentos-20261216.webp")
titulo = "Seara abre 100 vagas de operador de produção e faz feirões de recrutamento na Gaivota, Arroio, Meleiro, Araranguá e Criciúma até sexta"
sub = ("Contratação imediata na unidade de Forquilhinha, sem experiência prévia e com vagas também para pessoas com deficiência; "
       "candidatos devem levar documento com foto aos feirões de 15 a 18 de dezembro")
corpo = [
 "⏳ Validade deste serviço: feirões de recrutamento de terça-feira, 15/12/2026, a sexta-feira, 18/12/2026 (coluna Pelo Estado, da Associação de Diários do Interior de Santa Catarina, edição de 16/12/2026). Depois disso, considere encerrado e confira a atualização mais recente.",
 "Quem procura emprego no sul catarinense tem uma oportunidade nesta semana. A JBS está com 100 vagas abertas para operador de produção na unidade da Seara em Forquilhinha, com contratação imediata. Não é exigida experiência prévia, e as vagas também estão abertas a pessoas com deficiência.",
 "Para facilitar o acesso dos candidatos da região, a empresa realiza nove feirões de recrutamento entre os dias 15 e 18 de dezembro, em seis municípios: Balneário Gaivota, Balneário Arroio do Silva, Meleiro, Araranguá, Criciúma e Siderópolis. Quem for a um dos feirões deve levar documento com foto.",
 "Também é possível se candidatar sem sair de casa: as inscrições estão abertas na plataforma Gupy e pelo WhatsApp da unidade, no número (48) 3431-1121.",
 "Por Maikon Cristian — Portal LivreSom, com informações da coluna Pelo Estado, da Associação de Diários do Interior de Santa Catarina (ADI/SC). Narração: repórter do Portal LivreSom."]
nova = {"slug": slug, "titulo": titulo, "subtitulo": sub, "resumo": sub[:160],
        "cidade": "Balneário Gaivota", "cidade_key": "gaivota", "categoria": "Serviço",
        "categoria_key": "servico", "data": "2026-12-16", "hora": "07:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": "Coluna Pelo Estado — Associação de Diários do Interior de Santa Catarina (ADI/SC), edição de 16/12/2026",
        "fonte_url": "https://www.adisc.com.br/2026/12/16/pelo-estado-16-12-jorginho-mello-e-o-novo-presidente-do-cosud-e-codesul/",
        "destaque": False, "secao": "grid", "ordem": 164,
        "img_alt": "Candidatos em fila com documentos e currículos em salão comunitário durante feirão de recrutamento de emprego",
        "cidades_keys": ["gaivota", "arroio-do-silva", "meleiro", "ararangua", "criciuma"],
        "label": "Serviço · Balneário Gaivota · 16/12, 07:00", "data_cat": "", "data_city": "",
        "corpo": corpo}
assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (titulo + ". " + " ".join(corpo[1:])).replace("Maikon", "Máikon")
    texto = texto.replace("(48) 3431-1121", "quatro oito, três quatro três um, um um dois um")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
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
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
html = gp.render_artigo(nova, artigos)
assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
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
print("OK edicao 07h")
