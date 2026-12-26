#!/usr/bin/env python3
"""EXTRA SC 26/12/2026 — morte em Içara. Ordem do Maikon: notícia EXTRA
catarinense em destaque no feed. Fato apurado pelo Canal Criciúma /
Melhores Publicações (@melhorespublicacoess, coautoria @canalcriciuma);
sem confirmação oficial de Bombeiros/PM/Prefeitura até a publicação —
atribuído, causa não afirmada. Capa: foto real de arquivo da Praça
São Donato, Prefeitura de Içara, legendada como arquivo."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong

slug = "icara-homem-25-anos-morre-apos-passar-mal-rua-jardim-silvana-sabado-26-dezembro"
img = "icara-extra-homem-morre-jardim-silvana-20261226.webp"
og = "icara-extra-homem-morre-jardim-silvana-20261226-og.jpg"

webp = BASE / "images" / img
if not webp.exists():
    foto = Image.open("/tmp/icara-9.jpg").convert("RGB")  # 1600x1200 real
    # recorte 16:9 da parte superior (igreja + praça), sem deformar
    w, h = foto.size
    foto = foto.crop((0, 0, w, int(w * 9 / 16))).resize((1200, 675), Image.LANCZOS)
    capa = foto.copy()
    d = ImageDraw.Draw(capa, "RGBA")
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    d.rectangle([0, 675 - 170, 1200, 675], fill=(8, 10, 18, 238))
    d.rectangle([0, 675 - 178, 1200, 675 - 170], fill=(220, 30, 40, 255))
    d.ellipse([28, 675-158, 56, 675-130], fill=(255,40,40,255))
    d.text((68, 675 - 162), "EXTRA · SANTA CATARINA",
           font=ImageFont.truetype(bold, 36), fill=(255, 80, 80))
    d.text((28, 675 - 112), "Içara: homem morre após passar mal na rua",
           font=ImageFont.truetype(bold, 42), fill=(255, 255, 255))
    d.text((28, 675 - 52), "Foto de arquivo: Praça São Donato — Prefeitura de Içara",
           font=ImageFont.truetype(bold, 25), fill=(200, 215, 235))
    d.rectangle([0, 0, 330, 52], fill=(8, 10, 18, 210))
    d.text((16, 10), "PORTAL LIVRESOM", font=ImageFont.truetype(bold, 30),
           fill=(255, 255, 255))
    for q in (60, 54, 48, 42, 36):
        capa.save(webp, "WEBP", quality=q, method=6)
        if webp.stat().st_size <= 120000:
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
 "Um homem de cerca de 25 anos, ainda não identificado, morreu após passar mal e desmaiar em via pública na manhã deste sábado (26), no bairro Jardim Silvana, em Içara, no Sul de Santa Catarina. A ocorrência foi registrada por volta das 11h30, na rua Lúcia de Lucca, segundo apuração do Canal Criciúma, divulgada em conjunto com o perfil Melhores Publicações.",
 "Conforme a apuração feita no local, o homem caminhava pela rua quando desmaiou. Antes de cair, segundo testemunhas ouvidas pela reportagem, ele teria tentado entrar em algumas residências da via. O Corpo de Bombeiros foi acionado para atender à ocorrência, mas o homem morreu poucos instantes depois. Imagens do local mostram policiais militares preservando a área, com o corpo coberto na calçada.",
 "A morte aconteceu em meio ao calor extremo deste sábado no Sul catarinense, com sensação térmica próxima dos 50 graus em Içara, segundo a mesma apuração. Até a publicação desta matéria, não havia confirmação oficial sobre a causa da morte, nem divulgação da identidade do homem. O Portal LivreSom não atribui a morte ao calor nem a qualquer outra causa sem confirmação de órgão oficial.",
 "O sábado (26) foi de calorão em todo o Sul de Santa Catarina, com alerta laranja do Instituto Nacional de Meteorologia (INMET) para a região e rajadas de vento que derrubaram estruturas em Sombrio e esvaziaram praias de Balneário Gaivota e Torres. Em dias assim, a Defesa Civil recomenda beber água com frequência, evitar exposição ao sol nos horários mais quentes e procurar atendimento ao primeiro sinal de mal-estar.",
 "Serviço — onde: rua Lúcia de Lucca, bairro Jardim Silvana, Içara (SC); quando: manhã deste sábado (26), por volta das 11h30; atendimento: Corpo de Bombeiros acionado, Polícia Militar no local. Em emergência, ligue 193 (Bombeiros) ou 190 (Polícia Militar). Esta matéria será atualizada na mesma página assim que houver confirmação oficial sobre identidade e causa da morte.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Canal Criciúma e do perfil Melhores Publicações. Narração: repórter do Portal LivreSom.",
]

art = {
 "slug": slug,
 "titulo": "EXTRA SC — Içara: homem de cerca de 25 anos morre após passar mal e desmaiar na rua neste sábado (26)",
 "subtitulo": "Ocorrência foi por volta das 11h30 na rua Lúcia de Lucca, no Jardim Silvana, em meio a sensação térmica próxima dos 50°C; identidade e causa da morte ainda não foram confirmadas oficialmente",
 "resumo": "Homem de cerca de 25 anos, ainda não identificado, morreu após passar mal e desmaiar na rua Lúcia de Lucca, no Jardim Silvana, em Içara, na manhã deste sábado (26), em meio ao calor extremo no Sul de SC",
 "cidade": "Içara (SC)", "cidade_key": "regiao",
 "cidades_keys": ["criciuma"],
 "categoria": "Extra SC", "categoria_key": "extra-sc",
 "data": "2026-12-26", "hora": "18:45",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Foto de arquivo: Praça São Donato, em Içara — Prefeitura de Içara",
 "imagem_tipo": "foto",
 "img_alt": "Praça São Donato, em Içara, com a igreja matriz ao fundo e árvores sob sol forte, em foto de arquivo da Prefeitura de Içara",
 "fonte_nome": "Canal Criciúma (@canalcriciuma) e Melhores Publicações (@melhorespublicacoess), 26/12/2026",
 "fontes": [{"titulo": "Canal Criciúma e Melhores Publicações: homem morre após passar mal em via pública em Içara, 26/12/2026",
             "slug_curto": "ICARA2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": 0,
 "label": "🔴 EXTRA SC · Içara · 26/12, 18:45",
 "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}

mp3 = BASE / "audios" / art["audio"]
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    for escrito, falado in [("193", "um nove três"), ("190", "um nove zero"),
                            ("Maikon", "Máikon"), ("INMET", "I N M E T")]:
        texto = texto.replace(escrito, falado)
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", art["audio"], mp3.stat().st_size)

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
ancora = "<p>Um homem de cerca de 25 anos"
assert ancora in pagina
bloco_cards = (
 cards("🔴 EXTRA SC — o que se sabe até agora", [
  ("📍 Onde", "Rua Lúcia de Lucca, Jardim Silvana, Içara (SC)"),
  ("🕒 Quando", "Manhã deste sábado (26), por volta das 11h30"),
  ("🌡️ Calor", "Sensação térmica próxima dos 50°C, segundo a apuração no local"),
  ("❓ Causa", "Ainda sem confirmação oficial — identidade também não divulgada"),
 ]) +
 cards("☎️ Serviço", [
  ("🚒 Emergência: 193", "Corpo de Bombeiros"),
  ("🚨 Emergência: 190", "Polícia Militar"),
  ("🔄 Atualização", "Esta matéria é atualizada na mesma página com a confirmação oficial"),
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
assert "ICARA2026-01" in pagina and og in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

staging = BASE / ".tmp-extra-icara-20261226"
staging.mkdir(exist_ok=True)
(staging / "registro.json").write_text(json.dumps(art, ensure_ascii=False, indent=2), encoding="utf-8")
print("registro staging ok")
