#!/usr/bin/env python3
"""Edição 19h de 16/12/2026. Sincronizada com a main (noticias.json,
feed.xml, home-audio.json, sitemap.xml e instagram/rotina-log.md iguais
à main; LOG-MESTRE-PORTAL.md, sitemap-news.xml e ORDEM-MESTRE-EDITORIAL.md
sincronizados da main antes da edição; colunas.json local difere e não é
tocado). Varredura dos 17 municípios, Sombrio e Balneário Gaivota
primeiro: sem fato novo verificado em Sombrio/Gaivota nesta hora além do
já publicado/coletado (pauta de drenagem localizada é da comunidade do
Sombrio, em Tubarão, fora da cobertura). Entram os itens 255 e 256 da
coleta das 18:21, conferidos nas fontes: três prisões preventivas por
descumprimento de medidas protetivas (Destaque SC/Polícia Civil) e a
história de Araranguá na série SCTraz de A a Z, que chega a Balneário
Gaivota nesta sexta (18) e a Sombrio em 23/01/2027. Capas foto-realistas
inéditas conferidas visualmente. Fonte citada em texto, sem link
clicável (ordem de 16/12)."""
import importlib.util, json, subprocess, re
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 308, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(raw, nome):
    destino = BASE / "images" / nome
    if destino.exists(): print("capa existe", nome); return nome
    im = Image.open(BASE / "capas-raw-1900-20261216" / raw).convert("RGB")
    im = im.resize((1200, 800), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q, method=6)
        if destino.stat().st_size <= 120_000: break
    print("capa", nome, destino.stat().st_size, "q", q, flush=True)
    return nome

