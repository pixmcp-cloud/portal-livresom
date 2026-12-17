#!/usr/bin/env python3
"""Edição 17h 17/12/2026: Kekinha 1º vice-presidente da AMESC, crocheteiras
da Gaivota fazem guirlandas para a Prefeitura e Arroio do Silva anuncia
recurso de mais de R$ 140 mil para a saúde. Itens 320-322 da coleta das
16:21, fontes citadas em texto, sem link de saída."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 348, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True
RAW = BASE / "capas-raw-17h-20261217"
NOVAS = [
 {"slug": "kekinha-balneario-gaivota-eleito-1-vice-presidente-amesc-unanimidade",
  "raw": "kekinha-amesc/media-generation-photo-realistic-news-photograp-0-4b800f3d-555d-4012-a369-16afd335d5ca.webp",
  "voz": "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k", "ordem": 230,
  "titulo": "Kekinha, de Balneário Gaivota, é eleito por unanimidade 1º vice-presidente da AMESC",
  "subtitulo": "Prefeito Everaldo dos Santos anunciou a eleição nesta quinta-feira (17); prefeito de Ermo seguirá o rodízio na presidência da associação, segundo Jarbas Vieira",
  "cidade": "Balneário Gaivota", "cidade_key": "balneario-gaivota",
  "cidades_keys": ["gaivota", "ermo"],
  "categoria": "Política", "categoria_key": "politica",
  "resumo": "Kekinha, prefeito de Balneário Gaivota, foi eleito por unanimidade 1º vice-presidente da AMESC; anúncio foi feito nesta quinta-feira (17)",
  "corpo": [
   "O prefeito de Balneário Gaivota, Everaldo dos Santos, o Kekinha, foi eleito por unanimidade 1º vice-presidente da Diretoria Executiva da AMESC, a Associação dos Municípios do Extremo Sul Catarinense. O anúncio foi feito pelo próprio prefeito nesta quinta-feira (17).",
   "Na mesma manhã, o jornalista Jarbas Vieira informou que o prefeito de Ermo seguirá o rodízio partidário tradicional na presidência da associação, que reúne os 15 municípios do extremo sul catarinense, entre eles Sombrio e Balneário Gaivota.",
   "A AMESC é a entidade que representa os municípios da região em pautas comuns, como infraestrutura, saúde, turismo e a defesa de recursos para o extremo sul junto aos governos estadual e federal. Com Kekinha na vice-presidência, Balneário Gaivota passa a ter assento direto na diretoria da associação.",
   "O Portal LivreSom atualizará esta matéria assim que a AMESC divulgar a composição completa da nova diretoria, a data da posse e o período do mandato.",
   "Por Máikon Cristian — Portal LivreSom, com informações do prefeito Everaldo dos Santos, o Kekinha, e de Jarbas Vieira. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Prefeito Everaldo dos Santos, o Kekinha; Jarbas Vieira",
  "img_alt": "Prefeitos reunidos em mesa de reunião com microfones e documentos, aplaudindo um aperto de mãos durante eleição de diretoria de associação de municípios",
  "label": "Política · Balneário Gaivota · 17/12, 17:00"},
 {"slug": "crocheteiras-balneario-gaivota-guirlandas-decoracao-prefeitura-natal",
  "raw": "crocheteiras/media-generation-photo-realistic-news-photograp-0-797d29fd-06b6-4d23-a37b-c90d4d7d68aa.webp",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424", "ordem": 229,
  "titulo": "Crocheteiras de Balneário Gaivota se reúnem para criar guirlandas que vão decorar a Prefeitura",
  "subtitulo": "Grupo do Projeto Crocheteiras Arte das Linhas, apoiado pela Secretaria de Cultura, trabalhou nas peças nesta quinta-feira (17)",
  "cidade": "Balneário Gaivota", "cidade_key": "balneario-gaivota",
  "cidades_keys": ["gaivota"],
  "categoria": "Cultura", "categoria_key": "cultura",
  "resumo": "Crocheteiras de Balneário Gaivota se reuniram nesta quinta-feira (17) para criar guirlandas de crochê destinadas à decoração da Prefeitura",
  "corpo": [
   "As crocheteiras de Balneário Gaivota se reuniram nesta quinta-feira (17) para criar guirlandas de crochê destinadas à decoração da Prefeitura, em clima de Natal. O encontro foi registrado pela Gaiva TV.",
   "O grupo faz parte do Projeto Crocheteiras Arte das Linhas, apoiado pela Secretaria Municipal de Cultura, que fornece as linhas para o trabalho das artesãs. Segundo a Prefeitura, o projeto já reúne 24 mulheres do município.",
   "As crocheteiras ficaram conhecidas na cidade pelas intervenções nas passarelas de Balneário Gaivota, que ganharam peças coloridas de crochê em datas comemorativas e na temporada de verão. A proposta do projeto é valorizar a tradição do crochê, incentivar o artesanato local e aproximar a população por meio da arte.",
   "Agora, o talento do grupo vai enfeitar também a sede da Prefeitura nas festas de fim de ano, levando o trabalho manual das artesãs gaivotenses para o prédio público mais visitado da cidade.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Gaiva TV e da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Gaiva TV; Prefeitura de Balneário Gaivota (Secretaria Municipal de Cultura)",
  "img_alt": "Mulheres artesãs crochetando guirlandas de Natal verdes e vermelhas em mesa com novelos de lã, com guirlandas prontas penduradas na parede",
  "label": "Cultura · Balneário Gaivota · 17/12, 17:00"},
 {"slug": "arroio-do-silva-recurso-140-mil-saude-vereador-clailton-oliveira",
  "raw": "arroio-saude/media-generation-photo-realistic-news-photograp-0-bade5a5b-f51a-47a3-ba7c-faabfc11279d.webp",
  "voz": "avocado_v2:qvd_03311", "ordem": 228,
  "titulo": "Balneário Arroio do Silva anuncia recurso de mais de R$ 140 mil para a saúde",
  "subtitulo": "Segundo a Prefeitura, o valor foi viabilizado por articulação do vereador Clailton Oliveira e será aplicado na área da saúde do município",
  "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
  "cidades_keys": ["arroio-do-silva"],
  "categoria": "Saúde", "categoria_key": "saude",
  "resumo": "Prefeitura de Balneário Arroio do Silva anunciou recurso de mais de R$ 140 mil para a saúde, articulado pelo vereador Clailton Oliveira",
  "corpo": [
   "Balneário Arroio do Silva contará com um recurso de mais de 140 mil reais para a área da saúde. O anúncio foi feito pela Prefeitura nesta quinta-feira (17).",
   "Segundo a administração municipal, o valor foi viabilizado por articulação do vereador Clailton Oliveira e será destinado ao fortalecimento do atendimento de saúde no município, que recebe um grande aumento de população na temporada de verão.",
   "O Portal LivreSom atualizará esta matéria assim que a Prefeitura e a Secretaria de Saúde confirmarem a origem do recurso, o destino exato na rede municipal e o prazo de liberação do valor.",
   "Por Máikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."],
  "fonte_nome": "Prefeitura de Balneário Arroio do Silva",
  "img_alt": "Entrada de unidade básica de saúde com moradores aguardando atendimento em bancos azuis e ambulância estacionada ao lado, com palmeiras ao fundo",
  "label": "Saúde · Balneário Arroio do Silva · 17/12, 17:00"},
]
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
slugs = [a["slug"] for a in artigos]
novos = []
for n in NOVAS:
    slug = n["slug"]; assert slug not in slugs
    nova = {"slug": slug, "data": "2026-12-17", "hora": "17:00",
     "imagem": f"{slug}.webp", "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "destaque": False, "secao": "grid", "data_cat": "", "data_city": "",
     "titulo": n["titulo"], "subtitulo": n["subtitulo"],
     "cidade": n["cidade"], "cidade_key": n["cidade_key"],
     "cidades_keys": n["cidades_keys"], "categoria": n["categoria"],
     "categoria_key": n["categoria_key"], "resumo": n["resumo"][:160],
     "corpo": n["corpo"], "fonte_nome": n["fonte_nome"], "fonte_url": "",
     "ordem": n["ordem"], "img_alt": n["img_alt"], "label": n["label"]}
    out = BASE / f"images/{slug}.webp"
    if not out.exists():
        im = Image.open(RAW / n["raw"]).convert("RGB").resize((1200, 800))
        for q in (80, 74, 68, 62, 56, 50):
            im.save(out, "WEBP", quality=q)
            if out.stat().st_size <= 120_000: break
    print("capa", slug, out.stat().st_size, flush=True)
    destino = BASE / "audios" / f"{slug}.mp3"
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = nova["titulo"] + ". " + " ".join(nova["corpo"])
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                            "--language", "pt_BR", "--voice", n["voz"]],
                           input=texto.replace("Maikon", "Máikon"), capture_output=True, text=True, timeout=900)
        assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
        print("tts", slug, x.stdout.strip()[:200], flush=True)
        y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                            str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
        assert y.returncode == 0, y.stderr[:300]
        bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
    print(slug, destino.stat().st_size, round(dur, 2), flush=True)
    home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
    novos.append(nova)
artigos = [alpha] + novos + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
for nova in novos:
    html = gp.render_artigo(nova, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{nova['slug']}.mp3" in html
    (BASE / "noticias" / f"{nova['slug']}.html").write_text(html, encoding="utf-8")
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
print("OK edicao 17h 17/12")
