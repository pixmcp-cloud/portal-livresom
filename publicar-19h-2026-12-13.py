#!/usr/bin/env python3
"""Edição 19h 13/12/2026: (1) Balneário Gaivota/Saúde — enfermeiras em curso APS
em Florianópolis (Prefeitura, item 163 da coleta); (2) Clima — tendência Epagri/Ciram
18–27/12, temporais 20–22 e 24–25 (item 165). Item 164 (Criciúma) segurado pela
meta 50/10/40. Vozes: Saúde Peculiar Root; Clima Solemn Pillar."""
import importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
for a in artigos: a["destaque"] = False
alpha["destaque"] = True; alpha["ordem"] = 99
by = {a["slug"]: a for a in artigos}

slug1 = "enfermeiras-balneario-gaivota-curso-manejo-clinico-aps-florianopolis"
titulo1 = ("Enfermeiras de Balneário Gaivota participam de curso de aperfeiçoamento "
           "em manejo clínico na Atenção Primária, em Florianópolis")
sub1 = ("Aline Barrim, Daiane Daboit e Lara Just representaram o município de 9 a 12 "
        "de dezembro, com foco em hipertensão, diabetes e ciclo gravídico-puerperal")
rec1 = {"slug": slug1, "titulo": titulo1, "subtitulo": sub1,
 "cidade": "Balneário Gaivota", "cidade_key": "gaivota",
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-13", "hora": "19:00", "resumo": sub1[:160],
 "imagem": "enfermeiras-gaivota-curso-aps-florianopolis.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Três enfermeiras de Balneário Gaivota representaram o município, de 9 a 12 de dezembro, em Florianópolis, no curso de Aperfeiçoamento no Manejo Clínico na Atenção Primária à Saúde (APS). Aline Barrim, Daiane Daboit e Lara Just participaram da formação, divulgada pela Prefeitura de Balneário Gaivota.",
  "Durante os quatro dias, as profissionais aprofundaram conhecimentos essenciais para o atendimento nas unidades de saúde do município, com ênfase em três frentes: hipertensão, diabetes e o ciclo gravídico-puerperal, que acompanha a mulher durante a gestação e o pós-parto.",
  "Segundo a prefeitura, a formação fortalece o cuidado, aprimora a prática das equipes e reafirma o compromisso do município com uma assistência qualificada, humanizada e baseada em evidências. A Atenção Primária é a porta de entrada do SUS e responde pelo acompanhamento contínuo das famílias, do pré-natal ao controle das doenças crônicas.",
  "A administração municipal destacou que segue avançando para oferecer cada vez mais saúde e acolhimento à comunidade de Balneário Gaivota, e que a qualificação permanente das equipes faz parte desse esforço.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Prefeitura de Balneário Gaivota",
 "fonte_url": "https://balneariogaivota.sc.gov.br/m/noticias/1559-aperfeicoamento-em-manejo-clinico-na-aps/",
 "destaque": False, "secao": "grid", "ordem": 93,
 "img_alt": "Enfermeiras de jaleco branco estudando com cadernos e notebook em sala de aula de curso de saúde, imagem ilustrativa",
 "cidades_keys": ["gaivota"], "label": "Saúde · Balneário Gaivota · 13/12, 19:00",
 "data_cat": "", "data_city": ""}

slug2 = "epagri-ciram-tendencia-natal-temporais-20-22-24-25-dezembro-sc"
titulo2 = ("Tendência para o Natal: Epagri/Ciram prevê temporais isolados nos dias "
           "20 a 22 e novamente na véspera e no Natal em Santa Catarina")
sub2 = ("Tendência de 10 dias, válida de 18 a 27 de dezembro: dia 18 firme, instabilidade "
        "a partir do dia 19 e duas frentes frias na semana do Natal, incluindo o Litoral Sul")
