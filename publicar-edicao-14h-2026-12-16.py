#!/usr/bin/env python3
"""Edição 14h de 16/12/2026. Sincronizada com a main cc2bee6a99de
(arquivos editoriais iguais à main). Varredura dos 17 municípios,
Sombrio e Balneário Gaivota primeiro, sem fato novo local além do já
publicado. Publica itens 245/244/246 da coleta: Operação Bel Vivere
(buscas em Torres, MPRS 16/12), orçamento 2027 do CINFRA/AMESC
(R$ 20 milhões, assembleia em Ermo) e orçamento 2027 de Morro Grande
(R$ 47 milhões). Capas foto-realistas inéditas conferidas."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 293, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-1400-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

MATERIAS = [
 {
  "slug": "operacao-bel-vivere-buscas-torres-afasta-prefeito-canoas-corrupcao",
  "titulo": "Operação Bel Vivere cumpre buscas em Torres e afasta prefeito de Canoas e outros dez agentes por 180 dias",
  "sub": "Ação do Ministério Público e da Polícia Civil do Rio Grande do Sul investiga corrupção e lavagem de dinheiro na administração de Canoas; Justiça bloqueou até R$ 23,8 milhões",
  "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
  "categoria": "Polícia", "categoria_key": "policia", "ordem": 174,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-7b21a3e1-a998-4559-b146-19a50c5c02fd.webp",
              "operacao-busca-apreensao-predio-publico-20261216.webp"),
  "alt": "Agentes carregando caixas de documentos na saída de prédio público durante operação de busca e apreensão",
  "fonte_nome": "Ministério Público do Rio Grande do Sul — MPRS (16/12/2026)",
  "fonte_url": "https://www.mprs.mp.br/noticias/68211/",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "Torres está entre as cidades onde foram cumpridos mandados de busca e apreensão da Operação Bel Vivere, deflagrada nesta quarta-feira (16) pelo Ministério Público do Rio Grande do Sul, o MPRS, e pela Polícia Civil. A operação investiga corrupção, lavagem de dinheiro e outros crimes na administração municipal de Canoas, e a Justiça determinou o afastamento do prefeito e de outros dez agentes públicos por 180 dias.",
   "Foram cumpridos mandados em 61 alvos, incluindo o gabinete do prefeito, a Secretaria Municipal da Fazenda, um hospital, empresas, um escritório de advocacia e residências de investigados. As buscas ocorreram em Canoas, Porto Alegre, Gravataí, Torres, Nova Santa Rita, Eldorado do Sul, Capela de Santana, Vacaria e Lajeado, além de Brasília, Salvador, Itaúba, São Paulo e Joinville, por ordens da 4ª Câmara Criminal do Tribunal de Justiça do Rio Grande do Sul.",
   "A Justiça também determinou o bloqueio de até R$ 23,8 milhões em contas bancárias, aplicações e criptoativos, a indisponibilidade de 14 imóveis e a restrição de transferência de 15 veículos. Segundo a investigação, o esquema envolvia a geração de valores excedentes em contratos públicos, com cobrança de serviços e materiais acima do executado, e a manipulação da ordem cronológica de pagamentos para favorecer empresas que pagavam vantagens indevidas.",
   "São investigados, entre outros, os crimes de organização criminosa, irregularidades em licitações, corrupção ativa e passiva e lavagem de dinheiro. As apurações prosseguem sob sigilo, e os investigados ainda não foram condenados. O Portal LivreSom atualizará esta matéria assim que o Ministério Público divulgar os detalhes do cumprimento dos mandados em Torres.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Ministério Público do Rio Grande do Sul. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "cinfra-amesc-aprova-orcamento-20-milhoes-2027-assembleia-ermo",
  "titulo": "Consórcio rodoviário da AMESC aprova orçamento de R$ 20 milhões para 2027 em assembleia em Ermo",
  "sub": "Assembleia Geral do CINFRA reuniu os prefeitos de Ermo, Jacinto Machado, Turvo e Timbé do Sul e também elegeu os conselhos de Administração e Fiscal para o próximo ano",
  "cidade": "Ermo", "cidade_key": "ermo", "cidades_keys": ["ermo", "jacinto-machado", "turvo", "timbe-do-sul"],
  "categoria": "Política", "categoria_key": "politica", "ordem": 173,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-76afa1f6-d9b4-45b0-ae8c-8e0d5132218e.webp",
              "assembleia-prefeitos-mapa-rodoviario-20261216.webp"),
  "alt": "Gestores municipais reunidos em volta de mesa de assembleia com mapa rodoviário e documentos",
  "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina — DOM/SC (14/12/2026)",
  "fonte_url": "https://staticdom.consorciociga.gov.br/?r=pesquisa/entidade&id=6624&data=2026-12-14",
  "voz": "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
  "corpo": [
   "O Consórcio Intermunicipal de Infraestrutura Rodoviária da AMESC, o CINFRA, aprovou o orçamento anual para o exercício de 2027, estimando a receita e fixando a despesa em R$ 20 milhões. A decisão consta da Resolução nº 02, de 11 de dezembro de 2026, publicada no Diário Oficial dos Municípios de Santa Catarina na segunda-feira (14).",
   "A Assembleia Geral Ordinária do consórcio foi realizada no dia 11 de dezembro, às 8h, no gabinete do prefeito de Ermo, na Rodovia SC-448, com a presença dos prefeitos de Jacinto Machado, Turvo, Timbé do Sul e Ermo, os municípios que integram o consórcio rodoviário da região.",
   "Além da deliberação da proposta orçamentária para 2027, a pauta da assembleia incluiu a eleição do Conselho de Administração e do Conselho Fiscal do CINFRA para o próximo ano, conforme a ata publicada no Diário Oficial.",
   "O consórcio é o instrumento usado pelos municípios para planejar e executar, de forma conjunta, ações de infraestrutura rodoviária no extremo sul catarinense, compartilhando estrutura e recursos entre as prefeituras participantes.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "morro-grande-sanciona-orcamento-47-milhoes-2027",
  "titulo": "Morro Grande sanciona orçamento de R$ 47 milhões para 2027",
  "sub": "Lei Municipal nº 1.141/2026 estima a receita e fixa a despesa do município para o próximo ano, com R$ 37,33 milhões do Orçamento Fiscal e R$ 9,67 milhões da Seguridade Social",
  "cidade": "Morro Grande", "cidade_key": "morro-grande", "cidades_keys": ["morro-grande"],
  "categoria": "Política", "categoria_key": "politica", "ordem": 172,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-e0ad6656-859d-4245-80da-9d7e9d251442.webp",
              "prefeitura-cidade-pequena-morros-20261216.webp"),
  "alt": "Fachada de prefeitura de cidade pequena com bandeiras, rua tranquila e morros verdes ao fundo",
  "fonte_nome": "Diário Oficial dos Municípios de Santa Catarina — DOM/SC (08/12/2026)",
  "fonte_url": "https://staticdom.consorciociga.gov.br/?r=pesquisa/entidade&id=172&data=2026-12-08",
  "voz": "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
  "corpo": [
   "Morro Grande já tem o orçamento definido para 2027. A Lei Municipal nº 1.141/2026 estima a receita e fixa a despesa do município para o próximo exercício em R$ 47 milhões, sendo R$ 37,33 milhões do Orçamento Fiscal e R$ 9,67 milhões do Orçamento da Seguridade Social.",
   "A lei foi sancionada pelo prefeito Clelio Daniel Olivo após a aprovação da Câmara de Vereadores e publicada no Diário Oficial dos Municípios de Santa Catarina no dia 8 de dezembro.",
   "O orçamento anual é a lei que autoriza a prefeitura a arrecadar e a gastar ao longo do ano, definindo quanto pode ser aplicado em áreas como saúde, educação, obras e serviços públicos. É com base nesses valores que a administração municipal executa o planejamento de 2027.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "14:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 14:00",
        "data_cat": "", "data_city": "", "corpo": m["corpo"]})

slugs = {a["slug"] for a in artigos}
assert not any(n["slug"] in slugs for n in novas)
artigos = [alpha] + novas + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos), flush=True)

home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
for m, nova in zip(MATERIAS, novas):
    slug = m["slug"]; destino = BASE / "audios" / f"{slug}.mp3"
    if not destino.exists():
        bruto = destino.with_name(".bruto-" + destino.name)
        texto = (m["titulo"] + ". " + " ".join(m["corpo"])).replace("Maikon", "Máikon")
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR", "--voice", m["voz"]],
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
extras = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/(?:franco|pimentel|maikon|colunistas)[^<]*</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm + extras if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas externas")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 14h")
