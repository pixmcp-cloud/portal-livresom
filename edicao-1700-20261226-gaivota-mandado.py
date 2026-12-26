#!/usr/bin/env python3
"""Edição regional das 17h de 26/12/2026 — item 822 da coleta das 16h21.
PM cumpre mandado de prisão civil em Balneário Gaivota neste sábado (26),
divulgado às 15h24 no perfil oficial @pmscsombrio (fonte primária).
Nome/idade/bairro/horário exato não divulgados — omitidos. Natureza civil
clara. Capa: foto real de arquivo da PMSC (pm.sc.gov.br), inédita no Portal,
legendada como arquivo; nunca desenho nem repetida."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (Polícia/Segurança)

slug = "balneario-gaivota-pm-cumpre-mandado-prisao-civil-rondas-sabado-26-dezembro"
img = "balneario-gaivota-pm-mandado-prisao-civil-rondas-20261226.webp"
og = "balneario-gaivota-pm-mandado-prisao-civil-rondas-20261226-og.jpg"

# ---- capa 16:9: foto real PMSC inteira (contain) sobre fundo desfocado
webp = BASE / "images" / img
if not webp.exists():
    foto = Image.open("/tmp/pm-gaivota-capa.png").convert("RGB")  # 720x405 real
    fundo = foto.resize((1200, 675), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    capa = fundo.copy()
    capa.paste(foto.resize((1080, 608), Image.LANCZOS), (60, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    d.rectangle([0, 675 - 150, 1200, 675], fill=(8, 10, 18, 235))
    d.rectangle([0, 675 - 158, 1200, 675 - 150], fill=(220, 30, 40, 255))
    d.text((28, 675 - 140), "BALNEÁRIO GAIVOTA · SEGURANÇA",
           font=ImageFont.truetype(bold, 32), fill=(255, 210, 63))
    d.text((28, 675 - 98), "PM cumpre mandado de prisão civil durante rondas",
           font=ImageFont.truetype(bold, 40), fill=(255, 255, 255))
    d.text((28, 675 - 44), "Foto de arquivo: Polícia Militar de Santa Catarina",
           font=ImageFont.truetype(bold, 25), fill=(200, 215, 235))
    d.rectangle([0, 0, 330, 52], fill=(8, 10, 18, 210))
    d.text((16, 10), "PORTAL LIVRESOM", font=ImageFont.truetype(bold, 30),
           fill=(255, 255, 255))
    for q in (84, 78, 72, 66, 60, 54):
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
 "A Polícia Militar cumpriu neste sábado (26), em Balneário Gaivota, um mandado de prisão civil durante rondas na cidade. A ocorrência foi divulgada às 15h24 pelo perfil oficial da 2ª Companhia da Polícia Militar de Sombrio, responsável pelo policiamento na região.",
 "Segundo a Polícia Militar, durante as rondas os policiais abordaram um homem e, na consulta aos sistemas, constataram que havia um mandado de prisão civil ativo contra ele. Diante da ordem judicial vigente, o homem foi preso e encaminhado ao Presídio Regional de Araranguá.",
 "O mandado cumprido é de natureza civil — não se trata de prisão por crime. Ordens desse tipo são expedidas pela Justiça em processos cíveis e, quando cumpridas, a pessoa é recolhida ao sistema prisional até que a situação que motivou a ordem seja resolvida ou reavaliada pelo juízo responsável.",
 "A Polícia Militar não divulgou o nome, a idade nem o bairro da abordagem. O Portal LivreSom atualizará esta matéria, na mesma página, assim que a corporação divulgar novas informações sobre a ocorrência.",
 "Serviço — onde: Balneário Gaivota, durante rondas da Polícia Militar; quando: neste sábado (26), com divulgação oficial às 15h24; para onde: o homem foi encaminhado ao Presídio Regional de Araranguá. Em emergência ou para denúncias, ligue 190, da Polícia Militar.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar de Santa Catarina, 2ª Companhia de Sombrio. Narração: repórter do Portal LivreSom.",
]

art = {
 "slug": slug,
 "titulo": "Balneário Gaivota: PM cumpre mandado de prisão civil durante rondas neste sábado (26)",
 "subtitulo": "Homem foi abordado durante rondas na cidade, tinha mandado de prisão civil ativo e foi encaminhado ao Presídio Regional de Araranguá, segundo a Polícia Militar; divulgação oficial saiu às 15h24",
 "resumo": "Polícia Militar cumpriu neste sábado (26), em Balneário Gaivota, um mandado de prisão civil durante rondas; o homem abordado foi encaminhado ao Presídio Regional de Araranguá",
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota",
 "cidades_keys": ["gaivota"],
 "categoria": "Segurança", "categoria_key": "seguranca",
 "data": "2026-12-26", "hora": "17:00",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Foto de arquivo: Polícia Militar de Santa Catarina (PMSC)",
 "imagem_tipo": "foto",
 "img_alt": "Viatura da Polícia Militar de Santa Catarina parada em rua residencial, com dois policiais de costas ao lado do veículo, em foto de arquivo da corporação",
 "fonte_nome": "Polícia Militar de Santa Catarina — 2ª Companhia de Sombrio (@pmscsombrio), 26/12/2026 às 15h24",
 "fontes": [{"titulo": "Polícia Militar de Santa Catarina — 2ª Companhia de Sombrio (@pmscsombrio): cumprimento de mandado de prisão civil em Balneário Gaivota, 26/12/2026 às 15h24",
             "slug_curto": "PM2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": 0,
 "label": "Segurança · Balneário Gaivota · 26/12, 17:00",
 "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}

# ---- áudio: sino 3s + narração 1.15x, voz Stalwart Gong
mp3 = BASE / "audios" / art["audio"]
if not mp3.exists():
    texto = art["titulo"] + ". " + " ".join(corpo)
    for escrito, falado in [("190", "um nove zero"), ("Maikon", "Máikon"),
                            ("@pmscsombrio", "p m s c sombrio")]:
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
ancora = "<p>A Polícia Militar cumpriu"
assert ancora in pagina
bloco_cards = (
 cards("🚔 O que aconteceu — Balneário Gaivota, sábado (26)", [
  ("📍 Onde", "Balneário Gaivota, durante rondas da Polícia Militar"),
  ("🕒 Quando", "Neste sábado (26); divulgação oficial às 15h24"),
  ("⚖️ O mandado", "Prisão civil ativa constatada na abordagem — não é prisão por crime"),
  ("🏛️ Para onde foi", "Presídio Regional de Araranguá"),
 ]) +
 cards("☎️ Serviço", [
  ("🚨 Emergência: 190", "Polícia Militar — denúncias e emergências"),
  ("🔄 Atualização", "Esta matéria é atualizada na mesma página com novas informações oficiais"),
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
assert "PM2026-01" in pagina and og in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

staging = BASE / ".tmp-edicao-1700-20261226"
staging.mkdir(exist_ok=True)
(staging / "registro.json").write_text(json.dumps(art, ensure_ascii=False, indent=2), encoding="utf-8")
print("registro staging ok")
