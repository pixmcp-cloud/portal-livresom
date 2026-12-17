#!/usr/bin/env python3
"""Edição 15h 17/12/2026: Meleiro (pavimentação Boa Vista), Turvo
(transporte escolar) + atualização Night Run na matéria original do
Natal Encantado de Jacinto Machado. Fontes oficiais citadas em texto,
sem link de saída."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 345, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-15h-20261217"
CAPAS = {
 "turvo-transporte-escolar-1100-estudantes-dia-motoristas":
   "media-generation-photo-realistic-news-photograp-0-b950587d-d927-4aff-8e2b-1cae73a35f14.webp",
 "meleiro-pavimentacao-boa-vista-mel-255-mel-469-ponte-turvo":
   "media-generation-photo-realistic-news-photograp-0-eb737cd3-c8d1-4a15-82c5-ca1ed625ed43.webp",
}
def base(slug, titulo, subtitulo, cidade, ckey, categoria, catkey, resumo, corpo, fonte, fonte_url, ordem, alt):
    return {"slug": slug, "data": "2026-12-17", "hora": "15:00",
     "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
     "titulo": titulo, "subtitulo": subtitulo, "cidade": cidade, "cidade_key": ckey,
     "cidades_keys": [ckey], "categoria": categoria, "categoria_key": catkey,
     "resumo": resumo[:160], "corpo": corpo, "fonte_nome": fonte,
     "fonte_url": fonte_url, "ordem": ordem, "img_alt": alt,
     "label": f"{categoria} · {cidade} · 17/12, 15:00"}

novas = [
 base("meleiro-pavimentacao-boa-vista-mel-255-mel-469-ponte-turvo",
  "Meleiro pavimenta mais de 1 km de vias na Boa Vista, em direção à ponte da divisa com Turvo",
  "São 910,52 metros na MEL-255, a Coronel João Fernandes de Souza, e 120 metros na MEL-469, ao lado da igreja da comunidade",
  "Meleiro", "meleiro", "Cidades", "cidades",
  "Meleiro pavimenta mais de 1 km na Boa Vista: 910,52 m na MEL-255 rumo à ponte da divisa com Turvo e 120 m na MEL-469, ao lado da igreja",
  ["A Prefeitura de Meleiro está pavimentando mais de um quilômetro de vias na comunidade de Boa Vista, na zona rural do município. A principal frente é a estrada MEL-255, a Coronel João Fernandes de Souza, com 910,52 metros de pavimentação em direção à ponte na divisa com Turvo.",
   "A segunda via é a MEL-469, a Otávio Fernandes de Souza, com 120 metros ao lado da igreja da comunidade. Somados, os dois trechos passam de um quilômetro de asfalto novo para quem mora e circula pela Boa Vista.",
   "Os contratos da obra foram publicados no Diário Oficial dos Municípios de Santa Catarina no início de dezembro, incluindo o fornecimento de agregados para a pavimentação das duas estradas e a placa de obra com a sinalização horizontal e vertical dos trechos.",
   "Para o morador, a pavimentação melhora o acesso à ponte da divisa com Turvo e o deslocamento diário da comunidade, principalmente em dias de chuva, quando a estrada de chão dificulta a passagem de veículos, do transporte escolar e da produção rural.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Meleiro e do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
  "Prefeitura de Meleiro", "https://www.instagram.com/reel/DhDcLEWhBAa/", 226,
  "Máquina pavimentadora e rolo compressor aplicando asfalto novo em estrada rural, com igreja e ponte ao fundo"),
 base("turvo-transporte-escolar-1100-estudantes-dia-motoristas",
  "Transporte escolar de Turvo leva cerca de 1,1 mil estudantes por dia; prefeito reúne motoristas em avaliação do ano",
  "Frota própria tem 8 ônibus, 3 micro-ônibus e 7 vans, com cinco motoristas mulheres; outros 6 ônibus terceirizados completam o serviço",
  "Turvo", "turvo", "Educação", "educacao",
  "Transporte escolar de Turvo atende cerca de 1,1 mil estudantes por dia; prefeito reuniu motoristas para avaliar o ano e valorizar a equipe",
  ["O transporte escolar de Turvo leva cerca de 1,1 mil estudantes por dia às escolas do município. Os números foram apresentados pela Prefeitura nesta quinta-feira (17), depois da reunião do prefeito Heriberto Afonso Schmidt com os motoristas do serviço, na segunda-feira (14), para avaliar o ano e valorizar a equipe.",
   "Segundo a Prefeitura, a frota própria do município tem 8 ônibus, 3 micro-ônibus e 7 vans, que rodam cerca de 100 quilômetros por dia por veículo e atendem aproximadamente 700 alunos. Outros 6 ônibus terceirizados completam o serviço, com cerca de 400 estudantes.",
   "Na reunião, que contou com o vice-prefeito Laerte Casagrande e a secretária municipal de Educação, Liandra Piazza Dal Pont, o prefeito destacou o trabalho dos motoristas e, em especial, das cinco mulheres que dirigem os veículos da frota escolar de Turvo.",
   "É o transporte escolar que garante, todos os dias, a chegada dos alunos das comunidades do interior às salas de aula — um serviço que depende diretamente da dedicação de quem está ao volante nas estradas do município.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Turvo. Narração: repórter do Portal LivreSom."],
  "Prefeitura de Turvo", "https://www.instagram.com/p/DhDIAu_nrHs/", 225,
  "Ônibus escolares amarelos e vans alinhados em frente a escola de cidade do interior, com motoristas e estudantes"),
]
slugs = [a["slug"] for a in artigos]
for art in novas:
    assert art["slug"] not in slugs
    out = BASE / f"images/{art['slug']}.webp"
    if not out.exists():
        im = Image.open(RAW / CAPAS[art["slug"]]).convert("RGB").resize((1200, 800))
        for q in (80, 74, 68, 62, 56, 50):
            im.save(out, "WEBP", quality=q)
            if out.stat().st_size <= 120_000: break
    print("capa", art["slug"], out.stat().st_size, flush=True)

# Atualização Night Run na matéria original (anti-duplicidade)
jac = next(a for a in artigos if a["slug"] == "natal-encantado-jacinto-machado-abertura-sabado-12")
bloco = ("Atualização — 17/12/2026 hr15:00: o 7º Natal Encantado segue neste sábado (19) "
 "com a 1ª Night Run Encantada, a corrida noturna da programação, com percursos de 5 e 10 quilômetros "
 "e categoria kids, organizada pela LMD Eventos Esportivos com a Prefeitura de Jacinto Machado; "
 "as inscrições online já estão encerradas. Na noite de quarta-feira (16), a praça Capitão Jorge Tramontin "
 "recebeu música e dança com a Fanfarra Municipal, o Coral Municipal e as turmas baby e juvenil do Grupo "
 "Municipal de Dança, do coreógrafo Renan Bitencourt, segundo a Prefeitura. Validade deste serviço: "
 "sábado, 19 de dezembro de 2026, à noite, no Centro de Jacinto Machado.")
if not any(p.startswith("Atualização — 17/12/2026 hr15:00") for p in jac["corpo"]):
    jac["corpo"] = [bloco] + jac["corpo"]
jac["audio"] = "natal-encantado-jacinto-machado-abertura-sabado-12-v2.mp3"

artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
def gerar_audio(a, audio_nome, texto):
    destino = BASE / "audios" / audio_nome
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                            "--language", "pt_BR", "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                           input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", audio_nome, x.stdout.strip()[:200], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
    print(audio_nome, destino.stat().st_size, round(dur, 2), flush=True)
    home[a["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{audio_nome}"}
    html = gp.render_artigo(a, artigos)
    assert html.count('name="portal:audio"') == 1 and audio_nome in html
    (BASE / "noticias" / f"{a['slug']}.html").write_text(html, encoding="utf-8")

for a in novas:
    gerar_audio(a, f"{a['slug']}.mp3",
                a["titulo"] + ". " + " ".join(p for p in a["corpo"] if not p.startswith("⏳")))
gerar_audio(jac, jac["audio"],
            jac["titulo"] + ". " + bloco + " " + " ".join(jac["corpo"][1:]) +
            " Por Máikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|colunistas|maikon)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 15h 17/12")
