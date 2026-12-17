#!/usr/bin/env python3
"""Edição 06h 17/12/2026: Bom dia AMESC (Defesa Civil nº 351/2026), PL 345/2026
hospitais (Alesc, item 289) e Vale-Uniforme de Turvo (lei + contrato, item 288)."""
import importlib.util, json, subprocess, re, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 327, len(artigos)
slugs = ["bom-dia-amesc-2026-12-17",
         "alesc-aprova-pl-ze-milton-hospitais-cnd-2027-amesc",
         "turvo-vale-uniforme-2027-cartao-lojas-cidade"]
assert not any(a["slug"] in slugs for a in artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

# Capa Bom dia: kit premium + data BEM GRANDE (ordem 16/12 23:28)
kit = Image.open(BASE / "instagram/capas-referencia/kit-premium/bom-dia-amesc.jpg").convert("RGB")
fundo = kit.resize((1200, 2133)).crop((0, 500, 1200, 1300)).filter(ImageFilter.GaussianBlur(28))
fundo.paste(kit.resize((450, 800)), (375, 0))
d = ImageDraw.Draw(fundo)
f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
fdata = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 92)
d.rounded_rectangle([28, 28, 500, 104], 18, fill=(8, 18, 38))
d.text((52, 44), "PORTAL LIVRESOM", font=f1, fill=(255, 255, 255))
d.rounded_rectangle([28, 600, 1172, 772], 18, fill=(8, 18, 38))
d.text((60, 622), "QUINTA 17/12/2026", font=fdata, fill=(255, 205, 80))
d.text((60, 722), "06:00", font=f1, fill=(255, 255, 255))
destino = BASE / "images/bom-dia-amesc-2026-12-17.webp"
assert not destino.exists()
for q in (82, 76, 70, 64, 58):
    fundo.save(destino, "WEBP", quality=q)
    if destino.stat().st_size <= 120_000: break
print("capa bom-dia", destino.stat().st_size, flush=True)

# Capas foto-realistas geradas, otimizadas <=120KB
raw = {"alesc-aprova-pl-ze-milton-hospitais-cnd-2027-amesc":
       "capas-raw-06h-20261217/media-generation-photo-realistic-news-photograp-0-ba98826b-c23c-4559-a31b-4fee269f3eb2.webp",
       "turvo-vale-uniforme-2027-cartao-lojas-cidade":
       "capas-raw-06h-20261217/media-generation-photo-realistic-news-photograp-0-b9f5ccbe-e0b0-40bc-bed4-d0b40eeab088.webp"}
for slug, rel in raw.items():
    im = Image.open(BASE / rel).convert("RGB").resize((1200, 800))
    out = BASE / f"images/{slug}.webp"; assert not out.exists()
    for q in (80, 74, 68, 62, 56, 50):
        im.save(out, "WEBP", quality=q)
        if out.stat().st_size <= 120_000: break
    print("capa", slug, out.stat().st_size, flush=True)

