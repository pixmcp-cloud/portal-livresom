#!/usr/bin/env python3
"""Edição 09h de 16/12/2026: varredura dos 17 municípios (Sombrio e
Balneário Gaivota primeiro) sem fato novo local além do já publicado;
Mesa Diretora de Criciúma segue sem resultado em fonte textual,
Alalunga V sem balanço novo, BR-101 sem interdição nova no trecho sul.
Publica o item 221 da coleta, conferido na fonte direta: rede
municipal de Criciúma recebe pela segunda vez o Selo Petronilha do MEC.
Capa foto-realista inédita conferida visualmente."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 288, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-0900-20261216" / raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

slug = "criciuma-rede-municipal-selo-petronilha-mec-segunda-vez-educacao-antirracista"
img = capa("media-generation-foto-jornal-stica-foto-realist-0-52d56aca-023a-44d4-8e5e-95dad7e5b544.webp",
           "sala-aula-leitura-cultura-afro-indigena-criancas-20261216.webp")
titulo = "Rede municipal de Criciúma recebe pela segunda vez o Selo Petronilha do MEC"
sub = ("Certificação reconhece o trabalho de educação para as relações étnico-raciais nas escolas "
       "municipais e a implementação das leis que tratam da história e da cultura afro-brasileira e indígena")
corpo = [
 "A Rede Municipal de Ensino de Criciúma foi certificada pela segunda vez com o Selo Petronilha Beatriz Gonçalves e Silva, do Ministério da Educação. O reconhecimento, concedido por meio da Secretaria Nacional de Educação Continuada, Alfabetização de Jovens e Adultos, Diversidade e Inclusão, a Secadi, premia o compromisso do município com a Educação para as Relações Étnico-Raciais e com a implementação das Leis nº 10.639, de 2003, e nº 11.645, de 2008.",
 "O selo faz parte da Política Nacional de Equidade, Educação para as Relações Étnico-Raciais e Educação Escolar Quilombola e reconhece redes que avançam na construção de políticas públicas estruturadas, com planejamento, formação, monitoramento e ações voltadas à redução das desigualdades raciais na aprendizagem. Para a certificação, Criciúma atendeu a critérios como a redução das desigualdades educacionais raciais, prevista na Condicionalidade III do VAAR/FUNDEB, e pontuação superior a 50 pontos no Índice Geral de Educação para as Relações Étnico-Raciais do Diagnóstico Equidade 2026.",
 "Para o prefeito Vagner Espindola, o reconhecimento reafirma a continuidade de um trabalho que compreende a equidade racial como compromisso permanente da política educacional, resultado de planejamento de longo prazo e da atuação conjunta de equipes pedagógicas, professores, gestores, estudantes e comunidade. A secretária municipal de Educação, Cristiane Maccari Uliana Zappelini, destacou que o selo afirma uma educação comprometida com a democracia e com o enfrentamento ao racismo, garantindo que crianças, adolescentes, jovens e adultos tenham suas identidades, histórias e culturas representadas nos processos educativos.",
 "Em Criciúma, o trabalho é desenvolvido pelo Programa Municipal de Educação para a Diversidade Étnico-Racial, o PMEDER, vinculado à Secretaria Municipal de Educação, em articulação com a Coordenadoria da Igualdade Racial, a COPIRC. Entre as iniciativas estão o Aquilombar Pedagógico, encontros formativos, o fortalecimento das práticas pedagógicas nas diferentes etapas e componentes curriculares e ações de prevenção e enfrentamento ao racismo. Segundo a coordenadora do programa, Andreza Fidelis, o objetivo é garantir que a Educação para as Relações Étnico-Raciais esteja presente no cotidiano das escolas, no planejamento pedagógico, nos currículos e nas relações de aprendizagem.",
 "Por Maikon Cristian — Portal LivreSom, com informações do Sou Catarina. Narração: repórter do Portal LivreSom."]
nova = {"slug": slug, "titulo": titulo, "subtitulo": sub, "resumo": sub[:160],
        "cidade": "Criciúma", "cidade_key": "criciuma", "categoria": "Educação",
        "categoria_key": "educacao", "data": "2026-12-16", "hora": "09:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": "Sou Catarina (15/12/2026)",
        "fonte_url": "https://www.soucatarina.com.br/noticias/selo-petronilha-criciuma-conquista-reconhecimento-pela-promocao-da-equidade-racial-e-educacao-antirracista-em-escolas-municipais",
        "destaque": False, "secao": "grid", "ordem": 167,
        "img_alt": "Professora lendo livro de histórias para crianças sentadas em roda em sala de aula, com livros de cultura afro-brasileira e indígena sobre a mesa",
        "cidades_keys": ["criciuma"],
        "label": "Educação · Criciúma · 16/12, 09:00", "data_cat": "", "data_city": "",
        "corpo": corpo}

assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (titulo + ". " + " ".join(corpo)).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", slug, x.stdout.strip()[:300], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
html = gp.render_artigo(nova, artigos)
assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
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
print("OK edicao 09h")
