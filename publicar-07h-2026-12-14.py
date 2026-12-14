#!/usr/bin/env python3
"""Edição 07h 14/12/2026: (1) Defesa Civil previsão 5 dias nº 348/2026 (item 172
da coleta, fonte oficial conferida na página); (2) Energia do Natal CERSUL
encerra em Morro Grande sábado 19/12 (item 174, Portal Litoral Sul conferido,
foto real da etapa de Turvo com crédito). Item 173 (Alalunga V) sem balanço
novo: não duplicar. Vozes: Clima e padrão."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 221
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

img1 = "defesa-civil-temporais-segunda-frente-fria-sombrio-gaivota.webp"
processar(BASE / "images/media-generation-defesa-civil-temporais-segunda-0-cb741547-d61e-44b4-9285-4939d9fa73dd.webp", img1)
img2 = "energia-natal-cersul-morro-grande-19-dezembro.webp"
processar(BASE / "images/.raw-cersul-turvo.jpg", img2)

slug1 = "defesa-civil-temporais-segunda-14-dezembro-frente-fria-sombrio-gaivota"
titulo1 = ("Defesa Civil prevê temporais nesta segunda (14) com frente fria e "
           "ciclone extratropical; terça perde força e quinta e sexta volta o tempo firme")
sub1 = ("Previsão para os próximos 5 dias, elaborada às 5h desta segunda, aponta risco "
        "moderado a alto de destelhamentos, queda de árvores, alagamentos e enxurradas pontuais")
rec1 = {"slug": slug1, "titulo": titulo1, "subtitulo": sub1,
 "cidade": "Sombrio", "cidade_key": "sombrio",
 "categoria": "Clima", "categoria_key": "clima",
 "data": "2026-12-14", "hora": "07:00", "resumo": sub1[:160],
 "imagem": img1, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade desta previsão: de segunda-feira, 14/12/2026, a sexta-feira, 18/12/2026 (Defesa Civil de Santa Catarina, previsão para os próximos 5 dias nº 348/2026, elaborada às 5h desta segunda). Avisos podem ser atualizados a qualquer momento; confira sempre a atualização mais recente.",
  "A Defesa Civil de Santa Catarina prevê que as instabilidades ganham força nesta segunda-feira (14), com a formação de uma frente fria associada a um ciclone extratropical que tende a se formar entre o Rio Grande do Sul e o Uruguai. Segundo a previsão para os próximos 5 dias nº 348/2026, elaborada às 5h desta segunda pela meteorologista Jéssica Silva, os temporais começam durante a madrugada no Grande Oeste e nas áreas de divisa com o Rio Grande do Sul — faixa que inclui Sombrio, Balneário Gaivota e os municípios da AMESC — e avançam para as demais regiões ao longo do dia, acompanhados por raios, rajadas de vento fortes, chuva intensa em curtos períodos e queda de granizo.",
  "O risco, segundo a Defesa Civil, é moderado a alto para ocorrências associadas a destelhamentos, danos na rede elétrica, queda de galhos e árvores, alagamentos e enxurradas pontuais. Há condições para tempestades severas de maneira localizada, especialmente no Grande Oeste, no Planalto Norte, no Litoral Norte e no Vale do Itajaí. Na madrugada, uma observação da Defesa Civil já apontava temporais isolados de intensidade moderada a forte, com raios, rajadas, granizo e alagamentos pontuais no Litoral Sul. Para esta segunda, o INMET mantém aviso laranja de tempestade até o meio-dia e aviso amarelo até as 23h59, como o Portal LivreSom já informou no Bom dia AMESC.",
  "Na madrugada de terça-feira (15), o tempo continua instável em Santa Catarina, com condições para temporais isolados, especialmente no Oeste e nas áreas de divisa com o Paraná, e risco baixo a moderado de alagamentos, danos na rede elétrica, queda de galhos e árvores e destelhamentos. Ao longo do dia, com o afastamento do sistema para alto mar, as instabilidades tendem a perder força e a chuva passa a ocorrer de maneira intermitente, de fraca a moderada intensidade. Para terça, o INMET também mantém aviso amarelo de tempestade, das 0h01 às 23h59, incluindo Sombrio e Balneário Gaivota.",
  "Na quarta-feira (16), o tempo permanece instável no estado, com condições para pancadas de chuva isoladas, com trovoadas, especialmente na metade leste, e risco baixo de alagamentos pontuais, queda de galhos e destelhamentos. Na quinta-feira (17) e na sexta-feira (18), a tendência é de tempo firme em grande parte de Santa Catarina, com variação de nebulosidade e chuva fraca e isolada no Litoral, devido à circulação marítima.",
  "Em caso de rajadas de vento, a recomendação oficial é não se abrigar debaixo de árvores, por causa do risco de queda e de descargas elétricas, e não estacionar veículos perto de torres de transmissão e placas de propaganda. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina e do INMET. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Defesa Civil de Santa Catarina (previsão para os próximos 5 dias nº 348/2026, 14/12/2026 às 5h, meteorologista Jéssica Silva)",
 "fonte_url": "https://www.defesacivil.sc.gov.br/2026/12/14/previsao-para-os-proximos-5-dias-14-12-3/",
 "destaque": False, "secao": "grid", "ordem": 101,
 "img_alt": "Rua molhada de cidade litorânea sob nuvens escuras de temporal, com raio no horizonte sobre o mar e árvores dobradas pelo vento",
 "cidades_keys": ["sombrio", "gaivota"],
 "label": "Clima · Sombrio · 14/12, 07:00",
 "data_cat": "", "data_city": ""}

slug2 = "energia-natal-cersul-morro-grande-sabado-19-dezembro"
titulo2 = ("Energia do Natal CERSUL encerra a edição 2026 em Morro Grande, "
           "no sábado (19), depois de passar por Turvo e Ermo")
sub2 = ("Ação com o tema “A energia que conecta pessoas” reuniu famílias e crianças em "
        "Turvo no dia 5 e seguiu para Ermo no dia 12; local e horário em Morro Grande ainda não foram divulgados")
rec2 = {"slug": slug2, "titulo": titulo2, "subtitulo": sub2,
 "cidade": "Morro Grande", "cidade_key": "morro-grande",
 "categoria": "Cultura", "categoria_key": "cultura",
 "data": "2026-12-14", "hora": "07:00", "resumo": sub2[:160],
 "imagem": img2, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Foto: Assessoria de Comunicação da CERSUL, via Portal Litoral Sul (etapa de Turvo, 5/12)",
 "imagem_tipo": "foto",
 "corpo": [
  "O Energia do Natal CERSUL 2026 encerra a edição deste ano em Morro Grande, no sábado, 19 de dezembro, depois de passar por Turvo e Ermo. A informação é da assessoria de comunicação da CERSUL, divulgada pelo Portal Litoral Sul. A fonte não informa o local nem o horário da etapa de Morro Grande — o Portal LivreSom atualizará esta matéria quando a cooperativa ou a prefeitura divulgarem esses detalhes, sem inventar horário.",
  "A edição começou em Turvo, no sábado, 5 de dezembro, reunindo famílias, crianças e a comunidade em uma tarde de atrações e convivência. Depois, a programação seguiu para Ermo, no dia 12, e finaliza no dia 19 em Morro Grande, último município a receber a ação especial neste ano.",
  "Com o tema “A energia que conecta pessoas”, o Energia do Natal integra o propósito da CERSUL de estar próxima das comunidades onde atua, valorizando a convivência, a solidariedade e os momentos que aproximam as pessoas, segundo a cooperativa. Para o presidente da CERSUL, Andrei Magagnin, a presença e o envolvimento das famílias dão significado à iniciativa: “É muito gratificante ver a comunidade participando, as famílias reunidas e as crianças aproveitando cada momento. O Energia do Natal representa aquilo em que acreditamos: a energia que conecta pessoas é o amor”, destacou, em declaração divulgada pela assessoria.",
  "Morro Grande, Turvo e Ermo fazem parte da área de cobertura do Portal LivreSom na AMESC. Quem for participar do encerramento no sábado (19) deve acompanhar os canais da CERSUL e da Prefeitura de Morro Grande para a confirmação do local e do horário.",
  "Por Maikon Cristian — Portal LivreSom, com informações da assessoria de comunicação da CERSUL, via Portal Litoral Sul. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Portal Litoral Sul (assessoria de comunicação da CERSUL, 07/12/2026)",
 "fonte_url": "https://portallitoralsul.com.br/noticia/59909/energia-do-natal-cersul-reune-familias-e-fortalece-lacos-de-conexao-em-turvo",
 "destaque": False, "secao": "grid", "ordem": 100,
 "img_alt": "Crianças e famílias participam do Energia do Natal CERSUL em ginásio, com personagens natalinos, na etapa de Turvo",
 "cidades_keys": ["morro-grande", "turvo", "ermo"],
 "label": "Cultura · Morro Grande · 14/12, 07:00",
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

for rec, voz in ((rec1, "avocado_v2:vdc_5723"), (rec2, "avocado_v2:vdc_5723_pt_br_2324b424")):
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
