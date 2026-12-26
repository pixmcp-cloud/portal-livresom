#!/usr/bin/env python3
"""URGENTE 26/12/2026 14h49 — estrutura de cobertura da obra de ampliação do
Giassi Supermercados de Sombrio parcialmente desabada após ventania, em vídeo
do Sombrio Sincero (Facebook, 12h08). Sem confirmação oficial de feridos,
mortos ou interdição até a publicação — nada disso é afirmado.
Capa: foto real de arquivo nosso da obra/fachada (12/12/2026, Maikon Cristian),
ângulo inédito, legendada como arquivo; o vídeo do desabamento é do
Sombrio Sincero, creditado no texto e nas Fontes."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_POLICIA = "avocado_v2:vdc_5723_pt_br_2324b424"

slug = "sombrio-estrutura-obra-giassi-desaba-ventania-sabado-26-dezembro"
img = "giassi-sombrio-obra-estrutura-desaba-ventania-20261226.webp"
og = "giassi-sombrio-obra-estrutura-desaba-ventania-20261226-og.jpg"

# ---- capa 16:9: frame inédito do nosso vídeo da obra (12/12), foto real do
# local, sem as tarjas do Reel; tarja URGENTE fiel + arquivo identificado
webp = BASE / "images" / img
if not webp.exists():
    frame = Path("/tmp/giassi-frames/f26.jpg")
    if not frame.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-ss", "26", "-i",
                        str(BASE / "instagram/reel-obras-giassi-sombrio-2026-12-12.mp4"),
                        "-frames:v", "1", str(frame)], check=True)
    foto = Image.open(frame).convert("RGB")  # 1080x1920, foto no miolo
    foto = foto.crop((0, 400, 1080, 1540))   # só a foto, sem tarjas do Reel
    foto = foto.crop((0, 380, 1080, 988))     # 16:9 sobre fachada + obra
    capa = foto.resize((1200, 675), Image.LANCZOS)
    d = ImageDraw.Draw(capa, "RGBA")
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    d.rectangle([0, 675 - 168, 1200, 675], fill=(8, 10, 18, 232))
    d.rectangle([0, 675 - 176, 1200, 675 - 168], fill=(220, 30, 40, 255))
    d.ellipse([28, 675 - 156, 58, 675 - 126], fill=(220, 30, 40))
    d.text((70, 675 - 158), "URGENTE · SOMBRIO",
           font=ImageFont.truetype(bold, 34), fill=(255, 210, 63))
    d.text((28, 675 - 112), "Estrutura da obra do Giassi cai com a ventania",
           font=ImageFont.truetype(bold, 41), fill=(255, 255, 255))
    d.text((28, 675 - 48), "Foto de arquivo da obra em 12/12 · vídeo do desabamento: Sombrio Sincero",
           font=ImageFont.truetype(bold, 26), fill=(200, 215, 235))
    d.rectangle([0, 0, 330, 52], fill=(8, 10, 18, 210))
    d.text((16, 10), "PORTAL LIVRESOM", font=ImageFont.truetype(bold, 30),
           fill=(255, 255, 255))
    for q in (84, 78, 72, 66, 60):
        capa.save(webp, "WEBP", quality=q, method=6)
        if webp.stat().st_size <= 140000:
            break
    print("capa", img, webp.stat().st_size)
og_path = BASE / "images" / og
if not og_path.exists():
    capa = Image.open(webp).convert("RGB")
    fundo = Image.new("RGB", (1200, 630), (8, 10, 18))
    fundo.paste(capa.resize((1120, 630), Image.LANCZOS), (40, 0))
    fundo.save(og_path, "JPEG", quality=86, optimize=True)
    print("og", og, og_path.stat().st_size)

corpo = [
 "🔴 URGENTE — A estrutura de cobertura da obra de ampliação do Giassi Supermercados de Sombrio desabou parcialmente neste sábado (26), após a ventania que atingiu a região. O vídeo publicado pelo Sombrio Sincero no Facebook às 12h08 mostra vigas de madeira e de metal caídas sobre a parede de tijolos da construção, no pátio da loja do Centro, na Rua João José Guimarães, 613.",
 "Na gravação, feita da rua, a narradora registra o estrago: “caiu tudo a construção que eles estavam fazendo”. As imagens mostram a cobertura em construção tombada sobre a alvenaria, enquanto a fachada da loja aparece ao fundo. A foto de capa desta matéria é de arquivo do Portal LivreSom, da obra e da fachada registradas em 12 de dezembro; o vídeo do desabamento é do Sombrio Sincero, creditado nas Fontes ao fim do texto.",
 "O desabamento aconteceu no mesmo sábado em que a Defesa Civil de Santa Catarina alertou para rajadas de vento de 66 a 89 quilômetros por hora no Litoral Sul, com validade até as 15h50, e para temporais isolados até as 18h05. A obra é a ampliação da loja no estacionamento, acompanhada pelo Portal LivreSom desde 12 de dezembro, quando pilares, alvenaria e máquinas já movimentavam o pátio com a loja funcionando ao lado do canteiro.",
 "Até a publicação desta matéria, às 14h49, não havia pronunciamento oficial do Corpo de Bombeiros Militar de Santa Catarina, da Prefeitura de Sombrio ou da Defesa Civil sobre o desabamento. Feridos, mortos e interdição da área não foram confirmados por nenhum órgão, e o Portal LivreSom não afirma nenhuma dessas informações sem confirmação oficial. A matéria será atualizada na mesma página assim que houver posicionamento dos órgãos ou da empresa.",
 "Serviço — onde: obra de ampliação do Giassi Supermercados, Rua João José Guimarães, 613, Centro, Sombrio; quando: vídeo publicado neste sábado (26), às 12h08, após a ventania; o que fazer: não se aproxime de estrutura caída, telha solta ou fio rompido. Em emergência, ligue 193, do Corpo de Bombeiros, ou 199, da Defesa Civil.",
 "Por Maikon Cristian — Portal LivreSom, com informações e vídeo do Sombrio Sincero e alerta da Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom.",
]

art = {
 "slug": slug,
 "titulo": "🔴 URGENTE: estrutura da obra do Giassi desaba parcialmente com ventania em Sombrio neste sábado (26)",
 "subtitulo": "Vídeo do Sombrio Sincero, publicado às 12h08, mostra vigas de madeira e metal caídas sobre a parede de tijolos da ampliação da loja do Centro; Defesa Civil alertou rajadas de 66 a 89 km/h no Litoral Sul e, até as 14h49, nenhum órgão havia se pronunciado",
 "resumo": "Estrutura de cobertura da obra de ampliação do Giassi de Sombrio desabou parcialmente após a ventania deste sábado (26), em vídeo do Sombrio Sincero das 12h08; feridos e interdição não foram confirmados oficialmente",
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "cidades_keys": ["sombrio"],
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-26", "hora": "14:49",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Foto de arquivo da obra e da fachada do Giassi em 12/12/2026: Maikon Cristian / Portal LivreSom · Vídeo do desabamento: Sombrio Sincero",
 "imagem_tipo": "foto",
 "img_alt": "Fachada do Giassi Supermercados de Sombrio e obra de ampliação no pátio, em foto de arquivo de 12/12/2026, com tarja de urgente sobre o desabamento parcial da estrutura neste sábado (26)",
 "fonte_nome": "Vídeo do Sombrio Sincero no Facebook (26/12/2026, 12h08) e alerta da Defesa Civil de Santa Catarina",
 "fontes": [{"titulo": "Sombrio Sincero — vídeo da construção do Giassi de Sombrio que desabou após a ventania, Facebook, 26/12/2026 às 12h08",
             "slug_curto": "GIASSI2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": 0,
 "label": "Polícia · Sombrio · 26/12, 14:49",
 "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}

# ---- áudio: sino + narração 1.15x, voz Polícia/default
mp3 = BASE / "audios" / art["audio"]
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    for escrito, falado in [("66 a 89 quilômetros por hora", "66 a 89 quilômetros por hora"),
                            ("193", "um nove três"), ("199", "um nove nove"),
                            ("Maikon", "Máikon")]:
        texto = texto.replace(escrito, falado)
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ_POLICIA],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", art["audio"], mp3.stat().st_size)

# ---- página pelo renderizador oficial, cards premium separados
CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#7f1d1d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert slug not in {d["slug"] for d in dados}
pagina = gp.render_artigo(art, [art] + dados)
ancora = "<p>🔴 URGENTE"
assert ancora in pagina
bloco_cards = (
 cards("🔴 O que se sabe — desabamento na obra do Giassi, sábado (26)", [
  ("🏗️ O que caiu", "Estrutura de cobertura da obra de ampliação: vigas de madeira e metal sobre a parede de tijolos"),
  ("📍 Onde", "Giassi Supermercados, Rua João José Guimarães, 613, Centro, Sombrio — vídeo publicado às 12h08"),
  ("💨 A ventania", "Defesa Civil alertou rajadas de 66 a 89 km/h no Litoral Sul até 15h50 e temporais isolados até 18h05"),
  ("❓ O que falta confirmar", "Feridos, mortos e interdição não foram confirmados; Bombeiros, Prefeitura e Defesa Civil sem pronunciamento até 14h49"),
 ]) +
 cards("☎️ Serviço e segurança", [
  ("🚒 Emergência: 193", "Corpo de Bombeiros — estrutura caída, telha solta ou fio rompido"),
  ("🛟 Defesa Civil: 199", "Risco de novo desabamento ou dano causado pela ventania"),
  ("🚫 Não se aproxime", "Mantenha distância da obra e de qualquer estrutura atingida pelo vento"),
  ("🔄 Atualização", "Esta matéria é atualizada na mesma página quando houver confirmação oficial"),
 ]))
pagina = pagina.replace(ancora, bloco_cards + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{img}",
                        f"https://portal.livresom.com/images/{og}")
pagina = pagina.replace('<meta property="og:image:height" content="675">',
                        '<meta property="og:image:height" content="630">')
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert "GIASSI2026-01" in pagina and og in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

staging = BASE / ".tmp-giassi-urgente-20261226"
staging.mkdir(exist_ok=True)
(staging / "registro.json").write_text(json.dumps(art, ensure_ascii=False, indent=2), encoding="utf-8")
print("registro staging ok")