bom = {"slug": slugs[0],
 "titulo": "Bom dia, AMESC: quinta firme e de sol no litoral, sexta com calor de até 35°C e temporais — quinta-feira, 17/12",
 "subtitulo": "Defesa Civil prevê dia firme em Sombrio e Balneário Gaivota; agenda da casa, manchetes da madrugada e serviço do dia",
 "cidade": "Sombrio", "cidade_key": "sombrio", "cidades_keys": ["sombrio", "gaivota"],
 "categoria": "Serviço", "categoria_key": "servico",
 "data": "2026-12-17", "hora": "06:00",
 "resumo": "Quinta firme e de sol no Litoral Sul, sexta com calor de até 35 graus e temporais isolados; agenda de Sombrio e Balneário Gaivota"[:160],
 "imagem": "bom-dia-amesc-2026-12-17.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Arte do programa Bom dia AMESC — Portal LivreSom", "imagem_tipo": "arte-programa",
 "corpo": [
  "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta quinta-feira, 17 de dezembro de 2026, com prioridade para Sombrio e Balneário Gaivota.",
  "TEMPO: a quinta-feira será de tempo firme no litoral de Sombrio e Balneário Gaivota, com variação de nebulosidade e sem risco para ocorrências, segundo a previsão para os próximos cinco dias número 351 de 2026, elaborada às 5h desta quinta pelo meteorologista Pedro Souza, da Defesa Civil de Santa Catarina. As mínimas ficam em torno de 20 graus no Litoral e as máximas se aproximam dos 30 graus; o modelo da MET Norway para Balneário Gaivota indica céu limpo, entre 17 e 27 graus, sem chuva. Na sexta-feira (18), o dia começa firme, esquenta até 35 graus no Litoral Sul e, da tarde para a noite, uma área de baixa pressão traz temporais isolados com raios, rajadas de vento e eventual granizo, com risco baixo a moderado. Sábado (19) e domingo (20) seguem instáveis, com temporais isolados. Validade desta previsão: de quinta-feira, 17, a segunda-feira, 21 de dezembro, segundo a Defesa Civil.",
  "BR-101 E ESTRADAS: até o fechamento desta edição, às 6h, não havia interdição nem acidente grave novo confirmado no trecho sul da BR-101, entre Criciúma e Passo de Torres. Atenção ao bloqueio total já programado em Laguna nesta quinta à noite, das 21h às 6h de sexta, para quem segue viagem pela rodovia.",
  "AGENDA DE HOJE — SOMBRIO E BALNEÁRIO GAIVOTA: em Sombrio, a Caravana do Natal Encantado passa nesta quinta-feira, às 19h, e o Natal da Rua Coberta tem programação de hoje até domingo (20), com encerramento e show nacional da banda Dazaranha às 22h de domingo, conforme a Prefeitura. Moradores de quatro bairros de Sombrio devem se preparar: o abastecimento de água pode ficar com pressão reduzida entre a noite desta quinta e a manhã de sexta, por melhorias na rede. Em Balneário Gaivota, o combate à dengue segue até sexta-feira (18) na Vila Matias, na Vila Regina e na Lagoa de Fora, e nesta sexta o município inaugura o Serviço de Acolhimento em Família Acolhedora, no Turimar. E o 6º Natal Dunas Encantadas segue na programação de fim de ano da cidade.",
  "MANCHETES DA MADRUGADA: a lei da Mirae-SC destrava recursos federais de água e esgoto para os municípios da AMESC; as inscrições do programa Defesa Civil na Escola 2027 terminam nesta sexta-feira (18); e, no esporte, o handebol feminino de Criciúma disputa nesta quinta, às 19h, a semifinal inédita da Liga Nacional contra o Pinheiros, na Arena Niterói. As matérias completas estão no Portal LivreSom.",
  "HORÓSCOPO: a previsão desta quinta-feira, 17 de dezembro, para os 12 signos está na página do Horóscopo do Portal LivreSom, com trabalho, amor, sorte, cor do dia, número da sorte e bicho do dia.",
  "Por Máikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, da MET Norway e das prefeituras de Sombrio e de Balneário Gaivota. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Defesa Civil de Santa Catarina (previsão 5 dias nº 351/2026, 17/12 05h) e MET Norway",
 "fonte_url": "https://www.defesacivil.sc.gov.br/2026/12/17/previsao-para-os-proximos-5-dias-17-12-3/",
 "destaque": False, "secao": "grid", "ordem": 209,
 "img_alt": "Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de quinta-feira, 17 de dezembro de 2026, às 6h",
 "label": "Serviço · Sombrio · 17/12, 06:00", "data_cat": "", "data_city": ""}

hosp = {"slug": slugs[1],
 "titulo": "Alesc aprova projeto de Zé Milton que prorroga até 2027 a dispensa de certidão negativa para hospitais receberem recursos do Estado",
 "subtitulo": "PL 345/2026 vale para convênios de investimento, custeio e manutenção de hospitais filantrópicos e municipais; texto segue para sanção do governador",
 "cidade": "AMESC", "cidade_key": "regiao",
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-17", "hora": "06:00",
 "resumo": "Alesc aprova PL 345/2026 de Zé Milton: hospitais seguem dispensados da CND estadual para convênios até 31 de dezembro de 2027"[:160],
 "imagem": f"{slugs[1]}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "O Plenário da Assembleia Legislativa de Santa Catarina aprovou, na tarde de terça-feira (15), o Projeto de Lei 345/2026, do deputado José Milton Scheffer, o Zé Milton (PP), de Sombrio, que prorroga até 31 de dezembro de 2027 a dispensa de apresentação da Certidão Negativa de Débitos Estaduais (CND) para hospitais filantrópicos e municipais celebrarem convênios com o Estado. A aprovação foi divulgada pela Assembleia Legislativa.",
  "Na prática, um hospital com pendências financeiras não fica impedido de receber recursos estaduais por falta da certidão. A dispensa vale para convênios destinados a investimentos — como equipamentos e obras, inclusive oriundos de emendas parlamentares —, custeio e manutenção das unidades. As demais exigências legais para a celebração dos convênios continuam valendo, e a medida não perdoa dívidas: ela apenas evita que a falta da CND trave o repasse.",
  "A regra atual, da Lei 18.576, de 2022, venceria em 31 de dezembro de 2026. Sem a prorrogação, hospitais filantrópicos e municipais de todo o estado — incluindo os que atendem a população da AMESC — correriam o risco de ficar sem acesso a convênios estaduais a partir de janeiro. Na comissão que analisou o projeto, o relator, deputado Dr. Vicente Caropreso (União), lembrou que esses hospitais respondem por cerca de 70% dos atendimentos à população catarinense.",
  "Para ter direito à dispensa, a unidade precisa manter pelo menos 20% dos leitos destinados ao Sistema Único de Saúde (SUS) no momento da celebração do convênio. Aprovado no plenário, o texto segue agora para sanção ou veto do governador Jorginho Mello.",
  "Por Máikon Cristian — Portal LivreSom, com informações da Assembleia Legislativa de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Assembleia Legislativa de Santa Catarina (Alesc)",
 "fonte_url": "https://www.alesc.sc.gov.br/agencia/noticia/aprovada-a-prorrogacao-da-dispensa-de-cnd-para-habilitar-convenios-e-em-favor-de-hospitais-filantropicos/",
 "destaque": False, "secao": "grid", "ordem": 208,
 "img_alt": "Fachada de hospital com ambulância na entrada em manhã de sol",
 "label": "Saúde · AMESC · 17/12, 06:00", "data_cat": "", "data_city": ""}

turvo = {"slug": slugs[2],
 "titulo": "Turvo implanta o Vale-Uniforme em 2027: pais compram o uniforme escolar com cartão nas lojas da cidade",
 "subtitulo": "Programa criado por lei municipal terá cartão com créditos e aplicativo de gestão; dinheiro fica no comércio local e a criança prova a peça na loja",
 "cidade": "Turvo", "cidade_key": "turvo",
 "categoria": "Educação", "categoria_key": "educacao",
 "data": "2026-12-17", "hora": "06:00",
 "resumo": "Turvo implanta em 2027 o Vale-Uniforme: cartão com créditos para pais comprarem o uniforme da rede municipal em lojas da cidade"[:160],
 "imagem": f"{slugs[2]}.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Os alunos da rede municipal de ensino de Turvo vão começar o ano letivo de 2027 com uma novidade: o Vale-Uniforme. Em vez de receber o uniforme pronto, as famílias terão um cartão com créditos para comprar as peças em lojas cadastradas no próprio município, podendo provar o tamanho na criança antes de levar.",
  "O programa foi instituído pela Lei Municipal nº 2.693, de 18 de agosto de 2026, publicada no Diário Oficial dos Municípios de Santa Catarina. Para gerir os créditos, a Prefeitura contratou uma solução de software — o aplicativo Rever —, conforme o extrato do Contrato nº 157/2026, também publicado no Diário Oficial, com vigência até novembro de 2027.",
  "Segundo a divulgação do programa, três lojas do município já estão cadastradas para receber o cartão. O prefeito Heriberto Afonso Schmidt (MDB) destaca que, com o modelo, o dinheiro do uniforme fica no comércio local, em vez de ir para fornecedores de fora, e que a criança experimenta a peça na loja, evitando trocas por tamanho errado.",
  "O Portal LivreSom atualizará esta matéria assim que a Prefeitura de Turvo divulgar o valor do crédito por aluno, o número de estudantes atendidos e o cronograma de entrega dos cartões para o início do ano letivo.",
  "Por Máikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina e da Prefeitura de Turvo. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Lei nº 2.693/2026 e Contrato nº 157/2026, Prefeitura de Turvo)",
 "fonte_url": "https://diariomunicipal.sc.gov.br/?r=site/portal&codigoEntidade=281&q=categoria%3ALeis&AtoASolrDocument_page=2",
 "destaque": False, "secao": "grid", "ordem": 207,
 "img_alt": "Mãe ajudando o filho a provar uniforme escolar em loja de roupas",
 "label": "Educação · Turvo · 17/12, 06:00", "data_cat": "", "data_city": ""}

novas = [bom, hosp, turvo]
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
vozes = {slugs[0]: "avocado_v2:vdc_5723_pt_br_2324b424",
         slugs[1]: "avocado_v2:qvd_03311",
         slugs[2]: "avocado_v2:vdc_5723_pt_br_2324b424"}
for art in novas:
    destino_mp3 = BASE / "audios" / f"{art['slug']}.mp3"
    assert not destino_mp3.exists()
    bruto = destino_mp3.with_name(".bruto-" + destino_mp3.name)
    texto = (art["titulo"] + ". " + " ".join(art["corpo"])).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", vozes[art["slug"]]],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", art["slug"], x.stdout.strip()[:200], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino_mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino_mp3)], capture_output=True, text=True).stdout)
    print(destino_mp3.name, destino_mp3.stat().st_size, round(dur, 2), flush=True)
    home[art["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{art['slug']}.mp3"}
    html = gp.render_artigo(art, artigos)
    assert html.count('name="portal:audio"') == 1
    (BASE / "noticias" / f"{art['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 06h 17/12")
