#!/usr/bin/env python3
"""Edição 00h de 16/12/2026: balanços 2026 de Sombrio pendentes da coleta
(itens 25 Meio Ambiente, 26 Casa da Cultura, 238 Agricultura — fontes
conferidas nas matérias diretas do Portal Litoral Sul, republicadas pela
Prefeitura de Sombrio em 15/12) + tempo de quarta-feira 16 (item 239,
Epagri/Ciram via Governo de SC) + horóscopo de 16/12 renovado.
Varredura dos 17 municípios sem fato urgente novo nesta hora.
Capas foto-realistas inéditas conferidas visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 276, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-0000" / raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

def rec(slug, titulo, sub, cidade, ckey, cat, catkey, img, alt, fonte, furl, ordem, corpo, cidades=None):
    r = {"slug": slug, "titulo": titulo, "subtitulo": sub, "resumo": sub[:160],
         "cidade": cidade, "cidade_key": ckey, "categoria": cat, "categoria_key": catkey,
         "data": "2026-12-16", "hora": "00:00", "imagem": img, "img_w": 1200, "img_h": 800,
         "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
         "fonte_nome": fonte, "fonte_url": furl, "destaque": False, "secao": "grid",
         "ordem": ordem, "img_alt": alt, "cidades_keys": cidades or [ckey],
         "label": f"{cat} · {cidade} · 16/12, 00:00", "data_cat": "", "data_city": "",
         "corpo": corpo}
    return r

tempo = rec(
 "tempo-quarta-16-sol-entre-nuvens-chuva-isolada-litoral-sombrio-gaivota",
 "Quarta-feira (16) terá sol entre nuvens em Sombrio e Balneário Gaivota, com chance de chuva isolada no Litoral",
 "Previsão da Epagri/Ciram indica tempo mais firme em boa parte de Santa Catarina, máximas de 25°C a 27°C e vento sudoeste fraco a moderado; validade para esta quarta-feira, 16/12/2026",
 "Sombrio", "sombrio", "Clima", "clima",
 capa("media-generation-foto-jornal-stica-foto-realist-0-15d79516-67b6-4f3c-bbf9-a08b430476ba.webp",
      "tempo-quarta-16-sol-entre-nuvens-praia-litoral-sul-20261216.webp"),
 "Praia do litoral sul catarinense em manhã de sol entre nuvens, com mar calmo e pessoas caminhando na areia",
 "Governo de Santa Catarina / Epagri-Ciram (meteorologista Marcelo Martins)",
 "https://noticias.sc.gov.br/previsao-do-tempo-para-quarta-feira-16-12-2026/", 158,
 ["A quarta-feira (16) deve ser de tempo mais firme em Sombrio, Balneário Gaivota e em boa parte de Santa Catarina, com sol entre nuvens. É o que indica a previsão da Epagri/Ciram divulgada pelo Governo do Estado, com o meteorologista Marcelo Martins. Validade desta previsão: quarta-feira, 16/12/2026.",
  "Mesmo com a melhora, ainda há condições de chuva isolada no Litoral — faixa onde ficam Sombrio e Balneário Gaivota — e no norte do estado, por causa da circulação marítima. Ou seja: o sol aparece, mas uma pancada rápida e isolada não está descartada ao longo do dia.",
  "As temperaturas ficam elevadas, com máximas de 25°C a 27°C na maior parte do estado. O vento sopra de sudoeste, fraco a moderado, sob a atuação de um sistema de alta pressão sobre o Sul do país.",
  "Para quem vai à praia ou trabalha na rua, a orientação é acompanhar as atualizações dos órgãos oficiais ao longo do dia, porque a chuva isolada do Litoral pode mudar de ponto em poucas horas.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Governo de Santa Catarina e da Epagri/Ciram. Narração: repórter do Portal LivreSom."],
 cidades=["sombrio", "gaivota"])

agri = rec(
 "agricultura-sombrio-5160-horas-maquinas-2026-balanco",
 "Agricultura de Sombrio soma 5.160 horas de serviços com máquinas agrícolas em 2026",
 "Tratores atenderam 528 propriedades, retroescavadeira 367 e escavadeira 349; atendimento veterinário chegou a 425 propriedades e inseminação artificial a 257, no balanço da secretaria",
 "Sombrio", "sombrio", "Cidades", "cidades",
 capa("media-generation-foto-jornal-stica-foto-realist-0-e9612e1a-6764-498f-a8be-ab79a5e47824.webp",
      "agricultura-sombrio-trator-lavoura-balanco-2026-20261216.webp"),
 "Trator agrícola trabalhando em lavoura verde no interior de Sombrio, sob céu azul com nuvens",
 "Portal Litoral Sul, com a Secretaria Municipal de Agricultura e Meio Ambiente de Sombrio",
 "https://portallitoralsul.com.br/noticia/59937/agricultura-de-sombrio-soma-mais-5-mil-horas-servicos-com-maquinas-agricolas", 157,
 ["O fortalecimento da produção rural esteve entre as prioridades da Secretaria Municipal de Agricultura e Meio Ambiente de Sombrio em 2026. Ao longo do ano, foram contabilizadas 5.160 horas de serviços com máquinas e implementos agrícolas, auxiliando os produtores no desenvolvimento das atividades em suas propriedades.",
  "Os serviços com tratores, incluindo a utilização de grades, arados e ensiladeiras, somaram duas mil horas, atendendo 528 propriedades. Os trabalhos com retroescavadeira contemplaram 367 propriedades, totalizando 1.600 horas, enquanto os serviços com escavadeira atenderam 349 propriedades, com 1.560 horas de trabalho.",
  "Na área de saúde animal, o serviço de atendimento médico-veterinário contemplou 425 propriedades rurais, com atendimentos de urgência e eletivos, castrações, auxílio em partos e visitas de orientação aos produtores.",
  "O programa de inseminação artificial beneficiou 257 propriedades, com a disponibilização de sêmen pela Prefeitura para o melhoramento genético do rebanho bovino. O Serviço de Inspeção Municipal (SIM) contabilizou seis propriedades cadastradas e fiscalizadas, atuando no controle das condições sanitárias da produção de alimentos de origem animal.",
  "Para o secretário municipal de Agricultura e Meio Ambiente, Gian Daboit, o apoio ao produtor rural é fundamental para o desenvolvimento econômico do município. Segundo ele, os serviços contribuem para a redução dos custos de produção e para a manutenção das atividades no campo, reconhecendo a importância da agricultura para a economia de Sombrio.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Portal Litoral Sul e da Secretaria de Agricultura de Sombrio. Narração: repórter do Portal LivreSom."])

meio = rec(
 "meio-ambiente-sombrio-mil-castracoes-gratuitas-2026-balanco",
 "Meio Ambiente de Sombrio realiza mais de mil castrações gratuitas em 2026",
 "Balanço do ano inclui o programa Meio Ambiente no Seu Bairro em Januária, São Pedro e Boa Esperança, o Pet Levado a Sério nas escolas e cinco Pontos de Entrega Voluntária do Penso, Logo Destino",
 "Sombrio", "sombrio", "Cidades", "cidades",
 capa("media-generation-foto-jornal-stica-foto-realist-0-903a76fc-bb2e-4f8b-9dd6-ea1d327b407d.webp",
      "meio-ambiente-sombrio-castracao-veterinaria-2026-20261216.webp"),
 "Veterinária examinando cachorro em clínica municipal de atendimento animal gratuito",
 "Portal Litoral Sul, com a Diretoria Municipal de Meio Ambiente de Sombrio",
 "https://portallitoralsul.com.br/noticia/59883/balanco-2026-meio-ambiente-de-sombrio-realiza-mais-mil-castracoes-gratuitas-e-amplia-acoes", 156,
 ["A Diretoria Municipal de Meio Ambiente de Sombrio realizou, ao longo de 2026, uma série de ações voltadas à proteção animal, à preservação ambiental e à aproximação dos serviços públicos com as comunidades. Entre os principais resultados do ano está a realização de mais de mil castrações gratuitas de cães e gatos, contribuindo para o controle populacional e a prevenção do abandono de animais.",
  "Com o programa Meio Ambiente no Seu Bairro, as comunidades de Januária, São Pedro e Boa Esperança receberam serviços de castração, coleta de resíduos especiais, atividades de educação ambiental, orientações e distribuição gratuita de mudas.",
  "A conscientização sobre a causa animal também chegou às escolas municipais por meio do programa Pet Levado a Sério, com atividades educativas sobre guarda responsável, prevenção de maus-tratos e cuidados com os animais.",
  "Outra frente de atuação foi a ampliação do programa Penso, Logo Destino, com cinco Pontos de Entrega Voluntária (PEVs) destinados ao recolhimento de pilhas, baterias, lâmpadas e resíduos eletroeletrônicos, facilitando o descarte adequado desses materiais pela população.",
  "O departamento também atuou no acompanhamento do licenciamento ambiental de importantes obras públicas municipais, entre elas a abertura da Avenida Luiz Carlos Coelho, as obras da Praça da Matriz Santo Antônio de Pádua e a abertura e pavimentação de vias públicas.",
  "Segundo a diretora municipal de Meio Ambiente, Tayná Teixeira, o trabalho buscou aproximar o Meio Ambiente da realidade das comunidades, oferecendo serviços, orientações e oportunidades de participação, com a educação como base da responsabilidade ambiental.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Portal Litoral Sul e da Diretoria de Meio Ambiente de Sombrio. Narração: repórter do Portal LivreSom."])

cultura = rec(
 "casa-da-cultura-sombrio-850-alunos-21-oficinas-2026-balanco",
 "Casa da Cultura de Sombrio atende mais de 850 alunos em 21 oficinas em 2026",
 "Artesanato, ballet, canto e instrumentos estão entre as oficinas; Grupo Açor Sul Catarinense, Som, Voz e Harmonia e Cia Liberty de Dança levaram Sombrio a festivais em SC e no RS",
 "Sombrio", "sombrio", "Cultura", "cultura",
 capa("media-generation-foto-jornal-stica-foto-realist-0-6c72a9e2-a722-47ff-8a0b-4a5689245491.webp",
      "casa-da-cultura-sombrio-aula-violao-alunos-2026-20261216.webp"),
 "Crianças e jovens em aula de violão em casa de cultura, com instrumentos na parede",
 "Portal Litoral Sul, com a Gerência Municipal de Cultura de Sombrio",
 "https://portallitoralsul.com.br/noticia/59926/balanco-2026-casa-da-cultura-de-sombrio-atende-centenas-alunos-em-21-oficinas-e", 155,
 ["A formação artística e o acesso à cultura estiveram entre as principais frentes de atuação da Gerência Municipal de Cultura de Sombrio em 2026. Com atendimento de mais de 850 crianças, jovens e adultos, a Casa da Cultura disponibiliza 21 oficinas, realizadas de forma individual ou coletiva, contemplando diferentes linguagens artísticas.",
  "Entre as atividades oferecidas estão artesanato, yoga, ballet, jazz, ritmos, aeróbica, canto e aulas de instrumentos musicais, como violão, teclado, violino, bateria, percussão, guitarra e baixo.",
  "A Casa da Cultura também mantém projetos que possibilitam aos alunos vivenciar experiências artísticas coletivas e participar de apresentações dentro e fora do município. Um deles é o Grupo Açor Sul Catarinense, reconhecido como Ponto de Cultura desde 2003, com 32 integrantes que representam Sombrio difundindo as tradições açorianas pela música e pela dança. Já o projeto Som, Voz e Harmonia Teen e Kids reúne cerca de 50 alunos, com idades entre 7 e 17 anos.",
  "O projeto instrumental Trilha do Tempo, desenvolvido há três anos, conta com seis alunos e dois professores. A Cia Liberty de Dança atende jovens de 13 a 25 anos e representa o município em festivais de Santa Catarina e do Rio Grande do Sul, tendo participado por diversos anos do Festival Internacional de Dança de Joinville. Em 2026, a companhia voltou a se apresentar em diferentes palcos do festival.",
  "A integração entre cultura e terceira idade também faz parte das atividades, com coral, dança, yoga e Boi de Mamão junto aos integrantes do Centro de Integração da Terceira Idade (CITI). Grupo Açor e CITI participaram da Festa da Cultura Açoriana de Santa Catarina, em Itapema, onde a mestra artesã sombriense Dona Pedrinha recebeu o Troféu Açorianidade.",
  "Em agosto, a 10ª Feira Tear da Leitura, realizada na Casa da Cultura, recebeu cerca de dois mil visitantes. Outro destaque foi a apresentação da Camerata di Venezia, no Sombrio Tênis Clube, em comemoração aos 72 anos de emancipação político-administrativa do município.",
  "Segundo a gerente municipal de Cultura, Rosângela Garcia, a Casa da Cultura é um espaço de aprendizado, convivência e valorização da identidade de Sombrio, atendendo diferentes gerações e acompanhando o desenvolvimento de crianças e jovens.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Portal Litoral Sul e da Gerência de Cultura de Sombrio. Narração: repórter do Portal LivreSom."])

novas = [tempo, agri, meio, cultura]
slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    if destino.exists():
        print(destino.name, "ja existe", flush=True)
    else:
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", voz],
                           input=texto, capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", destino.name, x.stdout.strip()[:200], flush=True)
        if voz == "avocado_v2:myrtle":
            assert "myrtle" in x.stdout, ("voz horoscopo divergente", x.stdout[:300])
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    return dur

vozes = {tempo["slug"]: "avocado_v2:vdc_5723",          # Clima: Solemn Pillar
         agri["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424",
         meio["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424",
         cultura["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424"}
for n in novas:
    dur = tts((n["titulo"] + ". " + " ".join(n["corpo"])).replace("Maikon", "Máikon"),
              vozes[n["slug"]], BASE / "audios" / f"{n['slug']}.mp3")
    home[n["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{n['slug']}.mp3"}
    html = gp.render_artigo(n, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{n['slug']}.mp3" in html
    (BASE / "noticias" / f"{n['slug']}.html").write_text(html, encoding="utf-8")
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

# Horóscopo de quarta-feira, 16/12/2026 (horoscopo.json já buscado da fonte)
subprocess.run(["python3", "scripts/gerar-horoscopo-html.py", "--json", "horoscopo.json",
                "--index", "horoscopo.html"], cwd=BASE, check=True)
pagina = (BASE / "horoscopo.html").read_text(encoding="utf-8")
assert "16/12/2026" in pagina, "horoscopo sem data de 16/12"
dados = json.loads((BASE / "horoscopo.json").read_text(encoding="utf-8"))
assert len(dados["signos"]) == 12
pasta = BASE / "audios/horoscopo/2026-12-16"; pasta.mkdir(parents=True, exist_ok=True)
signs = {}
for s in dados["signos"]:
    partes = [f"Horóscopo do Portal LivreSom para quarta-feira, 16 de dezembro de 2026. {s['nome']}, de {s['datas']}."]
    for t in s["topicos"]:
        partes.append(f"{t['rotulo']}: {t['texto']}")
    partes.append(f"Cor do dia: {s['cor']}. Número da sorte: {s['numero_sorte']}. Bicho do dia: {s['bicho']}.")
    partes.append("Narração: taróloga do Portal LivreSom.")
    d = tts(" ".join(partes), "avocado_v2:myrtle", pasta / f"{s['slug']}.mp3")
    signs[s["slug"]] = {"src": f"/audios/horoscopo/2026-12-16/{s['slug']}.mp3", "seconds": round(d)}
(BASE / "horoscopo-audio.json").write_text(
    json.dumps({"edition": "2026-12-16", "signs": signs}, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
print("OK edicao 00h + horoscopo 16/12")
