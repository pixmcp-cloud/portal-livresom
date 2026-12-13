#!/usr/bin/env python3
"""Edição 18h 13/12/2026: (1) matéria nova Torres — Capitão Sanhudo assume comando
da 3ª Companhia de Bombeiro Militar (Prefeitura de Torres, 08/12, item 162 da
coleta); (2) atualização Alalunga V (item 161) na matéria das 00h de hoje, sem
duplicar (ANTI-DUPLICIDADE), áudio -v2. Voz Polícia/demais: Stalwart Gong."""
import importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
for a in artigos: a["destaque"] = False
alpha["destaque"] = True; alpha["ordem"] = 99
by = {a["slug"]: a for a in artigos}

# --- 1) Matéria nova: Torres / Bombeiros ---
slug = "capitao-sanhudo-comando-bombeiros-torres-terra-areia-arroio-sal"
assert slug not in by
titulo = ("Capitão Sanhudo assume comando da 3ª Companhia de Bombeiro Militar "
          "que atende Torres, Terra de Areia e Arroio do Sal")
sub = ("Oficial veio do comando da 2ª Companhia, em Gramado; prefeito Delci Dimer "
       "recebeu o novo comandante e o tenente responsável pelo atendimento em Torres")
rec = {"slug": slug, "titulo": titulo, "subtitulo": sub, "cidade": "Torres",
 "cidade_key": "torres", "categoria": "Cidade", "categoria_key": "cidade",
 "data": "2026-12-13", "hora": "18:00", "resumo": sub[:160],
 "imagem": "capitao-sanhudo-comando-bombeiros-torres.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "O Capitão Sanhudo, do Corpo de Bombeiros Militar do Rio Grande do Sul (CBMRS), assumiu o comando da 3ª Companhia de Bombeiro Militar, responsável pelo atendimento em Torres, Terra de Areia e Arroio do Sal, no Litoral Norte gaúcho. A transição foi marcada por uma agenda institucional no gabinete do prefeito de Torres, Delci Dimer, divulgada pela prefeitura no dia 8 de dezembro.",
  "No encontro, o prefeito recebeu o novo comandante ao lado do 1º Tenente Rafael Alexandre de Souza, oficial responsável pelo atendimento no município de Torres. Segundo a prefeitura, a agenda serviu para alinhar a atuação conjunta entre a administração municipal e a corporação na prevenção e na segurança de moradores e visitantes, especialmente com a chegada da temporada de verão.",
  "Sanhudo chega à região com experiência no comando da 2ª Companhia de Bombeiro Militar, em Gramado, na Serra Gaúcha. A 3ª Companhia atua de forma integrada nos três municípios do Litoral Norte, com foco em prevenção, agilidade no atendimento de ocorrências e segurança coletiva.",
  "A Prefeitura de Torres destacou que o diálogo permanente com os bombeiros militares é fundamental para manter a tranquilidade e a qualidade de vida em uma cidade que recebe moradores e turistas durante todo o ano. Em emergência, o Corpo de Bombeiros atende pelo telefone 193.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Prefeitura de Torres/RS",
 "fonte_url": "https://torres.rs.gov.br/2026/12/08/seguranca-e-integracao-prefeito-recebe-oficiais-do-corpo-de-bombeiros-militar-em-gabinete/",
 "destaque": False, "secao": "grid", "ordem": 90,
 "img_alt": "Oficiais do Corpo de Bombeiros Militar de uniforme vermelho em reunião com prefeito em gabinete, imagem ilustrativa",
 "cidades_keys": ["torres"], "label": "Cidade · Torres · 13/12, 18:00",
 "data_cat": "", "data_city": ""}
artigos = [alpha, rec] + artigos[1:]

# --- 2) Atualização Alalunga V na matéria das 00h (slug/data preservados) ---
a = by["alalunga-v-policia-federal-apuracao-protesto-familias-buscas"]
assert not any("hr18:00" in p for p in a["corpo"])
ATU = ("Atualização — 13/12/2026 hr18:00: neste domingo, por volta das 10h40, o "
 "diretor técnico do Hospital Tramandaí, Noslen Rodrigues, informou que os quatro "
 "sobreviventes do Alalunga V que seguem internados não correm risco de morrer. "
 "Três deles fazem fisioterapia, inclusive no jardim da unidade, e um permanece "
 "na UTI, sob monitoramento contínuo, todos com evolução clínica favorável. O "
 "balanço segue inalterado: 25 pessoas a bordo, 10 resgatadas, 5 com alta, 1 "
 "morto — Edmilson Paulo da Silva, de 53 anos, no sábado (12) — e 15 "
 "desaparecidos, com as buscas da Marinha e da FAB mantidas em área de cerca de "
 "6 mil quilômetros quadrados.")
a["corpo"].insert(0, ATU)
a["subtitulo"] = ("Atualização deste domingo (13): quatro sobreviventes internados "
 "sem risco de morrer, três em fisioterapia e um na UTI; buscas pelos 15 "
 "desaparecidos continuam em área de 6 mil km²")
a["resumo"] = a["subtitulo"][:160]
a["fonte_nome"] = ("O Bairrista, com informações do Hospital Tramandaí e da "
 "Marinha do Brasil")
a["fonte_url"] = ("https://obairrista.news/materia/tramandai-sobrevivente-do-"
 "alalunga-v-morre-na-uti-e-marinha-mantem-buscas-por-15-45082d")

gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")
print("registros", len(artigos))
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def narrar(rec_, destino_nome, trocas):
    slug_ = rec_["slug"]
    texto = (rec_["titulo"] + ". " + " ".join(rec_["corpo"])).replace("Maikon", "Máikon")
    for k, v in trocas: texto = texto.replace(k, v)
    bruto = BASE / "audios" / f".bruto-{destino_nome}.mp3"
    destino = BASE / "audios" / f"{destino_nome}.mp3"
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"],
                       input=texto, capture_output=True, text=True, timeout=600)
    print("TTS", destino_nome, x.returncode, x.stderr[:200], flush=True)
    assert x.returncode == 0 and bruto.exists()
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    print(y.stdout.strip(), y.stderr[:200], flush=True); assert y.returncode == 0
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    home[slug_] = {"seconds": round(dur, 2), "src": f"/audios/{destino_nome}.mp3"}
    html = gp.render_artigo(rec_, artigos)
    if destino_nome != slug_:
        html = html.replace(f'content="/audios/{slug_}.mp3"',
                            f'content="/audios/{destino_nome}.mp3"')
    assert html.count('name="portal:audio"') == 1 and f"{destino_nome}.mp3" in html
    (BASE / "noticias" / f"{slug_}.html").write_text(html, encoding="utf-8")
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)

narrar(rec, slug, [("193", "um nove três"), ("CBMRS", "Corpo de Bombeiros Militar do Rio Grande do Sul")])
narrar(a, a["slug"] + "-v2", [("hr18:00", "às 18 horas"), ("10h40", "10 horas e 40 minutos"),
                              ("km²", "quilômetros quadrados"), ("FAB", "Força Aérea Brasileira")])
assert "Atualização — 13/12/2026 hr18:00" in (BASE / "noticias" / f"{a['slug']}.html").read_text(encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("CONCLUIDO")
