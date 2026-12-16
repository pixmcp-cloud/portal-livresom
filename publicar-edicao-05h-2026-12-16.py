#!/usr/bin/env python3
"""Edição 05h de 16/12/2026: varredura dos 17 municípios sem fato novo em
Sombrio/Gaivota nem nas demais cidades além do já publicado (balanços 2026
de Sombrio, prisão no Jardim Ultramar, Operação Metástase em Torres).
Publica o item 243 da coleta: boletim Defesa Civil nº 350/2026, elaborado
às 05h de 16/12, validade 16 a 20/12, conferido na fonte oficial.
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
assert len(artigos) == 283, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-0500-20261216" / raw).convert("RGB").resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

slug = "defesa-civil-quarta-nuvens-chuva-intermitente-quinta-firme-sexta-temporais-35-graus-litoral-sul"
img = capa("media-generation-foto-jornal-stica-foto-realist-0-6ffbeb0a-6916-4568-a899-7077c04ac68f.webp",
           "praia-nublada-chuva-fina-calcadao-molhado-litoral-sul-20261216.webp")
titulo = "Defesa Civil prevê quarta de nuvens e chuva intermitente no litoral, quinta firme e sexta com temporais e até 35°C no Litoral Sul"
sub = ("Boletim nº 350/2026 indica circulação marítima nesta quarta (16) em Sombrio e Balneário Gaivota, "
       "massa de ar seco na quinta (17) e temporais isolados a partir da tarde de sexta (18)")
corpo = [
 "⏳ Validade desta previsão: de quarta-feira, 16/12/2026, a domingo, 20/12/2026 (Defesa Civil de Santa Catarina, previsão para os próximos 5 dias nº 350/2026, elaborada às 05h desta quarta). Depois disso, considere encerrada e confira a atualização mais recente.",
 "A quarta-feira (16) começa com muitas nuvens e chuva intermitente no litoral de Sombrio e Balneário Gaivota. No boletim de previsão para os próximos cinco dias nº 350/2026, elaborado às 5h desta quarta pelo meteorologista Pedro Souza, a Defesa Civil de Santa Catarina indica tempo firme entre o Grande Oeste e parte dos Planaltos, enquanto no leste catarinense a circulação marítima mantém maior cobertura de nuvens e condições para chuva intermitente, por vezes de moderada intensidade, especialmente no Litoral Norte e no Baixo e Médio Vale do Itajaí.",
 "O risco é baixo para ocorrências associadas a alagamentos pontuais. Pela manhã, as temperaturas seguem mais altas no Litoral, com mínimas entre 20°C e 24°C; à tarde, as máximas ficam próximas dos 30°C no Oeste, no Litoral Norte e no Vale do Itajaí.",
 "Na quinta-feira (17), uma massa de ar seco avança pelo Sul do Brasil e deixa o tempo firme em grande parte de Santa Catarina. No Litoral, o dia terá variação de nebulosidade e não se descarta chuva fraca ou chuviscos isolados por causa da circulação marítima, especialmente no norte catarinense, mas sem risco para ocorrências associadas às condições de tempo. As mínimas ficam em torno dos 20°C no Litoral e as máximas, próximas dos 30°C.",
 "A sexta-feira (18) começa com tempo firme em todo o estado, mas a partir da tarde a intensificação de um sistema de baixa pressão no interior do continente volta a deixar o tempo instável, com condições para temporais isolados, raios, rajadas de vento e eventual queda de granizo em todas as regiões catarinenses. O risco é baixo a pontualmente moderado para destelhamentos, queda de galhos, danos na rede elétrica e alagamentos pontuais. À tarde, as temperaturas passam dos 30°C em grande parte do estado, com destaque para o Litoral Sul, onde as máximas podem chegar aos 35°C.",
 "Entre o sábado (19) e o domingo (20), o tempo segue instável em Santa Catarina, com condições para temporais isolados e chuva pontualmente intensa, especialmente entre as tardes e as noites, por causa do calor, da umidade e das instabilidades na atmosfera. Quem tem programação ao ar livre no fim de semana deve acompanhar as atualizações dos órgãos oficiais.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom."]
nova = {"slug": slug, "titulo": titulo, "subtitulo": sub, "resumo": sub[:160],
        "cidade": "Sombrio", "cidade_key": "sombrio", "categoria": "Clima",
        "categoria_key": "clima", "data": "2026-12-16", "hora": "05:00",
        "imagem": img, "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": "Secretaria de Estado da Proteção e Defesa Civil de Santa Catarina (previsão para os próximos 5 dias nº 350/2026, meteorologista Pedro Souza)",
        "fonte_url": "https://www.defesacivil.sc.gov.br/2026/12/16/previsao-para-os-proximos-5-dias-16-12-3/",
        "destaque": False, "secao": "grid", "ordem": 162,
        "img_alt": "Praia do litoral sul catarinense em manhã nublada, com chuva fina, calçadão molhado, guarda-sol fechado e cadeiras recolhidas",
        "cidades_keys": ["sombrio", "gaivota"],
        "label": "Clima · Sombrio · 16/12, 05:00", "data_cat": "", "data_city": "",
        "corpo": corpo}
assert slug not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{slug}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (titulo + ". " + " ".join(corpo[1:])).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vdc_5723"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:200], flush=True)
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
print("OK edicao 05h")
