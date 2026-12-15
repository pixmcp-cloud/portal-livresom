#!/usr/bin/env python3
"""Edição 21h 14/12/2026: PF prende investigado em Sombrio (item 205 da
coleta, fonte oficial PF 14/12 16h58) + ATUALIZAÇÃO do homicídio de
Balneário Arroio do Silva (dois suspeitos presos, Vitrine do Sul 19h44),
sem duplicar. Criciúma (itens 204/206) segurada pela meta 50/10/40."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 249, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(src, nome):
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 3/2
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x, 0, x+nw, h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0, y, w, y+nh))
    im = im.resize((1200, 800))
    destino = BASE / "images" / nome
    assert not destino.exists(), destino
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q)
        if destino.stat().st_size <= 120_000: break
    print(nome, destino.stat().st_size, "q", q, flush=True)

capa("/tmp/portal-21h/media-generation-capa-pf-sombrio-21h-0-d4ae7400-40e6-4f5a-bd63-cd6b501b1034.webp",
     "pf-prisao-sombrio-midias-apreendidas-2026.webp")

r1 = {"slug": "policia-federal-prende-investigado-sombrio-estupro-vulneravel",
 "titulo": "Polícia Federal prende em Sombrio investigado por estupro de vulnerável e abuso sexual infantil na internet",
 "subtitulo": "Prisão preventiva foi cumprida em Sombrio, com buscas no endereço do investigado e apreensão de mídias que serão analisadas, informou a Delegacia da PF em Criciúma nesta segunda-feira (14)",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-14", "hora": "21:00",
 "resumo": "Prisão preventiva cumprida em Sombrio, com buscas e apreensão de mídias; investigado responderá por estupro de vulnerável e crimes na internet"[:160],
 "imagem": "pf-prisao-sombrio-midias-apreendidas-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "A Polícia Federal prendeu preventivamente em Sombrio um investigado por estupro de vulnerável e por crimes relacionados à produção, ao armazenamento e à divulgação de material de abuso sexual infantil. A prisão foi informada nesta segunda-feira (14) pela Delegacia de Polícia Federal em Criciúma, responsável pela ação.",
  "Durante a operação, policiais federais fizeram buscas no endereço do investigado e apreenderam mídias, que serão analisadas para aprofundar as apurações. Segundo a PF, as investigações apontam que o suspeito estaria produzindo e disponibilizando na internet material contendo abuso sexual de crianças e adolescentes. Diante dos elementos reunidos, a Justiça expediu os mandados de busca e apreensão e de prisão preventiva.",
  "O investigado não teve a identidade divulgada e responde ao processo com presunção de inocência, até eventual condenação definitiva.",
  "A Polícia Federal reforça a orientação a pais e responsáveis para acompanhar o uso da internet por crianças e adolescentes, manter diálogo aberto sobre segurança no ambiente digital e incentivar que eles comuniquem qualquer situação suspeita.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Federal, Delegacia de Criciúma. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Polícia Federal — Delegacia de Criciúma (14/12/2026)",
 "fonte_url": "https://www.gov.br/pf/pt-br/assuntos/noticias/2026/12/pf-prende-investigado-por-estupro-de-vulneravel-em-sc",
 "destaque": False, "secao": "grid", "ordem": 128,
 "img_alt": "Agentes federais de colete preto em frente a casa simples de bairro, um deles carregando caixa com discos rígidos apreendidos, no fim da tarde nublado",
 "cidades_keys": ["sombrio"],
 "label": "Polícia · Sombrio · 14/12, 21:00", "data_cat": "", "data_city": ""}

# Atualização do mesmo fato (Arroio do Silva), preservando slug/data
upd = next(a for a in artigos if a["slug"] == "homem-morto-tiros-arroio-do-silva-outro-ferido-segunda")
upd["titulo"] = "Homem de 25 anos é morto a tiros em Balneário Arroio do Silva; dois suspeitos são presos em Araranguá"
upd["subtitulo"] = "Ocorrência foi registrada por volta das 16h20 desta segunda-feira (14); carro dos suspeitos foi interceptado no bairro Santa Catarina, em Araranguá, e um deles foi baleado na abordagem, segundo a Polícia Militar"
upd["resumo"] = "Jovem de 25 anos morto e homem de 35 ferido no Arroio do Silva; PM prendeu dois suspeitos em Araranguá e apreendeu pistola com registro de furto"[:160]
upd["corpo"] = upd["corpo"][:-2] + [
 "Atualização — 14/12/2026 hr21:00: a Polícia Militar prendeu dois homens em flagrante suspeitos do crime. Segundo a PM, equipes localizaram o carro dos suspeitos na Praia da Caçamba; os ocupantes fugiram e, durante a fuga, houve um disparo contra os policiais. O veículo foi interceptado no bairro Santa Catarina, em Araranguá, onde um policial militar baleou o motorista durante a abordagem.",
 "Um dos presos foi levado à delegacia e o outro, ao hospital. Os policiais apreenderam uma pistola com registro de furto, um carregador e munições. O homem de 35 anos ferido na ocorrência foi encaminhado ao Hospital Regional de Araranguá. Os suspeitos respondem com presunção de inocência, e o homicídio segue sob investigação.",
 "O Portal LivreSom atualizará esta matéria assim que a Polícia Militar ou a Polícia Civil divulgarem novas informações sobre o caso.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar, via Vitrine do Sul. Narração: repórter do Portal LivreSom."]

slugs = {a["slug"] for a in artigos}
assert r1["slug"] not in slugs
artigos = [alpha, r1] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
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

VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Polícia
dur = tts((r1["titulo"] + ". " + " ".join(r1["corpo"])).replace("Maikon", "Máikon"),
          VOZ, BASE / "audios" / f"{r1['slug']}.mp3")
home[r1["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r1['slug']}.mp3"}
html = gp.render_artigo(r1, artigos)
assert html.count('name="portal:audio"') == 1 and f"{r1['slug']}.mp3" in html
(BASE / "noticias" / f"{r1['slug']}.html").write_text(html, encoding="utf-8")

dur = tts((upd["titulo"] + ". " + " ".join(upd["corpo"])).replace("Maikon", "Máikon"),
          VOZ, BASE / "audios" / f"{upd['slug']}-v2.mp3")
home[upd["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{upd['slug']}-v2.mp3"}
html = gp.render_artigo(upd, artigos)
html = html.replace(f"/audios/{upd['slug']}.mp3", f"/audios/{upd['slug']}-v2.mp3")
assert html.count('name="portal:audio"') == 1 and f"{upd['slug']}-v2.mp3" in html
(BASE / "noticias" / f"{upd['slug']}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
import re
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas brasil-e-mundo")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 21h")
