#!/usr/bin/env python3
"""Edição 05h 15/12/2026: itens 212 (Ermo uniformes) e 213 (Torres Escolinha do Mimi) da coleta.
Fontes: Diário Oficial dos Municípios/SC ato 9089168; Prefeitura de Torres aviso de dispensa 504/2026."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 257, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(src, nome):
    im = Image.open(src).convert("RGB"); w, h = im.size; nh = int(w * 2 / 3)
    im = im.crop((0, max(0,(h-nh)//2), w, max(0,(h-nh)//2) + nh)).resize((1200, 800))
    destino = BASE / "images" / nome
    assert not destino.exists(), destino
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q)
        if destino.stat().st_size <= 120_000: break
    print(destino.name, destino.stat().st_size, "q", q, flush=True)
    return destino.name

img1 = capa("/tmp/portal-05h/media-generation-ermo-uniformes-escolares-2026-0-32df8fec-4d89-4aef-a188-dde1b32569fa.webp",
            "ermo-uniformes-tenis-escolares-contrato-36-2026.webp")
img2 = capa("/tmp/portal-05h/media-generation-torres-escolinha-futebol-2026-0-078824a0-966d-4cb0-bb41-5a29ef32fb1f.webp",
            "torres-escolinha-do-mimi-repasse-emenda-bancada-2026.webp")

r1 = {"slug": "ermo-contrata-uniformes-tenis-escolares-23275-contrato-36",
 "titulo": "Ermo contrata fornecimento de uniformes e tênis escolares por R$ 23.275",
 "subtitulo": "Extrato do Contrato nº 36/2026 com a empresa Sofia Amaral Indústria e Comércio Ltda. foi publicado no Diário Oficial dos Municípios nesta segunda-feira (14)",
 "cidade": "Ermo", "cidade_key": "ermo",
 "categoria": "Educação", "categoria_key": "educacao",
 "data": "2026-12-15", "hora": "05:00",
 "resumo": "Contrato nº 36/2026, de R$ 23.275, garante uniformes e tênis para alunos da Escola Municipal João Moro, em Ermo"[:160],
 "imagem": img1, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "A Prefeitura de Ermo contratou o fornecimento de uniformes e calçados escolares para os alunos da rede municipal de ensino. O extrato do Contrato nº 36/2026, no valor de R$ 23.275,00, foi publicado no Diário Oficial dos Municípios de Santa Catarina nesta segunda-feira (14), às 8h37.",
  "A empresa contratada é a Sofia Amaral Indústria e Comércio Ltda., selecionada no Pregão Eletrônico nº 33/2026, na modalidade de registro de preços para aquisição parcelada de uniformes e calçados escolares personalizados.",
  "Pelo edital do pregão, as peças são destinadas aos alunos da Escola Municipal João Moro e incluem camisetas de manga curta e longa, calças, bermudas, jaquetas e calçados do tipo tênis escolar.",
  "O Portal LivreSom atualizará esta matéria assim que a Prefeitura de Ermo divulgar o cronograma de entrega dos uniformes às famílias.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina (Contrato nº 36/2026, Prefeitura de Ermo)",
 "fonte_url": "https://diariomunicipal.sc.gov.br/atos/9089168",
 "destaque": False, "secao": "grid", "ordem": 137,
 "img_alt": "Pilhas de uniformes escolares dobrados e pares de tênis sobre mesa de sala de aula",
 "cidades_keys": ["ermo"],
 "label": "Educação · Ermo · 15/12, 05:00", "data_cat": "", "data_city": ""}

r2 = {"slug": "torres-repasse-escolinha-do-mimi-emenda-bancada-86",
 "titulo": "Torres abre contratação para repasse à Associação Desportiva e Escolinha do Mimi",
 "subtitulo": "Aviso de dispensa nº 504/2026 prevê subvenção social com recursos da Emenda de Bancada nº 86/2025, por termo de fomento",
 "cidade": "Torres", "cidade_key": "torres",
 "categoria": "Esporte", "categoria_key": "esporte",
 "data": "2026-12-15", "hora": "05:00",
 "resumo": "Prefeitura de Torres publicou aviso de dispensa para repasse à Escolinha do Mimi, com emenda de bancada, via termo de fomento"[:160],
 "imagem": img2, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "A Prefeitura de Torres tornou pública a contratação, por dispensa, para o repasse financeiro à Associação Desportiva e Escolinha do Mimi, a ADEM/RS. O Aviso de Contratação de Dispensa nº 504/2026 foi assinado pelo prefeito Delci Behenck Dimer nesta segunda-feira (14).",
  "O repasse será feito por subvenção social, com recursos da Emenda de Bancada nº 86/2025, formalizado por termo de fomento com base no artigo 29 da Lei nº 13.019, de 2014, que regula as parcerias entre o poder público e as organizações da sociedade civil.",
  "Quem quiser mais informações sobre o processo pode procurar a Diretoria de Compras e Licitações da Secretaria Municipal da Fazenda, pelo telefone (51) 3626-9150, ramal 217, nos horários de atendimento da prefeitura.",
  "O Portal LivreSom atualizará esta matéria assim que o termo de fomento for assinado e o valor do repasse for divulgado oficialmente.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Prefeitura de Torres/RS (Aviso de Contratação de Dispensa nº 504/2026)",
 "fonte_url": "https://torres.rs.gov.br/licitacao/aviso-de-contratacao-de-dispensa-no-504-2026/",
 "destaque": False, "secao": "grid", "ordem": 136,
 "img_alt": "Crianças de coletes de treino correndo em campo de futebol de escolinha, com o mar ao fundo",
 "cidades_keys": ["torres"],
 "label": "Esporte · Torres · 15/12, 05:00", "data_cat": "", "data_city": ""}

novos = [r1, r2]
vozes = {r1["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424",
         r2["slug"]: "avocado_v2:vdc_13210_pt_br"}
slugs = {a["slug"] for a in artigos}
assert all(x["slug"] not in slugs for x in novos)
artigos = [alpha] + novos + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", destino.name, x.stdout.strip()[:200], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
    return dur

for x in novos:
    dur = tts((x["titulo"] + ". " + " ".join(x["corpo"])).replace("Maikon", "Máikon"),
              vozes[x["slug"]], BASE / "audios" / f"{x['slug']}.mp3")
    home[x["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{x['slug']}.mp3"}
    html = gp.render_artigo(x, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{x['slug']}.mp3" in html
    (BASE / "noticias" / f"{x['slug']}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas brasil-e-mundo")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK 05h")
