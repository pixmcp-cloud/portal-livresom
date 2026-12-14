#!/usr/bin/env python3
"""Edição 16h 14/12/2026: Gaivota saúde fim de ano (Gaivota Online 14/12
14:47 + informativo oficial), Araranguá Operação Quinta Roda (PRF/PC via
Engeplus/Brasil do Trecho), Torres Cremers (item 195) + atualização tempo
terça Epagri/Ciram (item 196)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 238, len(artigos)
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

processar(BASE/"images/media-generation-raw-gaivota-saude-fim-ano-16h-0-b6ea45a7-a35b-4375-90d3-1020dd02d654.webp",
          "balneario-gaivota-saude-horarios-fim-de-ano.webp")
processar(BASE/"images/media-generation-raw-ararangua-quinta-roda-16h-0-f9167bf7-cc38-4341-9fc3-1a69961502b4.webp",
          "ararangua-operacao-quinta-roda-carretas.webp")
processar(BASE/"images/media-generation-raw-torres-cremers-maternidade-0-61bf5fc7-1f95-4ebf-9e25-458d6ee1dc54.webp",
          "torres-cremers-maternidade-plantoes-96-horas.webp")

def rec(slug, titulo, subtitulo, cidade, ckey, cat, catkey, ordem, img, alt, corpo, fonte, url):
    return {"slug": slug, "titulo": titulo, "subtitulo": subtitulo,
     "cidade": cidade, "cidade_key": ckey, "categoria": cat, "categoria_key": catkey,
     "data": "2026-12-14", "hora": "16:00", "resumo": subtitulo[:160],
     "imagem": img, "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "corpo": corpo, "fonte_nome": fonte, "fonte_url": url,
     "destaque": False, "secao": "grid", "ordem": ordem, "img_alt": alt,
     "cidades_keys": [ckey],
     "label": f"{cat} · {cidade} · 14/12, 16:00", "data_cat": "", "data_city": ""}

r1 = rec("balneario-gaivota-saude-horarios-especiais-fim-de-ano",
 "Saúde de Balneário Gaivota divulga horários de fim de ano: dia 24 até as 17h, 29 feriado e 30 e 31 ponto facultativo",
 "Cronograma vale para as Estratégias Saúde da Família, o Tratamento Fora do Domicílio e as Farmácias Municipais; dia 28 o atendimento é em horário normal",
 "Balneário Gaivota", "gaivota", "Saúde", "saude", 119,
 "balneario-gaivota-saude-horarios-fim-de-ano.webp",
 "Pacientes aguardando na entrada de unidade de saúde com decoração de Natal e profissional de jaleco no balcão",
 ["⏳ Validade deste aviso: horários especiais de fim de ano de 24/12/2026 a 31/12/2026 (Secretaria Municipal de Saúde de Balneário Gaivota). Depois disso, considere encerrado e confira a atualização mais recente.",
  "A Secretaria Municipal de Saúde de Balneário Gaivota divulgou nesta segunda-feira (14) os horários especiais de atendimento dos serviços de saúde no período de fim de ano. O cronograma vale para as Estratégias Saúde da Família (ESFs), o Tratamento Fora do Domicílio (TFD) e as Farmácias Municipais, para que os moradores possam se programar durante as festas de Natal e Ano-Novo.",
  "Na véspera de Natal, quinta-feira (24), o atendimento será das 7h30 às 11h30 e das 13h às 17h. Na segunda-feira (28), o funcionamento volta ao horário normal. Já a terça-feira (29) é feriado no município, e a quarta (30) e a quinta-feira (31), véspera de Ano-Novo, serão de ponto facultativo, sem atendimento nesses serviços.",
  "A secretaria orienta a população a conferir os horários antes de procurar atendimento, para evitar deslocamentos desnecessários no período das festas, e agradeceu a compreensão da comunidade, desejando boas festas aos gaivotenses.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Secretaria Municipal de Saúde de Balneário Gaivota, via Gaivota Online. Narração: repórter do Portal LivreSom."],
 "Secretaria Municipal de Saúde de Balneário Gaivota (informativo de fim de ano), via Gaivota Online (14/12/2026)",
 "https://www.gaivotaonline.com.br/2026/12/14/saude-de-balneario-gaivota-divulga-horarios-especiais-de-atendimento-para-o-fim-de-ano/")

r2 = rec("ararangua-operacao-quinta-roda-prf-carretas-adulteradas",
 "Operação Quinta Roda: PRF e Polícia Civil cumprem mandados em transportadora de Araranguá investigada por adulterar carretas roubadas",
 "Foram dez mandados de busca e apreensão em quatro estados, metade deles em um mesmo complexo empresarial em Araranguá; veículos com indícios de adulteração passarão por perícia",
 "Araranguá", "ararangua", "Polícia", "policia", 118,
 "ararangua-operacao-quinta-roda-carretas.webp",
 "Agentes da Polícia Rodoviária Federal inspecionando carretas em pátio de transportadora, com viatura ao fundo",
 ["Uma transportadora com complexo empresarial em Araranguá é alvo de investigação por suspeita de adulterar os sinais de identificação de carretas provenientes de roubos, para utilizá-las nas próprias operações comerciais ou destiná-las à revenda. A Polícia Rodoviária Federal (PRF) e a Polícia Civil deflagraram na manhã desta segunda-feira (14) a Operação Quinta Roda, com ações em quatro estados.",
  "Ao todo, foram cumpridos dez mandados de busca e apreensão. Metade deles foi executada no complexo empresarial em Araranguá, no Sul catarinense; os demais foram cumpridos em Mato Grosso e em Tocantins, com duas ações em cada estado, e em Goiás, com uma.",
  "Os veículos com indícios de adulteração serão examinados pela Polícia Científica. Segundo a PRF, os investigados poderão responder pelo crime de adulteração de sinal identificador de veículo automotor, cuja pena prevista é de três a seis anos de prisão.",
  "O caso segue sob investigação. O Portal LivreSom atualizará esta matéria assim que a PRF e a Polícia Civil divulgarem novos detalhes da operação.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Rodoviária Federal, via Portal Engeplus. Narração: repórter do Portal LivreSom."],
 "Polícia Rodoviária Federal (PRF), via Portal Engeplus e Brasil do Trecho (14/12/2026)",
 "https://brasildotrecho.com.br/2026/12/transportadora-investigada-carretas-roubadas-adulteradas/")

r3 = rec("torres-cremers-plantoes-96-horas-maternidade-hospital-navegantes",
 "Cremers aponta plantões de até 96 horas na maternidade do Hospital Nossa Senhora dos Navegantes, em Torres",
 "Fiscalização feita em novembro em hospitais do Litoral Norte gaúcho também encontrou falta de escala específica para a sala de parto; resultados foram apresentados a hospitais e prefeituras na sexta-feira (11)",
 "Torres", "torres", "Saúde", "saude", 117,
 "torres-cremers-maternidade-plantoes-96-horas.webp",
 "Equipe médica de jaleco em corredor de hospital ao lado de berçário com incubadoras",
 ["O Conselho Regional de Medicina do Rio Grande do Sul (Cremers) divulgou nesta segunda-feira (14) o resultado das fiscalizações realizadas ao longo de novembro em hospitais do Litoral Norte gaúcho, às vésperas da temporada de verão. No Hospital Nossa Senhora dos Navegantes, em Torres, a vistoria identificou médicos cumprindo plantões de até 96 horas ininterruptas nos setores de maternidade e atendimento obstétrico.",
  "Segundo o conselho, a instituição também não dispunha de escala médica específica para a sala de parto, ficando o atendimento sob responsabilidade do profissional que atuava na emergência. A fiscalização apontou ainda problemas de ordem administrativa no hospital.",
  "As vistorias, conduzidas pelo Departamento de Fiscalização do Cremers, também passaram por hospitais de Osório, Tramandaí e Capão da Canoa e identificaram, no conjunto, escalas médicas incompletas, falta de insumos e equipamentos básicos, deficiências estruturais, superlotação e problemas administrativos. Para o conselho, o dimensionamento das equipes já se mostra insuficiente para a demanda habitual, o que pode agravar as dificuldades de assistência com o aumento da população flutuante no verão.",
  "Na sexta-feira (11), o presidente do Cremers, Régis Angnes, e o conselheiro Mohamad Hamaoui apresentaram os resultados das fiscalizações a representantes dos hospitais e das prefeituras da região, para tratar das medidas necessárias à melhoria das condições de atendimento. O conselho reforçou a importância de providências para garantir equipes médicas adequadas e condições seguras para o exercício da Medicina, especialmente durante a temporada.",
  "O Portal LivreSom atualizará esta matéria assim que o Hospital Nossa Senhora dos Navegantes e a Prefeitura de Torres se manifestarem sobre os apontamentos.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Cremers. Narração: repórter do Portal LivreSom."],
 "Cremers — Conselho Regional de Medicina do Rio Grande do Sul (14/12/2026)",
 "https://cremers.org.br/fiscalizacoes-do-cremers-apontam-escalas-incompletas-falta-de-insumos-basicos-e-superlotacao-em-hospitais-do-litoral-norte/")

# --- atualização tempo terça: Epagri/Ciram (item 196), sem duplicar ---
slug2 = "inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota"
rec2 = next(a for a in artigos if a["slug"] == slug2)
bloco = ("Atualização — 14/12/2026 hr16:00: a Epagri/Ciram prevê que a terça-feira (15) "
 "segue instável, com nuvens e chuva em Santa Catarina, e risco de temporais isolados "
 "especialmente no oeste e nas áreas próximas ao Paraná, na madrugada e no início da "
 "manhã. No decorrer da tarde, o tempo melhora gradativamente, começando pelo oeste e "
 "pelo sul do estado, região de Sombrio e Balneário Gaivota. A temperatura diminui no "
 "oeste e no sul, ficando em torno de 23 graus, e à noite cai em todo o estado. O vento "
 "sopra de noroeste a sudoeste, fraco a moderado, com rajadas de 40 a 50 quilômetros "
 "por hora no Litoral, pelo deslocamento da frente fria por Santa Catarina e pelo Paraná.")
assert bloco not in rec2["corpo"]
rec2["corpo"] = rec2["corpo"][:-1] + [bloco, rec2["corpo"][-1]]
rec2["fonte_nome"] = ("INMET (aviso laranja de 15/12/2026, via RadarAlerta), Defesa Civil de "
 "Santa Catarina (Atenção Meteorológica nº 221/2026, 14/12/2026 às 10h10) e Epagri/Ciram "
 "(previsão para terça-feira, 15/12/2026, via Notícias SC)")

novos = [r1, r2, r3]
assert not ({r["slug"] for r in novos} & {a["slug"] for a in artigos})
artigos = [alpha] + novos + artigos[1:]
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

vozes = {r1["slug"]: "avocado_v2:qvd_03311",          # Saúde
         r2["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424",  # Polícia
         r3["slug"]: "avocado_v2:qvd_03311"}          # Saúde
for r in novos:
    dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
              vozes[r["slug"]], BASE / "audios" / f"{r['slug']}.mp3")
    home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
    html = gp.render_artigo(r, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
    (BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")

dur = tts((rec2["titulo"] + ". " + " ".join(rec2["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723", BASE / "audios" / f"{slug2}-v3.mp3")
home[slug2] = {"seconds": round(dur, 2), "src": f"/audios/{slug2}-v3.mp3"}
html = gp.render_artigo(rec2, artigos)
html = html.replace(f"/audios/{slug2}.mp3", f"/audios/{slug2}-v3.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slug2}-v3.mp3" in html
(BASE / "noticias" / f"{slug2}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 16h")
