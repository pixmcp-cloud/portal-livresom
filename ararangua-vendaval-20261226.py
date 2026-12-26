#!/usr/bin/env python3
"""Matéria regional 26/12/2026 — vendaval Araranguá, release Defesa Civil
enviado pelo Maikon + fotos/vídeos reais Defesa Civil/divulgação."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE = Path(__file__).resolve().parent
ML = Path.home() / "workspace/user/media_library"
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723"  # Solemn Pillar, Clima/Tempo
slug = "ararangua-vendaval-sabado-26-dezembro-6-destelhamentos-3-arvores-caidas-defesa-civil"
img = "ararangua-vendaval-arvore-casa-defesa-civil-20261226-limpo.webp"
og = "ararangua-vendaval-arvore-casa-defesa-civil-20261226-og-limpo.jpg"
FOTOS = {
 "viatura": "image/18/187d9599aaf18328b580238f77c524eda725863f7a6cdf32c6ad24d49b3e54de.jpg",
 "casa": "image/61/618cd41405d51708d3d7b6cb7d42db204b56144cdd9b3be057e6db4b45f7e28d.jpg",
 "azul": "image/f1/f18cf7d6ec8a4b2f0a783b43f27e5f303280a99b0e7ddc55d43fc4f7250aca97.jpg",
 "raiz": "image/3e/3e724470abdcec1ce7b3be035a42e73791168d5e50a7e183298fc69077d8505a.jpg",
 "troncos": "image/b8/b8093e6844867c8fe2309441e55da8dfb53ecb6c3e83be449f7bdef477ffc1c4.jpg",
}
bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
logo = Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")

def timbre(im, largura=300):
    im = im.convert("RGBA")
    lg = logo.resize((largura, int(logo.height*largura/logo.width)), Image.LANCZOS)
    fundo = Image.new("RGBA", (lg.width+24, lg.height+16), (8,10,18,205))
    im.alpha_composite(fundo, (14,14)); im.alpha_composite(lg, (26,22))
    return im.convert("RGB")

def salvar(im, dst, maxkb=120):
    for q in (82,76,70,64,58,52,46,40):
        im.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= maxkb*1000: break
    print(dst.name, dst.stat().st_size)

# Capa: foto horizontal f1 (árvore sobre casa), faixa título embaixo
webp = BASE/"images"/img
if not webp.exists():
    foto = Image.open(ML/FOTOS["azul"]).convert("RGB").resize((1200,675), Image.LANCZOS)
    d = ImageDraw.Draw(foto, "RGBA")
    d.rectangle([0,675-168,1200,675], fill=(8,10,18,240))
    d.rectangle([0,675-176,1200,675-168], fill=(220,30,40,255))
    d.text((28,675-152), "ARARANGUÁ · SÁBADO (26)", font=ImageFont.truetype(bold,34), fill=(255,90,90))
    d.text((28,675-108), "Vendaval: 6 destelhamentos e 3 árvores caídas", font=ImageFont.truetype(bold,40), fill=(255,255,255))
    d.text((28,675-50), "Foto: Defesa Civil de Araranguá/divulgação", font=ImageFont.truetype(bold,24), fill=(200,215,235))
    salvar(timbre(foto, 300), webp)
og_path = BASE/"images"/og
if not og_path.exists():
    capa = Image.open(webp).convert("RGB")
    fundo = Image.new("RGB",(1200,630),(8,10,18))
    fundo.paste(capa.resize((1120,630), Image.LANCZOS),(40,0))
    fundo.save(og_path,"JPEG",quality=86,optimize=True); print(og, og_path.stat().st_size)

# Galeria: cada foto inteira (contain+blur se vertical), timbrada, -limpo
galeria = {}
LEG = {"viatura":"Viatura da Defesa Civil e retroescavadeira da Prefeitura removem árvore caída em Araranguá",
 "casa":"Árvore caída sobre residência durante o vendaval deste sábado (26) em Araranguá",
 "azul":"Árvore arrancada pelo vento caiu sobre casa em Araranguá",
 "raiz":"Raiz de árvore arrancada pela força do vendaval em Araranguá",
 "troncos":"Troncos cortados pelas equipes após a queda de árvores em Araranguá"}
for nome, rel in FOTOS.items():
    dst = BASE/"images"/f"ararangua-vendaval-{nome}-20261226-limpo.webp"
    galeria[nome] = dst.name
    if dst.exists(): continue
    foto = Image.open(ML/rel).convert("RGB")
    if foto.width >= foto.height:
        foto = foto.resize((1200, int(1200*foto.height/foto.width)), Image.LANCZOS)
        salvar(timbre(foto,280), dst)
    else:
        h = 1000; w = int(foto.width*h/foto.height)
        fg = foto.resize((w,h), Image.LANCZOS)
        bg = foto.resize((1200, int(1200*foto.height/foto.width)), Image.LANCZOS)
        bg = bg.crop((0,(bg.height-h)//2,1200,(bg.height-h)//2+h)).filter(ImageFilter.GaussianBlur(28))
        bg.paste(fg, ((1200-w)//2,0))
        salvar(timbre(bg,280), dst)

corpo = [
 "A Defesa Civil de Araranguá e a Secretaria Municipal de Obras tiveram um sábado (26) intenso de trabalho após um forte vendaval atingir o município. No litoral, os ventos levantaram uma grande nuvem de areia e atingiram áreas como o Balneário, o Morro dos Conventos e o Paiquerê, arrastando barracas, guarda-sóis e outros objetos da faixa de areia.",
 "Foi o segundo vendaval em três dias na cidade. Ainda na quarta-feira (24), véspera de Natal, um primeiro vendaval já havia causado transtornos e falta de energia em bairros como Sanga da Areia e Morro dos Conventos. Neste sábado (26), o vento voltou a derrubar árvores e postes, deixando moradores sem energia elétrica por várias horas.",
 "As equipes registraram seis destelhamentos nas comunidades de Morro dos Conventos, Sanga da Areia, Sanga da Toca e Coloninha. Também foram contabilizadas três quedas de árvores, uma delas sobre uma residência, nos bairros Polícia Rodoviária, Santa Bárbara e Vila São José. Na Baixadinha, foram recebidas três solicitações de vistoria por risco de queda de árvores.",
 "Entre as ocorrências, chamou a atenção o destelhamento de uma casa cuja família havia perdido a antiga residência em um incêndio há pouco mais de duas semanas. O novo imóvel, construído com a ajuda de amigos, foi parcialmente atingido pelo vendaval deste sábado.",
 "Segundo o coordenador da Defesa Civil de Araranguá, Alexandre Pereira, as equipes seguem de plantão e as ocorrências podem ser comunicadas pelo telefone 199, da Defesa Civil, ou pelo 193, do Corpo de Bombeiros. A orientação é não se aproximar de fio caído, poste inclinado ou árvore com risco de queda e acionar o atendimento de emergência.",
 "Serviço — onde: Araranguá (SC), com ocorrências no Morro dos Conventos, Sanga da Areia, Sanga da Toca, Coloninha, Polícia Rodoviária, Santa Bárbara, Vila São José e Baixadinha; quando: sábado (26), após vendaval também na véspera de Natal (24); emergência: Defesa Civil pelo 199 e Corpo de Bombeiros pelo 193. Esta matéria será atualizada na mesma página com o balanço final das equipes.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Araranguá. Narração: repórter do Portal LivreSom.",
]
art = {
 "slug": slug,
 "titulo": "Araranguá: vendaval deste sábado (26) destelha 6 casas, derruba 3 árvores e deixa moradores sem energia",
 "subtitulo": "Defesa Civil e Obras atenderam ocorrências no Morro dos Conventos, Sanga da Areia, Sanga da Toca e Coloninha; família que perdeu a casa em incêndio há duas semanas teve o novo imóvel destelhado",
 "resumo": "Vendaval deste sábado (26) em Araranguá provocou seis destelhamentos, três quedas de árvores e falta de energia por várias horas, segundo a Defesa Civil municipal",
 "cidade": "Araranguá", "cidade_key": "ararangua", "cidades_keys": ["ararangua"],
 "categoria": "Clima", "categoria_key": "clima",
 "data": "2026-12-26", "hora": "20:05",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Foto: Defesa Civil de Araranguá/divulgação",
 "imagem_tipo": "foto",
 "img_alt": "Árvore arrancada pelo vendaval caída sobre uma casa em Araranguá, em foto da Defesa Civil municipal",
 "fonte_nome": "Defesa Civil de Araranguá, 26/12/2026",
 "fontes": [{"titulo": "Defesa Civil de Araranguá: balanço das ocorrências do vendaval de sábado, 26/12/2026",
             "slug_curto": "VENTO2026-15"}],
 "fonte_url": "", "destaque": False, "secao": "grid", "ordem": 0,
 "label": "🌬️ Araranguá · 26/12, 20:05", "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}
mp3 = BASE/"audios"/art["audio"]
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    for e,f in [("199","um nove nove"),("193","um nove três"),("Maikon","Máikon")]:
        texto = texto.replace(e,f)
    bruto = mp3.with_name(".bruto-"+mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin",
                        "--language","pt_BR","--voice",VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode==0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode==0, y.stderr[:400]
    bruto.unlink()
print("audio", art["audio"], mp3.stat().st_size)

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '.pl-galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin:16px 0}'
 '.pl-galeria figure{margin:0}.pl-galeria img{width:100%;height:auto;border-radius:14px;display:block}'
 '.pl-galeria figcaption{font-size:.85rem;opacity:.85;margin-top:6px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b,s in itens: c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

dados = json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
pagina = gp.render_artigo(art, [art]+dados)
ancora = "<p>A Defesa Civil de Araranguá"
assert ancora in pagina
bloco = (
 cards("🌬️ Vendaval em Araranguá — ocorrências deste sábado (26)", [
  ("🏠 6 destelhamentos","Morro dos Conventos · Sanga da Areia · Sanga da Toca · Coloninha"),
  ("🌳 3 árvores caídas","Polícia Rodoviária · Santa Bárbara · Vila São José — uma sobre residência"),
  ("🔎 3 vistorias","Baixadinha: risco de queda de árvores"),
  ("🏖️ Litoral","Nuvem de areia no Balneário, Morro dos Conventos e Paiquerê; barracas arrastadas"),
  ("⚡ Energia","Postes caídos e moradores sem luz por várias horas"),
  ("🔁 Segundo vendaval","O primeiro atingiu a cidade na véspera de Natal, quarta-feira (24)"),
 ]) +
 cards("☎️ Serviço — emergências", [
  ("🚨 Defesa Civil: 199","Plantão para ocorrências do vendaval em Araranguá"),
  ("🚒 Bombeiros: 193","Emergência e risco de queda de árvore ou poste"),
 ]))
pagina = pagina.replace(ancora, bloco+ancora, 1)
# Galeria de fotos reais antes do parágrafo de serviço
figs = "".join(
 f'<figure><img src="/images/{galeria[n]}" alt="{LEG[n]}" loading="lazy">'
 f'<figcaption>{LEG[n]}. Foto: Defesa Civil de Araranguá/divulgação</figcaption></figure>'
 for n in ("viatura","casa","raiz","troncos"))
gal = CARDS_CSS + '<h2 class="pl-servico-titulo">📸 Fotos das ocorrências</h2><div class="pl-galeria">' + figs + '</div>'
anc2 = "<p>Segundo o coordenador"
assert anc2 in pagina
pagina = pagina.replace(anc2, gal+anc2, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar",
              "&lt;style","&lt;div","&lt;h2","inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"')==1
assert "VENTO2026-15" in pagina and og in pagina
(BASE/"noticias"/f"{slug}.html").write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))
staging = BASE/".tmp-ararangua-vendaval-20261226"; staging.mkdir(exist_ok=True)
(staging/"registro.json").write_text(json.dumps(art, ensure_ascii=False, indent=2), encoding="utf-8")
print("registro ok")