MATERIAS = [
 {
  "slug": "tres-presos-descumprir-medidas-protetivas-ararangua-jacinto-machado",
  "titulo": "Três homens são presos preventivamente por descumprir medidas protetivas no Sul de SC",
  "sub": "Prisões foram cumpridas nos dias 10 e 11 de dezembro após investigações da DPCAMI de Araranguá; a mais recente, em Jacinto Machado, envolve um homem de 44 anos",
  "cidade": "Araranguá", "cidade_key": "ararangua",
  "cidades_keys": ["ararangua", "jacinto-machado"],
  "categoria": "Polícia", "categoria_key": "policia", "ordem": 189,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-2927704b-3aca-4369-8555-c4f6ca3258e8.webp",
              "delegacia-conducao-preso-entardecer-20261216.webp"),
  "alt": "Policiais conduzindo um homem algemado, de costas, em direção à entrada de um prédio público ao entardecer",
  "fonte_nome": "Destaque SC (12/12/2026), com informações da Polícia Civil",
  "fonte_url": "",
  "voz": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "Três homens foram presos preventivamente nos dias 10 e 11 de dezembro por descumprimento de medidas protetivas de urgência, após investigações da Delegacia de Proteção à Criança, Adolescente, Mulher e Idoso (DPCAMI) de Araranguá. As prisões fazem parte da Operação Polícia Civil Por Elas.",
   "A prisão mais recente foi cumprida na tarde de sexta-feira (11), em Jacinto Machado, contra um homem de 44 anos investigado por perseguir, ameaçar de morte e descumprir repetidamente ordens judiciais em favor da ex-companheira e de familiares dela. Segundo a Polícia Civil, ele também teria ameaçado incendiar a residência da vítima.",
   "A prisão preventiva foi determinada pelo Poder Judiciário após representação da delegada titular da DPCAMI. Durante o cumprimento do mandado, o investigado tentou fugir e resistiu à prisão, mas foi contido pelos policiais e encaminhado ao Presídio Regional de Araranguá.",
   "De acordo com as autoridades, as três prisões decorrem de representações da autoridade policial para garantir a integridade das vítimas e o cumprimento das medidas protetivas. Os três são investigados e foram presos preventivamente; não há condenação.",
   "Com o encerramento das diligências e o cumprimento dos mandados, a delegacia tem o prazo legal de dez dias para concluir os inquéritos policiais e remetê-los ao Ministério Público e ao Judiciário.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Destaque SC e da Polícia Civil. Narração: repórter do Portal LivreSom."]},
 {
  "slug": "ararangua-cidade-das-avenidas-historia-sctraz-gaivota-sexta-sombrio-janeiro",
  "titulo": "Araranguá, a Cidade das Avenidas que já foi mãe de Criciúma, ganha capítulo em série de histórias do Sul",
  "sub": "Coluna SCTraz de A a Z liberou nesta quarta (16) o capítulo de Araranguá; a série chega a Balneário Gaivota nesta sexta (18) e a Sombrio em 23 de janeiro",
  "cidade": "Araranguá", "cidade_key": "ararangua",
  "cidades_keys": ["ararangua", "gaivota", "sombrio"],
  "categoria": "Curiosidades", "categoria_key": "curiosidades", "ordem": 188,
  "img": capa("media-generation-foto-jornal-stica-foto-realist-0-4b002b8d-3a22-49fe-acc9-b6eea3024a01.webp",
              "avenida-larga-rio-farol-litoral-sul-20261216.webp"),
  "alt": "Vista aérea de avenida larga e arborizada em cidade do litoral sul catarinense, com rio e morro com farol ao fundo",
  "fonte_nome": "Portal SCTRAZ, coluna SCTraz de A a Z (16/12/2026)",
  "fonte_url": "",
  "voz": "avocado_v2:vd3_qvd_04433",
  "corpo": [
   "Araranguá é a cidade da vez na coluna SCTraz de A a Z, série que publica uma história por dia, sempre às 10h, em ordem alfabética das 46 cidades da cobertura do Portal SCTRAZ, nos municípios da AMUREL, da AMREC, da AMESC e de Garopaba. O capítulo de Araranguá foi liberado nesta quarta-feira (16).",
   "Conhecida como Cidade das Avenidas e Rainha do Sul Catarinense, Araranguá carrega uma história que ajuda a explicar a formação de todo o Extremo Sul. Do seu território original nasceram várias cidades da região: Criciúma se emancipou em 1925, depois vieram Turvo, em 1948, Sombrio, em 1953, Maracajá, em 1967, e Balneário Arroio do Silva, nos anos 1990.",
   "O apelido de Cidade das Avenidas nasceu de um desenho: em 1º de setembro de 1886, o engenheiro Antônio Lopes de Mesquita entregou a planta da futura cidade, com avenidas e ruas largas, simétricas e retilíneas, pensadas numa época de carroças e carros de bois. O traçado causou estranheza na época e virou exemplo de planejamento.",
   "Hoje, com 71.922 habitantes pelo Censo 2022 do IBGE, Araranguá é polo de comércio e serviços do Extremo Sul, cortada pelo rio que lhe dá o nome e pela BR-101. No litoral, o Balneário Morro dos Conventos reúne praia, dunas de areia branca, furnas, penhasco com mirante e o farol da Marinha, construído em 1953.",
   "A série segue em ordem alfabética e chega às cidades da casa nos próximos capítulos: Balneário Arroio do Silva nesta quinta-feira (17), Balneário Gaivota nesta sexta-feira (18), às 10h, e Sombrio em 23 de janeiro de 2027, também às 10h. Jacinto Machado entra em 1º de janeiro, Maracajá em 5 de janeiro, Passo de Torres em 11 de janeiro e Turvo em 28 de janeiro.",
   "Por Maikon Cristian — Portal LivreSom, com informações do Portal SCTRAZ. Narração: repórter do Portal LivreSom."]},
]

novas = []
for m in MATERIAS:
    novas.append({"slug": m["slug"], "titulo": m["titulo"], "subtitulo": m["sub"],
        "resumo": m["sub"][:160], "cidade": m["cidade"], "cidade_key": m["cidade_key"],
        "categoria": m["categoria"], "categoria_key": m["categoria_key"],
        "data": "2026-12-16", "hora": "19:00", "imagem": m["img"], "img_w": 1200, "img_h": 800,
        "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
        "fonte_nome": m["fonte_nome"], "fonte_url": m["fonte_url"],
        "destaque": False, "secao": "grid", "ordem": m["ordem"], "img_alt": m["alt"],
        "cidades_keys": m["cidades_keys"],
        "label": f"{m['categoria']} · {m['cidade']} · 16/12, 19:00",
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
print("OK edicao 19h")
