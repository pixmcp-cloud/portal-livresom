#!/usr/bin/env python3
"""Capa especial oficial da sessão Brasil e Mundo (ordem do Maikon, 14/12/2026 18:36).
Banner premium enviado por ele vira cabeçalho full-bleed da área + OG image;
hexágono do mapa do Brasil vira ícone do botão na home. Não toca feed regional."""
from pathlib import Path
from PIL import Image

BASE = Path.home() / "workspace/portal-livresom"
ORIGEM = Path.home() / "workspace/user/files/1001977305_52_8ton.jpg"
CAPA = "capa-brasil-e-mundo-20261214.webp"
ICONE = "icone-brasil-e-mundo-20261214.webp"
CAPA_URL = f"https://portal.livresom.com/{CAPA}"

# 1) Imagens otimizadas (nome novo = fura cache)
im = Image.open(ORIGEM).convert("RGB")
capa = im.resize((1600, round(1600 * im.height / im.width)), Image.LANCZOS)
capa.save(BASE / CAPA, "WEBP", quality=88, method=6)
# hexágono (lado esquerdo do banner) como ícone quadrado do botão
hexa = im.crop((105, 22, 605, 522))  # hexágono inteiro, sem letras do título
hexa = hexa.resize((160, 160), Image.LANCZOS)
hexa.save(BASE / ICONE, "WEBP", quality=88, method=6)
print(CAPA, capa.size, (BASE / CAPA).stat().st_size, "bytes")
print(ICONE, hexa.size, (BASE / ICONE).stat().st_size, "bytes")

# 2) Página da área: capa full-bleed no topo + OG/twitter
p = BASE / "brasil-e-mundo.html"
html = p.read_text(encoding="utf-8")
html = html.replace(
    '<meta property="og:image" content="https://portal.livresom.com/images/brasil-mundo-stf-escala-5x2-20261214.webp">',
    f'<meta property="og:image" content="{CAPA_URL}">\n'
    f'<meta property="og:image:width" content="{capa.width}">\n'
    f'<meta property="og:image:height" content="{capa.height}">\n'
    f'<meta name="twitter:image" content="{CAPA_URL}">')
css = (".bm-capa{display:block;width:min(100vw,1240px);max-width:none;height:auto;"
       "margin:0 0 0 calc(50% - min(50vw,620px))}"
       ".bm-hero{margin-top:0;border-radius:0 0 18px 18px}")
if ".bm-capa{" not in html:
    html = html.replace(".bm-voltar{", css + "\n.bm-voltar{", 1)
hero_antigo = """  <div class="bm-hero">
    <div class="bm-kicker">PORTAL LIVRESOM · ÁREA ESPECIAL</div>
    <h1>BRASIL <span>E</span> MUNDO</h1>
    <p>Só o que é ultra importante e muito relevante. Fora do feed da AMESC, direto no botão 🌎 do site — sem fofoca, sem crime comum, sem política miúda.</p>"""
hero_novo = f"""  <h1 class="bm-capa-titulo" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden">Brasil e Mundo — Portal LivreSom</h1>
  <img class="bm-capa" src="/{CAPA}" alt="Portal LivreSom — Brasil e Mundo, by Maikon Cristian. Notícias e informação." width="{capa.width}" height="{capa.height}" fetchpriority="high">
  <div class="bm-hero">
    <p>Só o que é ultra importante e muito relevante. Fora do feed da AMESC, direto no botão 🌎 do site — sem fofoca, sem crime comum, sem política miúda.</p>"""
if hero_antigo in html:
    html = html.replace(hero_antigo, hero_novo, 1)
assert CAPA in html and 'class="bm-capa"' in html and "bm-tabs" in html
p.write_text(html, encoding="utf-8")
print("brasil-e-mundo.html atualizado")

# 3) Botão da home: hexágono da capa como ícone (mantém pílula premium)
idx = BASE / "index.html"
home = idx.read_text(encoding="utf-8")
antigo = '<span aria-hidden="true" style="font-size:20px">🌎</span> BRASIL E MUNDO'
novo = (f'<img src="/{ICONE}" alt="" aria-hidden="true" width="30" height="30" '
        f'style="width:30px;height:30px;border-radius:8px;display:block"> BRASIL E MUNDO')
if antigo in home:
    home = home.replace(antigo, novo, 1)
    idx.write_text(home, encoding="utf-8")
    print("botao home com icone da capa")
assert ICONE in home

# 4) Regra permanente da capa em BRASIL-E-MUNDO.md
regra = BASE / "BRASIL-E-MUNDO.md"
txt = regra.read_text(encoding="utf-8")
if "Capa oficial da sessão" not in txt:
    txt += f"""
## Capa oficial da sessão (ordem do Maikon, 14/12/2026 18:36)
A arte premium enviada pelo Maikon (hexágono com mapa do Brasil,
"PORTAL LIVRESOM / BRASIL E MUNDO / BY: MAIKON CRISTIAN /
NOTÍCIAS • INFORMAÇÃO") é a capa oficial da sessão: cabeçalho
full-bleed de `/brasil-e-mundo.html` e OG image da área, em
`/{CAPA}`; o hexágono em `/{ICONE}` é o ícone do botão na home.
Não trocar, recortar nem substituir sem ordem expressa dele.
Ao regenerar a página da área, manter capa, abas e OG image.
"""
    regra.write_text(txt, encoding="utf-8")
    print("BRASIL-E-MUNDO.md atualizado")
print("OK capa brasil e mundo")