rec2 = {"slug": slug2, "titulo": titulo2, "subtitulo": sub2,
 "cidade": "Sul de SC", "cidade_key": "sombrio",
 "categoria": "Clima", "categoria_key": "clima",
 "data": "2026-12-13", "hora": "19:00", "resumo": sub2[:160],
 "imagem": "tendencia-natal-temporais-litoral-sul-sc.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade desta previsão: tendência de 18 a 27 de dezembro de 2026 (Epagri/Ciram, publicada em 12/12). Tendência muda — confira a atualização mais recente antes de programar viagem ou evento.",
  "Quem pretende passar a semana do Natal no litoral sul de Santa Catarina deve ficar de olho no céu. Na tendência de 10 dias da Epagri/Ciram, válida de 18 a 27 de dezembro e assinada pela meteorologista Marilene de Lima, duas frentes frias devem provocar temporais isolados justamente nos dias de maior movimento: de 20 a 22 de dezembro e novamente na véspera e no dia de Natal, 24 e 25.",
  "O começo do período é de tempo firme: no dia 18, sol e sem indicativo de chuva significativa no estado. A partir do dia 19, o tempo fica instável, com pancadas de chuva. Nos dias 20, 21 e 22, e outra vez em 24 e 25, a passagem das frentes frias pelo Sul do Brasil provoca temporais isolados, chuva melhor distribuída e totais elevados em Santa Catarina, incluindo a região da AMESC.",
  "Depois do Natal, nos dias 26 e 27, voltam os períodos de sol e calor, com pancadas de chuva rápidas e isoladas entre a tarde e a noite. As temperaturas seguem elevadas em todo o período, com dias mais quentes especialmente no Extremo Oeste, no Litoral e no Vale do Itajaí, mas sem indicativo de calor extremo até o momento, segundo a Epagri/Ciram.",
  "A recomendação é acompanhar as atualizações diárias da previsão e os avisos da Defesa Civil antes de pegar a estrada ou programar atividades ao ar livre na semana do Natal. O Portal LivreSom segue monitorando o tempo para Sombrio, Balneário Gaivota e toda a AMESC.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Epagri/Ciram. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Epagri/Ciram",
 "fonte_url": "https://ciram.epagri.sc.gov.br/index.php/2026/12/12/tendencia-10-dias/",
 "destaque": False, "secao": "grid", "ordem": 92,
 "img_alt": "Céu de temporal com nuvens escuras e chuva sobre praia do litoral sul catarinense, guarda-sóis fechados, imagem ilustrativa",
 "cidades_keys": ["sombrio", "gaivota", "ararangua", "arroio-do-silva", "criciuma", "ermo",
  "jacinto-machado", "maracaja", "meleiro", "morro-grande", "passo-de-torres", "praia-grande",
  "santa-rosa-do-sul", "sao-joao-do-sul", "timbe-do-sul", "torres", "turvo"],
 "label": "Clima · Sul de SC · 13/12, 19:00", "data_cat": "", "data_city": ""}

assert slug1 not in by and slug2 not in by
artigos = [alpha, rec1, rec2] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos))
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def narrar(rec_, voz, trocas):
    slug_ = rec_["slug"]
    texto = (rec_["titulo"] + ". " + " ".join(rec_["corpo"])).replace("Maikon", "Máikon")
    for k, v in trocas: texto = texto.replace(k, v)
    bruto = BASE / "audios" / f".bruto-{slug_}.mp3"
    destino = BASE / "audios" / f"{slug_}.mp3"
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=600)
    print("TTS", slug_, x.returncode, x.stderr[:200], flush=True)
    assert x.returncode == 0 and bruto.exists()
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    print(y.stdout.strip(), y.stderr[:200], flush=True); assert y.returncode == 0
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    home[slug_] = {"seconds": round(dur, 2), "src": f"/audios/{slug_}.mp3"}
    html = gp.render_artigo(rec_, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{slug_}.mp3" in html
    (BASE / "noticias" / f"{slug_}.html").write_text(html, encoding="utf-8")
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)

narrar(rec1, "avocado_v2:qvd_03311", [("(APS)", ""), ("SUS", "Sistema Único de Saúde")])
narrar(rec2, "avocado_v2:vdc_5723", [("⏳ ", ""), ("Epagri/Ciram", "Epagri Ciram")])

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("CONCLUIDO")
