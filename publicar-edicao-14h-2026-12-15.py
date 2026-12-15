#!/usr/bin/env python3
"""Edição das 14h de 15/12/2026: Natal do Arroio do Silva no fim de semana
(item 219 da coleta) + atualização do monitoramento do tempo das 12h10
(item 218) na matéria do alerta de terça, sem duplicar. Capa foto-realista
inédita conferida visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 263, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw_glob, destino_nome):
    src = sorted((BASE / "capas-raw-1400").glob(raw_glob))[0]
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200/800
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x,0,x+nw,h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0,y,w,y+nh))
    im = im.resize((1200,800), Image.LANCZOS)
    destino = BASE / "images" / destino_nome
    assert not destino.exists(), destino
    for q in (82,76,70,64,58,52,46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print(destino.name, destino.stat().st_size, "q", q, flush=True)

capa("media-generation-capa-1400-arroio-natal-cacamba-*.webp",
     "natal-arroio-do-silva-papai-noel-cacamba-praca-central-20261215.webp")

arroio = {"slug": "natal-arroio-do-silva-papai-noel-praia-cacamba-praca-central-fim-semana",
 "titulo": "Balneário Arroio do Silva terá Papai Noel na Praia da Caçamba no sábado (19) e na Praça Central no domingo (20)",
 "subtitulo": "Natal na Caçamba acontece das 13h às 17h, com balas e brinquedos infláveis; no domingo, João Cechinel se apresenta a partir das 17h, com o Papai e a Mamãe Noel",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
 "categoria": "Cidades", "categoria_key": "cidades",
 "data": "2026-12-15", "hora": "14:00",
 "resumo": "Balneário Arroio do Silva terá Papai Noel na Praia da Caçamba no sábado (19) e na Praça Central no domingo (20)"[:160],
 "imagem": "natal-arroio-do-silva-papai-noel-cacamba-praca-central-20261215.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade deste aviso: sábado, 19/12/2026, das 13h às 17h, na Praia da Caçamba, e domingo, 20/12/2026, a partir das 17h, na Praça Central (Prefeitura de Balneário Arroio do Silva). Depois disso, considere encerrado e confira a atualização mais recente.",
  "A programação de Natal de Balneário Arroio do Silva terá dois encontros com o Papai Noel neste fim de semana, voltados especialmente às crianças e às famílias da comunidade.",
  "No sábado (19), o Natal na Caçamba acontece das 13h às 17h, na Praia da Caçamba, em frente ao Bar do Joelson. A tarde terá a presença do Papai Noel, distribuição de balas e brinquedos infláveis para a criançada. A ação é uma realização da Prefeitura, em parceria com a Associação de Moradores da Praia da Caçamba.",
  "Já no domingo (20), a Praça Central recebe uma noite de celebração natalina a partir das 17h, com apresentação musical de João Cechinel e a presença do Papai e da Mamãe Noel. A ação é realizada pela Prefeitura em parceria com a CDL e o comércio local.",
  "A programação é um convite para reunir a família e celebrar o espírito natalino, com momentos de alegria e confraternização nos dois pontos da cidade.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Portal Litoral Sul. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Portal Litoral Sul",
 "fonte_url": "https://portallitoralsul.com.br/noticia/59973/balneario-arroio-do-silva-tera-programacao-com-papai-noel-na-praia-da-cacamba-e",
 "destaque": False, "secao": "grid", "ordem": 142,
 "img_alt": "Papai Noel entregando balas para crianças na areia de praia do litoral sul, com brinquedo inflável colorido, famílias e mar ao fundo no fim da tarde",
 "cidades_keys": ["arroio-do-silva"],
 "label": "Cidades · Balneário Arroio do Silva · 15/12, 14:00", "data_cat": "", "data_city": ""}

# Atualização do tempo (item 218) na matéria do alerta de terça — sem duplicar
tempo = [a for a in artigos if a["slug"] == "inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota"][0]
assert not any("12h10" in p and "Francine Sacco" in p for p in tempo["corpo"])
atualizacao = ("Atualização — 15/12/2026 hr14:00: no Monitoramento Meteorológico das 12h10 desta terça-feira (15), "
 "a meteorologista Francine Sacco, da Defesa Civil de Santa Catarina, informa que a manhã começou com chuva fraca e "
 "isolada entre a Grande Florianópolis e o Litoral Norte, que cessou no decorrer da manhã, com sol entre nuvens se "
 "mantendo até o meio-dia. As temperaturas variavam entre 25 e 32 graus no Vale do Itajaí e no Litoral. A partir do "
 "meio da tarde, não se descarta a ocorrência de pancadas de chuva e temporais bem isolados no estado, por causa do "
 "calor e da umidade disponível, mas o risco é baixo para ocorrências associadas aos temporais. A validade é para a "
 "tarde desta terça-feira, 15 de dezembro de 2026.")
tempo["corpo"].insert(-1, atualizacao)
tempo["fonte_nome"] = ("INMET (aviso de 15/12/2026, via RadarAlerta), Defesa Civil de Santa Catarina "
 "(Atenção Meteorológica nº 221/2026, Nota Meteorológica de 14/12/2026 e Monitoramento Meteorológico de "
 "15/12/2026 às 12h10, meteorologista Francine Sacco) e Epagri/Ciram (previsão para terça-feira, 15/12/2026, via Notícias SC)")
tempo["fonte_url"] = "https://www.defesacivil.sc.gov.br/2026/12/15/monitoramento-meteorologico-dc-sc-15-12-1210/"

slugs = {a["slug"] for a in artigos}
assert arroio["slug"] not in slugs
artigos = [alpha, arroio] + artigos[1:]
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

# Matéria nova: demais = Stalwart Gong
dur = tts((arroio["titulo"] + ". " + " ".join(arroio["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{arroio['slug']}.mp3")
home[arroio["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{arroio['slug']}.mp3"}
html = gp.render_artigo(arroio, artigos)
assert html.count('name="portal:audio"') == 1 and f"{arroio['slug']}.mp3" in html
(BASE / "noticias" / f"{arroio['slug']}.html").write_text(html, encoding="utf-8")

# Áudio da matéria de tempo atualizado como -v6 (Clima: Solemn Pillar)
dur = tts((tempo["titulo"] + ". " + " ".join(tempo["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723", BASE / "audios" / f"{tempo['slug']}-v6.mp3")
home[tempo["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{tempo['slug']}-v6.mp3"}
html = gp.render_artigo(tempo, artigos)
html = html.replace(f'content="/audios/{tempo["slug"]}.mp3"',
                    f'content="/audios/{tempo["slug"]}-v6.mp3"')
assert html.count('name="portal:audio"') == 1 and f"{tempo['slug']}-v6.mp3" in html
(BASE / "noticias" / f"{tempo['slug']}.html").write_text(html, encoding="utf-8")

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
print("OK edicao 14h")
