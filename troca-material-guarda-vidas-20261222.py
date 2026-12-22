#!/usr/bin/env python3
"""Troca foto/vídeo antigos (21/12) pelo material novo da entrega (22/12), mesma URL."""
import json, re
from pathlib import Path
BASE = Path(__file__).resolve().parent
ART = BASE / "noticias/posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro.html"
h = ART.read_text()

CAPA = "posto-guarda-vidas-central-gaivota-equipe-exclusiva-20261222.webp"
OG = "posto-guarda-vidas-central-gaivota-equipe-exclusiva-20261222-og.jpg"
ALT = ("Equipe de guarda-vidas posando em frente ao novo Posto de Guarda-Vidas Central "
       "de Balneário Gaivota, prédio branco e vermelho na areia da praia central")
CAP_CAPA = ("A primeira foto da equipe de guarda-vidas posando em frente ao novo Posto Central "
            "de Balneário Gaivota, na entrega desta terça-feira (22). Registro exclusivo do "
            "Portal LivreSom. Foto: Portal LivreSom")

h = h.replace("posto-guarda-vidas-central-gaivota-foto-maikon-20261221-og.jpg", OG)
h = re.sub(r'<figure class="artigo-cover">.*?</figure>',
           f'<figure class="artigo-cover">\n      <img src="../images/{CAPA}" alt="{ALT}">\n'
           f'      <figcaption>{CAP_CAPA}</figcaption>\n    </figure>', h, flags=re.S)

# vídeo novo de campo do Maikon (22/12) no lugar do de 21/12
h = h.replace("/images/posto-guarda-vidas-gaivota-maikon-video-capa-20261221.jpg",
              "/images/posto-guarda-vidas-gaivota-maikon-video-capa-20261222.jpg")
h = h.replace("/videos/campo/posto-guarda-vidas-gaivota-maikon-local-20261221-v6.mp4",
              "/videos/campo/posto-guarda-vidas-gaivota-maikon-entrega-20261222.mp4")
h = re.sub(r'<figcaption>🎥.*?</figcaption>',
           '<figcaption>🎥 Maikon Cristian no local, na manhã da entrega do Posto de '
           'Guarda-Vidas Central, nesta terça-feira (22). Vídeo: Portal LivreSom</figcaption>',
           h, flags=re.S)

# galeria: cerimônia + foto vertical inteira da equipe, logo após o vídeo
galeria = (
    '\n    <figure class="artigo-cover">\n'
    '      <img src="../images/posto-guarda-vidas-central-gaivota-cerimonia-entrega-20261222.webp" '
    'alt="Cerimônia de entrega do Posto de Guarda-Vidas Central de Balneário Gaivota, com guarda-vidas '
    'do CBMSC formados, autoridades e público em frente ao novo posto" loading="lazy">\n'
    '      <figcaption>Guarda-vidas do Corpo de Bombeiros Militar formados durante a cerimônia de '
    'entrega, nesta terça-feira (22). Foto: Portal LivreSom</figcaption>\n    </figure>'
    '\n    <figure class="artigo-cover">\n'
    '      <img src="../images/posto-guarda-vidas-central-gaivota-equipe-inteira-20261222.webp" '
    f'alt="{ALT}" loading="lazy">\n'
    f'      <figcaption>{CAP_CAPA}</figcaption>\n    </figure>')
m = re.search(r'(<figure class="pl-video-campo">.*?</figure>)', h, re.S)
assert m, "figura de vídeo não encontrada"
if "cerimonia-entrega-20261222" not in h:
    h = h[:m.end()] + galeria + h[m.end():]

# travas mecânicas
for marcador in ["Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                 "&lt;style", "&lt;div", "&lt;h2", "20261221.webp", "local-20261221"]:
    assert marcador not in h, f"marcador proibido presente: {marcador}"
ART.write_text(h)

# noticias.json: capa nova no card
p = BASE / "noticias.json"
d = json.loads(p.read_text())
items = d if isinstance(d, list) else d.get("noticias", [])
for it in items:
    if it.get("slug") == "posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro":
        it["imagem"] = CAPA; it["img_w"] = 1600; it["img_h"] = 900
        it["imagem_credito"] = "Foto: Portal LivreSom"
        it["img_alt"] = ALT
p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")

# Log Mestre
log = BASE / "LOG-MESTRE-PORTAL.md"
entrada = """
## 2026-12-22 12:35 (Brasília) — Guarda-vidas Gaivota: material novo da entrega (Muse)
- Ordem do Maikon: foto e vídeo antigos de 21/12 fora da matéria da entrega; material novo no Drive (pasta "Posto guarda vidas Balneário Gaivota", subida 22/12 11h43: 5 fotos e 18 vídeos gravados hoje entre 9h53 e 10h57) e fotos enviadas por ele às 12h35.
- Capa nova na mesma URL: primeira foto da equipe de guarda-vidas posando em frente ao novo Posto Central (IMG_20261222_105412, registro exclusivo do Portal LivreSom segundo o Maikon), recorte 16:9 sem cortar ninguém, OG 1200×630 em arquivo novo, crédito "Foto: Portal LivreSom" e legenda destacando a primeira foto da equipe e a exclusividade com sobriedade. Foto vertical inteira e foto da cerimônia (guarda-vidas CBMSC formados) na galeria da matéria.
- Vídeo novo de campo do Maikon (VID_20261222_095330, 29s, ele reportando no local e mostrando o posto na manhã da entrega) no lugar do vídeo de 21/12, 9:16, espelhamento da câmera frontal corrigido, legenda + logo transparente com sombra + tarja "Repórter Maikon Cristian / Balneário Gaivota · no local", nada sobre o rosto, capa de frame original em arquivo novo. Foto/vídeo de 21/12 saíram do destaque; arquivos antigos preservados no servidor (outras matérias os citam como relacionadas).
- noticias.json com capa nova no card; travas de player antigo e código cru zeradas; player compacto v4 mantido. Divulgação: nenhum post de hoje com a capa antiga localizado; fila registrada em instagram/rotina-log.md para feed/story nas duas contas com a foto exclusiva quando abrir janela (conector em 429), sem duplicar e nada na Telemensagem Alpha.
"""
txt = log.read_text()
if "material novo da entrega (Muse)" not in txt:
    log.write_text(txt.rstrip() + "\n" + entrada)

# fila de divulgação
rot = BASE / "instagram/rotina-log.md"
fila = ("- 2026-12-22 12h35 — Guarda-vidas Gaivota material novo: capa da matéria trocada pela foto "
        "exclusiva da equipe (primeira foto posando em frente ao novo Posto Central, Foto: Portal "
        "LivreSom) e vídeo novo de campo do Maikon de hoje. Nenhum post de hoje com capa antiga "
        "localizado. Fila p/ próxima janela nas DUAS contas (@portal.livresom e @portallivresom), "
        "mesmo conteúdo, sem duplicar: feed com a foto exclusiva + story, legenda destacando com "
        "sobriedade a primeira foto da equipe e o registro exclusivo, link da matéria "
        "posto-guarda-vidas-central-gaivota-entrega-chaves-22-dezembro. Conector em 429 diário. "
        "Nada na Telemensagem Alpha.\n")
txt = rot.read_text()
if "Guarda-vidas Gaivota material novo" not in txt:
    rot.write_text(txt.rstrip() + "\n" + fila)
print("edição ok")
