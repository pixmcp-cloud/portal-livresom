#!/usr/bin/env python3
"""Edição 09h 14/12/2026: (1) calendário oficial do verão 2026/2027 de
Balneário Arroio do Silva (item 180 da coleta, Portal Arroio do Silva com
fonte Prefeitura, página conferida); (2) Lei Orçamentária de Jacinto Machado
para 2027, R$ 92 milhões (item 179, DOM/SC Lei nº 1.055/2026 conferida).
Sem fato novo em Sombrio/Gaivota nesta hora. Vozes: padrão e Política."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 225, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def processar(raw, img_nome):
    im = Image.open(raw).convert("RGB")
    w, h = im.size; alvo = 3/2
    if w/h > alvo:
        nw = int(h*alvo); im = im.crop(((w-nw)//2, 0, (w-nw)//2+nw, h))
    else:
        nh = int(w/alvo); im = im.crop((0, (h-nh)//2, w, (h-nh)//2+nh))
    im = im.resize((1200, 800))
    for q in (82, 76, 70, 64, 58, 52):
        im.save(BASE / "images" / img_nome, "WEBP", quality=q)
        if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
    print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q, flush=True)

img1 = "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos.webp"
processar(BASE / "images/media-generation-raw-arroio-verao-09h-0-16438b46-7ae5-4b78-bacf-63fbb954ea77.webp", img1)
img2 = "jacinto-machado-orcamento-2027-92-milhoes.webp"
processar(BASE / "images/media-generation-raw-jacinto-orcamento-09h-0-ec28044a-99d9-472c-8854-f6535fe9023e.webp", img2)

slug1 = "arroio-do-silva-calendario-verao-2026-2027-ira-31-anos"
titulo1 = ("Verão 2026/2027 do Arroio do Silva tem IRA! nos 31 anos do município, "
           "em 29 de dezembro, e programação até o Carnarroio")
sub1 = ("Calendário oficial divulgado pela prefeitura reúne esporte, shows e festas "
        "de dezembro a fevereiro; solenidade de aniversário será às 20h30, no Palco Central")
rec1 = {"slug": slug1, "titulo": titulo1, "subtitulo": sub1,
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
 "categoria": "Cultura", "categoria_key": "cultura",
 "data": "2026-12-14", "hora": "09:00", "resumo": sub1[:160],
 "imagem": img1, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade desta agenda: programação do verão 2026/2027 de Balneário Arroio do Silva, com eventos de 17/12/2026 a 09/02/2027 no recorte desta matéria (Prefeitura Municipal de Balneário Arroio do Silva). Datas e horários podem ser alterados pela prefeitura; confira sempre a atualização mais recente.",
  "Balneário Arroio do Silva já tem o calendário oficial do verão 2026/2027. A programação divulgada pela prefeitura mistura esporte, shows e as festas de fim de ano, e o ponto alto de dezembro é o aniversário do município: na terça-feira, 29 de dezembro, a solenidade em comemoração aos 31 anos de Balneário Arroio do Silva começa às 20h30, no Palco Central, seguida do show nacional da banda IRA!, às 21h30, no mesmo palco.",
  "Antes disso, a agenda esportiva movimenta a cidade. Na quinta-feira, 17 de dezembro, às 19h45, acontece a abertura do Campeonato Sintético Sênior +48, na Praça Fábio Borges. No sábado, 19 de dezembro, o Papai Noel passa pela Praia da Caçamba às 13h e, às 13h45, a Praia Central recebe a abertura do Campeonato de Futebol de Areia Livre, a Taça Salvetti, junto com o Futebol de Areia Veterano.",
  "Na quarta-feira, 30 de dezembro, às 22h, o Palco Principal recebe o show do Jeito Louco. A virada do ano, na quinta-feira, 31 de dezembro, terá Jonas & Thiago às 21h30, show pirotécnico às 23h59 e Banda Matusa às 0h20, como o Portal LivreSom já havia adiantado. O ano novo começa com Música na Praça às 20h do dia 1º de janeiro e show da Banda Três & Um às 22h30, no Palco Principal.",
  "Em janeiro, o calendário segue com ginástica na praia, o 8º Beach Summer — Encontro de Carros Antigos, no dia 3, campeonatos praianos de vôlei e futsal, o Amanhecer com Deus, no dia 10, no Parque da Arrancada, e shows nacionais como Baitaca, no dia 15, e Mistura Fina, no dia 16, sempre às 22h30 no Palco Principal. No dia 31 de janeiro, a Festa em Honra a Nossa Senhora dos Navegantes fecha o mês, e em fevereiro o Carnarroio 2027 vai de 5 a 9, com desfile de blocos e escolas de Samba no dia 7.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura Municipal de Balneário Arroio do Silva, via Portal Arroio do Silva. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Portal Arroio do Silva (calendário oficial divulgado pela Prefeitura Municipal de Balneário Arroio do Silva)",
 "fonte_url": "https://www.arroiodosilva.com.br/confira-o-calendario-oficial-do-verao-2026-2027/",
 "destaque": False, "secao": "grid", "ordem": 105,
 "img_alt": "Palco de show ao ar livre à beira-mar ao entardecer, com banda se apresentando e público assistindo na areia",
 "cidades_keys": ["arroio-do-silva"],
 "label": "Cultura · Balneário Arroio do Silva · 14/12, 09:00",
 "data_cat": "", "data_city": ""}

slug2 = "jacinto-machado-orcamento-2027-92-milhoes-lei-1055"
titulo2 = ("Jacinto Machado terá orçamento de R$ 92 milhões em 2027, "
           "segundo a Lei Orçamentária sancionada")
sub2 = ("Lei nº 1.055, de 11 de dezembro, aprovada pela Câmara, estima a receita e fixa "
        "a despesa do município para o próximo exercício")
rec2 = {"slug": slug2, "titulo": titulo2, "subtitulo": sub2,
 "cidade": "Jacinto Machado", "cidade_key": "jacinto-machado",
 "categoria": "Política", "categoria_key": "politica",
 "data": "2026-12-14", "hora": "09:00", "resumo": sub2[:160],
 "imagem": img2, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Jacinto Machado terá um orçamento de R$ 92 milhões em 2027. É o que define a Lei nº 1.055, de 11 de dezembro de 2026, sancionada pelo prefeito após a aprovação da Câmara de Vereadores e publicada no Diário Oficial dos Municípios de Santa Catarina. A lei estima a receita e fixa a despesa do município para o exercício de 2027.",
  "Do total de R$ 92.000.000,00, R$ 70.805.000,00 correspondem ao Orçamento Fiscal e R$ 21.195.000,00 ao orçamento da seguridade social, conforme o artigo 1º da lei. É esse o teto de gastos que a prefeitura poderá executar no ano que vem, somando as áreas fiscal e de seguridade.",
  "A Lei Orçamentária Anual é a peça que autoriza, na prática, quanto o município pode arrecadar e gastar em cada área ao longo do ano, seguindo as diretrizes aprovadas antes pela Câmara. Com a sanção publicada, o orçamento de 2027 de Jacinto Machado está oficialmente fechado para o início do próximo exercício.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Lei nº 1.055, de 11/12/2026, Prefeitura de Jacinto Machado)",
 "fonte_url": "https://staticdom.consorciociga.gov.br/?r=pesquisa/entidade&id=136&data=2026-12-11",
 "destaque": False, "secao": "grid", "ordem": 104,
 "img_alt": "Vereadores de costas levantam as mãos em votação em plenário de câmara municipal de cidade pequena",
 "cidades_keys": ["jacinto-machado"],
 "label": "Política · Jacinto Machado · 14/12, 09:00",
 "data_cat": "", "data_city": ""}

for rec in (rec1, rec2):
    assert rec["slug"] not in {a["slug"] for a in artigos}
artigos = [alpha, rec1, rec2] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=600)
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

for rec, voz in ((rec1, "avocado_v2:vdc_5723_pt_br_2324b424"),
                 (rec2, "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k")):
    texto = (rec["titulo"] + ". " + " ".join(rec["corpo"])).replace("Maikon", "Máikon")
    dur = tts(texto, voz, BASE / "audios" / f"{rec['slug']}.mp3")
    home[rec["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{rec['slug']}.mp3"}
    html = gp.render_artigo(rec, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{rec['slug']}.mp3" in html
    (BASE / "noticias" / f"{rec['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("CONCLUIDO")
