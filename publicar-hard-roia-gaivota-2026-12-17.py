#!/usr/bin/env python3
"""Matéria de feed (Esporte) de Jorge Pimentel: 2º Hard Roía, Gaivota, 19-20/12/2026."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
slug = "balneario-gaivota-2-hard-roia-enduro-19-20-dezembro-estadio-domingos-silva"
assert slug not in [a["slug"] for a in artigos]
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
UP = Path.home() / "workspace/user/files"
def salvar(src, out, w, h, foco_y=0.35):
    if out.exists(): return
    im = Image.open(src).convert("RGB")
    escala = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * escala), round(im.height * escala)))
    x = (im.width - w) // 2
    y = max(0, min(im.height - h, round((im.height - h) * foco_y)))
    im = im.crop((x, y, x + w, y + h))
    for q in (82, 76, 70, 64, 58, 52):
        im.save(out, "WEBP", quality=q)
        if out.stat().st_size <= 120_000: break
    print(out.name, out.stat().st_size)
capa = BASE / f"images/{slug}.webp"
salvar(UP / "1001987632_1_rss8.jpg", capa, 1200, 800, foco_y=0.18)
g1 = BASE / "images/hard-roia-gaivota-estadio-domingos-silva-20261217.webp"
salvar(UP / "1001987641_0_g8jh.jpg", g1, 1200, 800, foco_y=0.5)
g2 = BASE / "images/hard-roia-gaivota-piloto-trilha-20261217.webp"
salvar(UP / "1001987631_2_6hma.jpg", g2, 1200, 800, foco_y=0.2)
art = {
 "slug": slug, "data": "2026-12-17", "hora": "11:37",
 "titulo": "Balneário Gaivota recebe o 2º Hard Roía nos dias 19 e 20 de dezembro no Estádio Domingos da Silva",
 "subtitulo": "Enduro para trilheiros reúne pilotos de várias cidades da região no sábado e no domingo, com Circuito Kids, show à noite e competições a partir das 9h30 de domingo",
 "cidade": "Balneário Gaivota", "cidade_key": "balneario-gaivota", "cidades_keys": ["gaivota"],
 "categoria": "Esporte", "categoria_key": "esporte",
 "resumo": "2º Hard Roía movimenta Balneário Gaivota no sábado e no domingo (19 e 20/12), no Estádio Domingos da Silva, com enduro, Circuito Kids e show",
 "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Divulgação/Jorge Pimentel", "imagem_tipo": "foto",
 "img_alt": "Piloto de enduro de capacete rosa e moto vermelha acelerando em trilha de terra e mato",
 "fonte_nome": "Jorge Pimentel", "fonte_url": "",
 "autor": "Jorge Pimentel", "autor_url": "/pimentel.html",
 "autor_foto": "/jorge-pimentel-colunista-20261215-480.webp",
 "destaque": False, "secao": "grid", "ordem": max(a.get("ordem", 0) for a in artigos) + 1,
 "label": "Esporte · Balneário Gaivota · 17/12, 11:37", "data_cat": "", "data_city": "",
 "galeria": [
   {"imagem": g1.name, "legenda": "Estádio Municipal Domingos da Silva, em Balneário Gaivota, palco do 2º Hard Roía", "credito": "Divulgação/Jorge Pimentel"},
   {"imagem": g2.name, "legenda": "Piloto em ação na trilha durante prova de enduro", "credito": "Divulgação/Jorge Pimentel"}],
 "corpo": [
  "⏳ Validade desta agenda: 2º Hard Roía no sábado e no domingo, 19 e 20 de dezembro de 2026, no Estádio Municipal Domingos da Silva, em Balneário Gaivota.",
  "Os apaixonados pelo motociclismo off-road têm encontro marcado neste fim de semana no litoral sul catarinense. Nos dias 19 e 20 de dezembro, Balneário Gaivota sedia a 2ª edição do Hard Roía, evento de enduro para trilheiros que promete movimentar pilotos, equipes, famílias e o público em geral no Estádio Municipal Domingos da Silva (pista atrás do estádio), com apoio da Prefeitura Municipal.",
  "A expectativa da organização é reunir competidores de várias cidades da região em dois dias de percursos desafiadores, integração e espírito esportivo. Além de valorizar o esporte e o turismo regional, o encontro reforça o calendário de eventos ao ar livre do município no início da temporada de verão.",
  "Na programação, sábado e domingo têm Circuito Kids. A pista oficial será liberada no sábado para treino dos competidores. À noite, show com Jean Matos e Banda, praça de alimentação e exposição de autopropelidos. No domingo, a abertura oficial é às 9h e o início das competições, às 9h30.",
  "As provas terão disputas divididas em diferentes categorias para motos nacionais e importadas: Nacional até 200cc, Nacional até 230cc, Nacional 250/300cc, Importada até 300cc e Importada até 450cc.",
  "A competição também prevê premiação para os primeiros colocados na classificação geral, do 1º ao 4º lugar, incentivando o desempenho técnico dos participantes ao longo do circuito. As inscrições para o evento estão em lote promocional (3º lote) e seguem abertas conforme a disponibilidade.",
  "Serviço — Evento: 2º Hard Roía, etapa Balneário Gaivota. Datas: 19 e 20 de dezembro de 2026. Local: Estádio Municipal Domingos da Silva (SC-449/Rodovia José Tiscoski, 1510, ao lado da Lagoa da Terneira), Balneário Gaivota (SC). Apoio: Prefeitura de Balneário Gaivota.",
  "Por Jorge Pimentel — Portal LivreSom. Narração: repórter do Portal LivreSom."]}
art["resumo"] = art["resumo"][:160]
artigos = [alpha, art] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), "ordem", art["ordem"])
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (art["titulo"] + ". " + " ".join(art["corpo"][1:]))
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", "avocado_v2:vdc_13210_pt_br"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:300], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
print(destino.name, destino.stat().st_size, round(dur, 2))
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
html = gp.render_artigo(art, artigos)
assert html.count('name="portal:audio"') == 1
assert "Jorge Pimentel" in html and "autor-miniatura" in html
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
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
print("OK hard roia")
