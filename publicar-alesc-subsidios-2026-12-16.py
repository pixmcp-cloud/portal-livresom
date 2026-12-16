#!/usr/bin/env python3
"""Matéria jornalística de Política (16/12/2026), a pedido do Maikon:
Alesc aprova aumento de 37,3% nos subsídios do governador, vice e
secretários de SC. Material enviado pelo colunista Franco, apuração e
texto próprio da redação. Foto real do plenário (Bruno Collaço/
Agência Alesc). Sincronizada com a main a16933a."""
import importlib.util, json, subprocess, re
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 292, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

SLUG = "alesc-aprova-aumento-37-subsidios-governador-vice-secretarios-sc"
TITULO = "Alesc aprova aumento de 37% nos subsídios do governador, vice e secretários de SC"
SUB = "Remuneração mensal passa de R$ 25,3 mil para R$ 34,7 mil a partir de 6 de janeiro de 2027, alcançando 27 cargos do Executivo; projeto ainda autoriza gratificação de até 30% para secretários"
CORPO = [
 "A Assembleia Legislativa de Santa Catarina aprovou, na sessão de terça-feira (15), o reajuste de 37,3% nos subsídios do governador Jorginho Mello, do PL, do vice-governador Adriano Silva, do Novo, e dos secretários de Estado. Com a aprovação do Projeto de Lei nº 764/2026, de autoria da Comissão de Finanças e Tributação, a remuneração mensal dos cargos passa de R$ 25.322,25 para R$ 34.774,64, o mesmo valor pago atualmente aos deputados estaduais. Os novos valores entram em vigor em 6 de janeiro de 2027, data prevista para a posse do governador e do vice, e o projeto segue agora para sanção do governador.",
 "Ao todo, 27 cargos do Poder Executivo estadual serão contemplados: governador, vice-governador, os secretários das pastas de Administração, Justiça e Reintegração Social, Agricultura e Pecuária, Comunicação, Indústria, Comércio e Serviços, Assistência Social, Mulher e Família, Educação, Fazenda, Infraestrutura e Mobilidade, Saúde, Casa Civil, Proteção e Defesa Civil, Meio Ambiente e Economia Verde, Ciência, Tecnologia e Inovação, Planejamento, Segurança Pública, Portos, Aeroportos e Ferrovias e Turismo, além da nova Secretaria de Estado da Mulher, cuja criação é prevista em outro projeto em tramitação na Assembleia. A remuneração alcança ainda o procurador-geral do Estado, o controlador-geral, o comandante-geral da Polícia Militar, o delegado-geral da Polícia Civil, o comandante-geral do Corpo de Bombeiros Militar e o perito-geral da Polícia Científica.",
 "Na justificativa, os autores argumentam que os subsídios não recebem reajuste desde 2023 e defendem um parâmetro de equilíbrio remuneratório entre os agentes políticos dos Poderes Executivo e Legislativo, adequando a remuneração da direção superior do Executivo à complexidade e às responsabilidades das funções. A aprovação teve cinco votos contrários: Matheus Cadorin, Sargento Lima, Jessé Lopes, Luciane Carminatti e Marquito.",
 "O projeto também autoriza o governador a conceder aos secretários uma indenização de representação executiva de até 30% sobre o subsídio. No teto, são até R$ 10.432,39 a mais por mês, o que pode elevar a remuneração mensal de um secretário a R$ 45.207,03.",
 "O texto não apresenta estimativa do impacto financeiro da medida sobre os cofres públicos. Em declaração ao g1 SC, o presidente da Comissão de Finanças e Tributação, deputado Marcos Vieira, do PSDB, afirmou que a Constituição Estadual não exige essa informação no documento e que o reajuste também não estava previsto no projeto da Lei Orçamentária Anual, aprovado pelo plenário na mesma terça-feira. Fazendo a conta, a diferença de R$ 9.452,39 por cargo, multiplicada pelos 27 cargos contemplados, representa cerca de R$ 255 mil por mês e aproximadamente R$ 3,06 milhões por ano, sem contar a gratificação dos secretários.",
 "Por Maikon Cristian — Portal LivreSom, com informações do g1 SC, da Agência Alesc, do Canoinhas Online, do Olhar SC e do Contexto SC. Narração: repórter do Portal LivreSom."]

nova = {"slug": SLUG, "titulo": TITULO, "subtitulo": SUB, "resumo": SUB[:160],
    "cidade": "Santa Catarina", "cidade_key": "regiao", "cidades_keys": [],
    "categoria": "Política", "categoria_key": "politica",
    "data": "2026-12-16", "hora": "13:25",
    "imagem": "plenario-alesc-sessao-votacao-20261216.webp", "img_w": 1200, "img_h": 800,
    "imagem_credito": "Bruno Collaço/Agência Alesc", "imagem_tipo": "foto",
    "fonte_nome": "g1 SC e Agência Alesc (15/12/2026)",
    "fonte_url": "https://canoinhasonline.com.br/2026/12/alesc-aprova-aumento-subsidios-governador-secretarios.html",
    "destaque": False, "secao": "grid", "ordem": 171,
    "img_alt": "Vista ampla do plenário da Alesc em sessão, com deputados nas bancadas curvas e painéis de votação ao fundo",
    "label": "Política · Santa Catarina · 16/12, 13:25",
    "data_cat": "", "data_city": "", "corpo": CORPO}
assert SLUG not in {a["slug"] for a in artigos}
artigos = [alpha, nova] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
destino = BASE / "audios" / f"{SLUG}.mp3"
if not destino.exists():
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = (TITULO + ". " + " ".join(CORPO)).replace("Maikon", "Máikon")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300], x.stdout[:300])
    print("tts", x.stdout.strip()[:300], flush=True)
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(destino)], capture_output=True, text=True).stdout)
print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)
home[SLUG] = {"seconds": round(dur, 2), "src": f"/audios/{SLUG}.mp3"}
(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
html = gp.render_artigo(nova, artigos)
assert html.count('name="portal:audio"') == 1 and f"{SLUG}.mp3" in html
(BASE / "noticias" / f"{SLUG}.html").write_text(html, encoding="utf-8")

antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|maikon|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK materia alesc")
