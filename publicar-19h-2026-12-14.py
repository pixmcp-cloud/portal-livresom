#!/usr/bin/env python3
"""Edição 19h 14/12/2026: parque infantil de Timbé do Sul (Portal Litoral
Sul 14/12 16h) + atualização Alalunga V lista nominal (item 202)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 246, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

# foto real da assinatura, recorte paisagem preservando as pessoas e o documento
im = Image.open("/tmp/timbe.jpg").convert("RGB")
im = im.crop((0, 300, 960, 940)).resize((1200, 800))
for q in (82, 76, 70, 64, 58, 52):
    im.save(BASE / "images/timbe-do-sul-parque-infantil-ordem-servico-2026.webp", "WEBP", quality=q)
    if (BASE / "images/timbe-do-sul-parque-infantil-ordem-servico-2026.webp").stat().st_size <= 120_000: break
print("imagem", (BASE / "images/timbe-do-sul-parque-infantil-ordem-servico-2026.webp").stat().st_size, "q", q, flush=True)

r1 = {"slug": "timbe-do-sul-parque-infantil-centro-497-mil-ordem-servico",
 "titulo": "Timbé do Sul terá novo parque infantil no centro, com investimento de R$ 497 mil",
 "subtitulo": "Ordem de serviço foi assinada nesta segunda-feira (14); espaço de 609 m² na Rua Zelindo Savi terá três playgrounds, área coberta e cercamento total",
 "cidade": "Timbé do Sul", "cidade_key": "timbe-do-sul", "categoria": "Cidade", "categoria_key": "cidade",
 "data": "2026-12-14", "hora": "19:00",
 "resumo": "Ordem de serviço foi assinada nesta segunda-feira (14); espaço de 609 m² na Rua Zelindo Savi terá três playgrounds, área coberta e cercamento total"[:160],
 "imagem": "timbe-do-sul-parque-infantil-ordem-servico-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Foto: Prefeitura de Timbé do Sul / Divulgação", "imagem_tipo": "real",
 "corpo": [
  "Timbé do Sul vai ganhar um novo parque infantil no centro da cidade. A ordem de serviço para a construção do espaço foi assinada na manhã desta segunda-feira (14), na Prefeitura Municipal, e a obra deve começar nos próximos dias.",
  "O parque será construído na Rua Zelindo Savi, ao lado da Câmara de Vereadores, em uma área de 609 metros quadrados. O projeto prevê três playgrounds para diferentes faixas etárias, área de apoio com cobertura, bancos, iluminação, lixeiras lúdicas e cercamento total.",
  "O investimento total é de R$ 497 mil: R$ 398 mil de recursos destinados pela deputada federal Julia Zanatta e R$ 99 mil de contrapartida do município, com recursos próprios.",
  "O prefeito Vilmar Maffiolette afirmou que a obra é um investimento na qualidade de vida da população, para que as crianças tenham um lugar seguro e acolhedor para brincar e as famílias possam aproveitar momentos juntas na região central. Ele agradeceu ao vereador Mauro P. Ghellere e à deputada pela parceria.",
  "Mauro destacou que o centro do município ainda não tinha um espaço como esse e que o parque será amplo, com bancos, iluminação e totalmente cercado, pensando na segurança das crianças. Para o muro, hoje em branco, o projeto prevê desenhos lúdicos, deixando o ambiente mais alegre e colorido.",
  "O projeto também reserva um espaço para a agricultura familiar, com possibilidade de comercialização de produtos locais, incentivando os produtores de Timbé do Sul. A expectativa da prefeitura é que o parque se torne um ponto de encontro das famílias timbeenses.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Assessoria de Comunicação da Prefeitura de Timbé do Sul, via Portal Litoral Sul. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Portal Litoral Sul / Assessoria de Comunicação da Prefeitura de Timbé do Sul (14/12/2026)",
 "fonte_url": "https://portallitoralsul.com.br/noticia/59965/timbe-do-sul-tera-novo-parque-infantil-no-centro-da-cidade",
 "destaque": False, "secao": "grid", "ordem": 125,
 "img_alt": "Prefeito e autoridades de Timbé do Sul segurando a ordem de serviço do novo parque infantil na prefeitura",
 "cidades_keys": ["timbe-do-sul"],
 "label": "Cidade · Timbé do Sul · 14/12, 19:00", "data_cat": "", "data_city": ""}

assert r1["slug"] not in {a["slug"] for a in artigos}
artigos = [alpha, r1] + artigos[1:]

# atualização Alalunga V (item 202), sem duplicar
slugx = "alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15"
recx = [a for a in artigos if a["slug"] == slugx][0]
upd = ("Atualização — 14/12/2026 hr19:00: os 25 tripulantes do Alalunga V foram identificados e as buscas pelos "
 "15 desaparecidos completam cinco dias nesta segunda-feira (14), com a Marinha e a Força Aérea Brasileira mobilizadas "
 "e as circunstâncias do naufrágio investigadas pela Polícia Federal e pela Marinha. Seguem desaparecidos Antonio Carlos "
 "Reinaldo Paiva, Bruno Rafael Melo Castro Oliveira, Dereck Denilson Fonseca, Douglas da Silva, Euclydes Primo da Silva Filho, "
 "Francisco Julio Ferreira Rodrigues, José Enilson Paulo da Silva, José Marcos Pereira, Lindemberg Ribeiro do Nascimento, "
 "Nicassio Jovino Alves Filho, Paulo Gedielson Rodrigues, Paulo Henrique Januario Gomes, Romero Isaias Costa, "
 "Silvio Gonçalves da Silva e Walmir Correa Lourenço Filho. Dos 10 resgatados após 36 horas à deriva, o mestre "
 "Ednilson Paulo da Silva, de 53 anos, morreu no sábado (12); cinco sobreviventes receberam alta — Marcos José de Mello, "
 "Tony Byanco Zilz, Rafael de Souza Trindade, Luiz Gustavo Crescêncio Antunes e Alielson Soares Saraiva — e quatro seguem "
 "internados no Hospital Tramandaí: Jairo João Vieira, de 55 anos, Ademir Carlos Prudente, de 50, Michael de Freitas Rangel, "
 "de 44, e Leandro de Paiva Madeiro, na Unidade de Terapia Intensiva, com transferência para Itajaí prevista para esta semana. "
 "O balanço segue inalterado: 25 a bordo, 10 resgatados, 1 morto e 15 desaparecidos. (Fonte: g1, 14/12/2026.)")
assert not any("hr19:00" in p for p in recx["corpo"])
recx["corpo"] = recx["corpo"][:-1] + [upd, recx["corpo"][-1]]

gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def tts(texto, voz, destino):
    bruto = destino.with_name(".bruto-" + destino.name)
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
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

dur = tts((r1["titulo"] + ". " + " ".join(r1["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{r1['slug']}.mp3")
home[r1["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r1['slug']}.mp3"}
html = gp.render_artigo(r1, artigos)
assert html.count('name="portal:audio"') == 1 and f"{r1['slug']}.mp3" in html
(BASE / "noticias" / f"{r1['slug']}.html").write_text(html, encoding="utf-8")

dur = tts((recx["titulo"] + ". " + " ".join(recx["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{slugx}-v5.mp3")
home[slugx] = {"seconds": round(dur, 2), "src": f"/audios/{slugx}-v5.mp3"}
html = gp.render_artigo(recx, artigos)
html = html.replace(f"/audios/{slugx}.mp3", f"/audios/{slugx}-v5.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slugx}-v5.mp3" in html
(BASE / "noticias" / f"{slugx}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 19h")
