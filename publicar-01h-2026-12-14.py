#!/usr/bin/env python3
"""Edição 01h 14/12/2026: contador morador de Balneário Gaivota homenageado
no Prêmio Destaques da Contabilidade 2026 do CRCSC, entregue nesta segunda (14).
Fonte conferida (De Olho na Ilha, com pauta do CRCSC de 10/12). Voz padrão."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
for a in artigos: a["destaque"] = False
alpha["destaque"] = True; alpha["ordem"] = 99

raw = BASE / "images/media-generation-crcsc-premio-contabilidade-jan-0-ef398174-41f0-4122-92ea-b5c1d2c945e1.webp"
img_nome = "crcsc-premio-destaques-contabilidade-jandir-nascimento-gaivota.webp"
im = Image.open(raw).convert("RGB")
w, h = im.size; alvo = 3/2
if w/h > alvo:
    nw = int(h*alvo); im = im.crop(((w-nw)//2, 0, (w-nw)//2+nw, h))
else:
    nh = int(w/alvo); im = im.crop((0, (h-nh)//2, w, (h-nh)//2+nh))
im = im.resize((1200, 800))
for q in (82, 76, 70, 64, 58):
    im.save(BASE / "images" / img_nome, "WEBP", quality=q)
    if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q)

slug = "contador-balneario-gaivota-premio-destaques-contabilidade-crcsc-2026"
titulo = ("Contador morador de Balneário Gaivota recebe nesta segunda o Prêmio "
          "Destaques da Contabilidade 2026 do CRCSC")
sub = ("Jandir Pereira do Nascimento, com trajetória ligada a Sombrio e ao Sul "
       "catarinense, foi escolhido pelos próprios colegas de profissão, com 57 pontos")
rec = {"slug": slug, "titulo": titulo, "subtitulo": sub,
 "cidade": "Balneário Gaivota", "cidade_key": "balneario-gaivota",
 "categoria": "Comunidade", "categoria_key": "comunidade",
 "data": "2026-12-14", "hora": "01:00", "resumo": sub[:160],
 "imagem": img_nome, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "O contador Jandir Pereira do Nascimento, morador de Balneário Gaivota e com trajetória profissional ligada a Sombrio e a todo o Sul catarinense, é um dos homenageados do Prêmio Destaques da Contabilidade – edição 2026, entregue pelo Conselho Regional de Contabilidade de Santa Catarina (CRCSC) nesta segunda-feira (14). Jandir foi escolhido pelos próprios colegas de profissão, por indicação on-line no site do Conselho, e ficou em segundo lugar na avaliação por pontuação, com 57 pontos.",
  "Natural de Cachoeirinha, no Rio Grande do Sul, Jandir começou a vida profissional aos 14 anos e se mudou para Santa Catarina em 1990, depois de aprovado em concurso do Banco do Brasil, passando a trabalhar na agência de Sombrio. Formou-se em Ciências Contábeis pela UNESC em 1992 e fez pós-graduação em Qualidade em Serviços Contábeis pela UNISUL. Em 1994, abriu o próprio escritório e, quatro anos depois, formalizou a empresa em sociedade, dando origem à Análise Contabilidade, que hoje tem 14 colaboradores e oito sócios.",
  "Ao longo da carreira, Jandir foi professor de Ciências Contábeis da UNISUL, em Araranguá, entre 1999 e 2006, presidiu o Sindicont Araranguá na gestão 2021/2022 e atuou como diretor regional do SESCON/SC e diretor do SESCON Sul. Na comunidade, presidiu o Rotary Clube de Sombrio e foi tesoureiro do Lar Beneficente do Idoso São José, também em Sombrio. Atualmente, mora em Balneário Gaivota.",
  "A cerimônia desta segunda também homenageia o contador Ricardo Luiz Tomaz, de Blumenau, primeiro colocado com 59 pontos, e a Contaki Contabilidade e Serviços, de Braço do Norte, como organização contábil destaque. Dois Pioneiros da Contabilidade e os primeiros colocados nas edições do Exame de Suficiência realizadas em 2026 também serão reconhecidos. A entrega acontece no ano em que o CRCSC completa 80 anos; segundo o Conselho, Santa Catarina tem mais de 24 mil profissionais da contabilidade e mais de 6 mil organizações contábeis.",
  "Por Maikon Cristian — Portal LivreSom, com informações do CRCSC. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "CRCSC (pauta de 10/12/2026), via De Olho na Ilha",
 "fonte_url": "https://www.deolhonailha.com.br/florianopolis/noticias/crcsc-premio-destaques-da-contabilidade-2026-homenageados-14-dezembro/",
 "destaque": False, "secao": "grid", "ordem": 98,
 "img_alt": "Cerimônia de premiação com entrega de troféu de vidro e certificado a contador em auditório",
 "cidades_keys": ["gaivota", "sombrio"],
 "label": "Comunidade · Balneário Gaivota · 14/12, 01:00",
 "data_cat": "", "data_city": ""}
assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, rec] + artigos[1:]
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

texto = (titulo + ". " + " ".join(rec["corpo"])).replace("Maikon", "Máikon")
dur = tts(texto, "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{slug}.mp3")
home[slug] = {"seconds": round(dur, 2), "src": f"/audios/{slug}.mp3"}
html = gp.render_artigo(rec, artigos)
assert html.count('name="portal:audio"') == 1 and f"{slug}.mp3" in html
(BASE / "noticias" / f"{slug}.html").write_text(html, encoding="utf-8")
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("CONCLUIDO")
