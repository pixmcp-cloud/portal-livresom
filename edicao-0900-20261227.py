#!/usr/bin/env python3
"""Edição regional das 09h de 27/12/2026.
1) Matéria nova: frentista assaltado em posto na Próspera, Criciúma, às 4h10
   deste domingo (27) — Engeplus com informações da Polícia Militar, via
   Vitrine do Sul (publicado 07h58). Quatro homens, arma, cerca de R$ 150 e
   tanque cheio; buscas sem suspeito; BO registrado. Sem nome/idade do
   trabalhador nem nome do posto na fonte — omitidos.
2) Atualização das 09h do Bom Dia AMESC 27/12 (mesma URL): itens 846/847 da
   coleta das 08h21 — Estrada do Mar (ERS-389) e BR-101/RS fluindo no
   monitoramento das 07h49–07h51 (Motiva Gaúcha/Brigada Militar, via Vale
   Digital Play) e alerta laranja do INMET de domingo (11h–23h59) fora da
   AMESC nas regiões divulgadas, sem rebaixar o risco da tarde (Defesa
   Civil SC nº 361/2026 das 05h). Áudio novo -v2 só com a atualização.
Capa Criciúma: foto real de arquivo de bomba de posto (Mariordo/Wikimedia
Commons, CC BY-SA 3.0), inédita no Portal, conferida visualmente."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ = "avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong (Polícia/Serviço)

slug = "criciuma-frentista-assaltado-posto-prospera-madrugada-domingo-27-dezembro"
img = "criciuma-frentista-assaltado-posto-prospera-20261227.webp"
og = "criciuma-frentista-assaltado-posto-prospera-20261227-og.jpg"

webp = BASE / "images" / img
if not webp.exists():
    foto = Image.open("/tmp/posto-criciuma-capa.jpg").convert("RGB")
    fundo = foto.resize((1200, 675), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    capa = fundo.copy()
    capa.paste(foto.resize((1012, 675), Image.LANCZOS), (94, 0))
    d = ImageDraw.Draw(capa, "RGBA")
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    d.rectangle([0, 675 - 150, 1200, 675], fill=(8, 10, 18, 235))
    d.rectangle([0, 675 - 158, 1200, 675 - 150], fill=(220, 30, 40, 255))
    d.text((28, 675 - 140), "CRICIÚMA · SEGURANÇA",
           font=ImageFont.truetype(bold, 32), fill=(255, 210, 63))
    d.text((28, 675 - 98), "Frentista é assaltado em posto na Próspera",
           font=ImageFont.truetype(bold, 40), fill=(255, 255, 255))
    d.text((28, 675 - 44), "Foto de arquivo: Mariordo/Wikimedia Commons (CC BY-SA 3.0)",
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
 "Um frentista foi assaltado em um posto de combustíveis na região da Próspera, em Criciúma, por volta das 4h10 da madrugada deste domingo (27). O caso foi divulgado pelo portal Engeplus com informações da Polícia Militar.",
 "Segundo o relato do trabalhador à Polícia Militar, ele se preparava para abastecer um veículo quando quatro homens anunciaram o assalto e o ameaçaram com uma arma. Os assaltantes levaram cerca de R$ 150 do frentista e ainda exigiram que ele completasse o tanque do carro antes de fugirem.",
 "A Polícia Militar fez buscas nas proximidades do posto, mas não encontrou nenhum suspeito. Um boletim de ocorrência foi registrado, e o caso segue para investigação. O nome e a idade do trabalhador e o nome do posto não foram divulgados.",
 "Serviço — onde: posto de combustíveis na região da Próspera, em Criciúma; quando: por volta das 4h10 da madrugada deste domingo (27); o que levaram: cerca de R$ 150 e o tanque do carro completo. Em emergência, ligue 190, da Polícia Militar; denúncias podem ser feitas de forma anônima pelo 181.",
 "Por Maikon Cristian — Portal LivreSom, com informações do portal Engeplus e da Polícia Militar. Narração: repórter do Portal LivreSom.",
]

art = {
 "slug": slug,
 "titulo": "Criciúma: frentista é assaltado por quatro homens em posto na Próspera na madrugada deste domingo (27)",
 "subtitulo": "Trabalhador foi ameaçado com arma por volta das 4h10, perdeu cerca de R$ 150 e foi obrigado a completar o tanque do carro; Polícia Militar fez buscas, não encontrou suspeitos e registrou boletim de ocorrência",
 "resumo": "Frentista foi assaltado por quatro homens armados em posto na região da Próspera, em Criciúma, às 4h10 deste domingo (27); levaram cerca de R$ 150 e exigiram o tanque cheio, segundo a Polícia Militar",
 "cidade": "Criciúma", "cidade_key": "criciuma",
 "cidades_keys": ["criciuma"],
 "categoria": "Segurança", "categoria_key": "seguranca",
 "data": "2026-12-27", "hora": "09:00",
 "imagem": img, "img_w": 1200, "img_h": 675,
 "imagem_credito": "Foto de arquivo: Mariordo/Wikimedia Commons (CC BY-SA 3.0) — bomba de posto de combustíveis; não é o posto do assalto",
 "imagem_tipo": "foto",
 "img_alt": "Bomba de posto de combustíveis com bicos de gasolina e etanol em primeiro plano, em foto de arquivo",
 "fonte_nome": "Portal Engeplus, com informações da Polícia Militar, via Vitrine do Sul, 27/12/2026 às 07h58",
 "fontes": [{"titulo": "Vitrine do Sul — frentista é assaltado em posto de combustíveis em Criciúma (Engeplus/Polícia Militar), 27/12/2026",
             "slug_curto": "POLICIA2026-01"}],
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": 0,
 "label": "Segurança · Criciúma · 27/12, 09:00",
 "data_cat": "", "data_city": "",
 "autor": "Maikon Cristian", "autor_url": "/maikon.html",
 "autor_foto": "/maikon-cristian-colunista-20261216-480.webp",
 "audio": slug + ".mp3", "corpo": corpo,
}

def gerar_audio(mp3, texto):
    if mp3.exists():
        print("audio existe", mp3.name, mp3.stat().st_size); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", mp3.name, x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3.name, mp3.stat().st_size)

texto = art["titulo"] + ". " + " ".join(corpo)
for escrito, falado in [("190", "um nove zero"), ("181", "um oito um"),
                        ("Maikon", "Máikon"), ("R$ 150", "cento e cinquenta reais")]:
    texto = texto.replace(escrito, falado)
gerar_audio(BASE / "audios" / art["audio"], texto)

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
ancora = "<p>Um frentista foi assaltado"
assert ancora in pagina
bloco_cards = (
 cards("🚔 O assalto — Próspera, Criciúma, domingo (27)", [
  ("📍 Onde", "Posto de combustíveis na região da Próspera, em Criciúma"),
  ("🕓 Quando", "Por volta das 4h10 da madrugada deste domingo (27)"),
  ("👥 Como foi", "Quatro homens anunciaram o assalto e ameaçaram o frentista com uma arma"),
  ("💸 O que levaram", "Cerca de R$ 150 do trabalhador e o tanque do carro completo"),
 ]) +
 cards("☎️ Serviço", [
  ("🚨 Emergência: 190", "Polícia Militar — emergências"),
  ("📞 Denúncia anônima: 181", "Disque-Denúncia — sigilo garantido"),
  ("📝 Boletim registrado", "Buscas feitas nas proximidades, sem suspeito encontrado até a divulgação"),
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
assert "POLICIA2026-01" in pagina and og in pagina
destino = BASE / "noticias" / f"{slug}.html"
destino.write_text(pagina, encoding="utf-8")
print("pagina", slug, len(pagina))

# ---- Atualização das 09h do Bom Dia AMESC (mesma URL, itens 846/847)
bom = BASE / "noticias" / "bom-dia-amesc-2026-12-27.html"
html_bom = bom.read_text(encoding="utf-8")
assert "Atualização — 27/12/2026 hr09:00" not in html_bom
atualizacao_texto = (
 "Atualização das nove da manhã deste domingo, vinte e sete de dezembro. "
 "Estrada do Mar e BR-101 no Rio Grande do Sul fluindo na manhã de retorno do Natal: "
 "o monitoramento das sete e quarenta e nove da Motiva Gaúcha não registrava acidente nem interdição na Freeway e na BR-101 gaúcha, "
 "e o painel do Comando Rodoviário da Brigada Militar apontava trânsito normal nos trechos monitorados do litoral às sete e cinquenta e um, "
 "incluindo a Estrada do Mar, a ERS-389, que estava bloqueada no sábado em Atlântida Sul pela queda de postes no temporal e aparecia fluindo em Osório, "
 "com velocidades médias de setenta e três a setenta e sete quilômetros por hora. "
 "No pedágio de Três Cachoeiras passavam trinta veículos por minuto, vinte e dois no sentido norte, rumo a Santa Catarina. "
 "A projeção da Motiva é de duzentos e noventa e seis mil veículos neste domingo nas rodovias da concessionária, o maior fluxo do feriadão, "
 "com orientação de viajar antes das sete da manhã ou depois das nove da noite. "
 "Na BR-101 Sul catarinense, o pico de retorno entre Paulo Lopes e Passo de Torres segue previsto das dez da manhã às quatro da tarde. "
 "E o tempo: o alerta laranja de tempestade do INMET para este domingo, das onze da manhã às onze e cinquenta e nove da noite, "
 "vale para quinhentos e cinquenta e três municípios, duzentos e dezoito em Santa Catarina, mas nas regiões divulgadas cobre o Oeste, o Norte, "
 "o Vale do Itajaí e a Grande Florianópolis, sem o Sul e a AMESC. Isso não zera o risco por aqui: a Defesa Civil de Santa Catarina mantém, "
 "na previsão das cinco da manhã, domingo instável com temporais especialmente à tarde em Sombrio e Balneário Gaivota, "
 "risco moderado a alto de alagamentos, queda de galhos e árvores, dano à rede elétrica e destelhamentos, com máximas de vinte e cinco a vinte e oito graus no Litoral. "
 "Alertas gratuitos por mensagem: envie o CEP para quarenta mil cento e noventa e nove. Emergências: Defesa Civil, um nove nove; Bombeiros, um nove três. "
 "Narração: repórter do Portal LivreSom.")
gerar_audio(BASE / "audios" / "bom-dia-amesc-2026-12-27-v2.mp3", atualizacao_texto)

bloco_bom = (
 cards("🔄 Atualização — 27/12/2026 hr09:00", [
  ("🛣️ Estrada do Mar liberada", "ERS-389 fluindo em Osório na manhã de domingo, 73–77 km/h, após bloqueio de sábado em Atlântida Sul"),
  ("🚗 BR-101/RS sem ocorrência", "Três Cachoeiras: 30 veículos/min, 22 rumo a SC; projeção de 296 mil veículos no domingo (Motiva)"),
  ("⛈️ INMET laranja fora da AMESC", "Alerta de domingo 11h–23h59 cobre Oeste, Norte, Vale do Itajaí e Grande Florianópolis em SC"),
  ("⚠️ Risco da tarde mantido", "Defesa Civil SC: temporal à tarde em Sombrio/Gaivota, máximas de 25–28°C no Litoral"),
 ]) +
 "<p><strong>Atualização — 27/12/2026 hr09:00:</strong> a Estrada do Mar (ERS-389), bloqueada no sábado (26) em Atlântida Sul pela queda de postes no temporal, aparecia fluindo na manhã deste domingo (27) no monitoramento do Comando Rodoviário da Brigada Militar, com trânsito normal nos dois sentidos em Osório e velocidades médias de 73 a 77 km/h. Às 7h49, a Motiva Gaúcha não registrava acidente nem interdição na Freeway e na BR-101 gaúcha; no pedágio de Três Cachoeiras passavam 30 veículos por minuto, 22 no sentido Norte, rumo a Santa Catarina. A projeção da concessionária é de 296 mil veículos neste domingo, o maior fluxo do feriadão de Natal, com orientação de viajar antes das 7h ou depois das 21h. Na BR-101 Sul catarinense, o pico de retorno entre Paulo Lopes e Passo de Torres segue previsto das 10h às 16h. Emergências nas rodovias da Motiva pelo 0800 000 0290 e na BR-101 Sul pelo 0800 255 5550; Polícia Rodoviária Federal pelo 191.</p>"
 "<p>Também neste domingo, o alerta laranja de tempestade do Instituto Nacional de Meteorologia (INMET), válido das 11h às 23h59 para 553 municípios (218 em Santa Catarina), nas regiões divulgadas cobre em SC o Oeste, o Norte, o Vale do Itajaí e a Grande Florianópolis, sem o Sul e a AMESC. O risco local segue mantido: a Defesa Civil de Santa Catarina, na previsão nº 361/2026 das 5h, mantém domingo instável com temporais especialmente à tarde em Sombrio e Balneário Gaivota, risco moderado a alto de alagamentos e enxurradas, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos, com máximas de 25 a 28 graus no Litoral. Alertas gratuitos por SMS enviando o CEP para 40199; emergências pelo 199, da Defesa Civil, e 193, dos Bombeiros.</p>")
ancora_bom = "<p>TEMPO: o domingo amanhece"
assert ancora_bom in html_bom
html_bom = html_bom.replace(ancora_bom, bloco_bom + ancora_bom, 1)
# fontes novas no bloco Fontes
assert "</ul></section>" in html_bom
novas_fontes = (
 '<li><span class="pl-fonte-titulo">Vale Digital Play — Freeway e BR-101 fluem na manhã de domingo; monitoramento Motiva Gaúcha/Brigada Militar das 07h49–07h51, 27/12/2026</span><br>'
 '<a href="https://fonte.livresom.com/TRANSITO2026-01" target="_blank" rel="nofollow noopener">fonte.livresom.com/TRANSITO2026-01</a></li>'
 '<li><span class="pl-fonte-titulo">INMET via Mundo Latino — alerta laranja de tempestade em 553 cidades neste domingo (27), das 11h às 23h59</span><br>'
 '<a href="https://fonte.livresom.com/TEMPO2026-28" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2026-28</a></li>')
html_bom = html_bom.replace("</ul></section>", novas_fontes + "</ul></section>", 1)
# áudio novo da atualização
assert html_bom.count('name="portal:audio"') == 1
html_bom = html_bom.replace('content="/audios/bom-dia-amesc-2026-12-27.mp3"',
                            'content="/audios/bom-dia-amesc-2026-12-27-v2.mp3"')
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
    assert marca not in html_bom, marca
bom.write_text(html_bom, encoding="utf-8")
print("bom-dia atualizado", len(html_bom))

staging = BASE / ".tmp-edicao-0900-20261227"
staging.mkdir(exist_ok=True)
(staging / "registro.json").write_text(json.dumps(art, ensure_ascii=False, indent=2), encoding="utf-8")
print("registro staging ok")
