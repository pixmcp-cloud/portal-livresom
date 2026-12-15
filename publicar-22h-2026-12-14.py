#!/usr/bin/env python3
"""Edição 22h 14/12/2026: itens 207 (Araranguá, PM oficial) e 208
(Torres, Simers) da coleta, conferidos nas fontes. Item 209 (CISAMESC)
segurado: pauta da assembleia ainda não confirmada. Criciúma segue
segurada pela meta 50/10/40."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 250, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def capa(src, nome):
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 3/2
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x, 0, x+nw, h))
    else:
        nh = int(w/alvo); y = (h-nh)//2; im = im.crop((0, y, w, y+nh))
    im = im.resize((1200, 800))
    destino = BASE / "images" / nome
    assert not destino.exists(), destino
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q)
        if destino.stat().st_size <= 120_000: break
    print(nome, destino.stat().st_size, "q", q, flush=True)

capa("/tmp/portal-22h/pm-ararangua.jpg",
     "ararangua-vila-samaria-revolveres-apreendidos-pm-2026.webp")
capa("/tmp/portal-22h/media-generation-capa-hospital-torres-mediacao-0-4bd89832-c592-4b0d-a8be-971043721fae.webp",
     "torres-hospital-navegantes-mediacao-ibsaude-medicos-2026.webp")

r1 = {"slug": "jovem-preso-dupla-tentativa-homicidio-vila-samaria-ararangua",
 "titulo": "Jovem de 19 anos é preso por dupla tentativa de homicídio na Vila Samaria, em Araranguá",
 "subtitulo": "Dois homens, de 20 e 24 anos, pediam socorro perto de uma instituição de ensino no centro, por volta das 11h30 desta segunda-feira (14); dois revólveres calibre .38 foram apreendidos na casa do suspeito, informou a Polícia Militar",
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-14", "hora": "22:00",
 "resumo": "Suspeito de 19 anos preso em flagrante em Araranguá; irmão de 17 anos tinha mandado de apreensão ativo e dois revólveres foram apreendidos"[:160],
 "imagem": "ararangua-vila-samaria-revolveres-apreendidos-pm-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Foto: Polícia Militar de Santa Catarina / 19º BPM", "imagem_tipo": "real",
 "corpo": [
  "Um jovem de 19 anos foi preso em flagrante nesta segunda-feira (14) por tentativa de homicídio contra dois homens na comunidade Vila Samaria, em Araranguá. A prisão foi feita pela Polícia Militar, por meio do 19º Batalhão, em diligências realizadas com a Polícia Civil.",
  "Por volta das 11h30, a PM foi acionada para atender uma ocorrência em que dois homens pediam socorro perto de uma instituição de ensino, na área central da cidade. No local, os policiais constataram que as vítimas, de 20 e 24 anos, haviam sofrido uma tentativa de homicídio. Elas relataram que entraram na comunidade e foram surpreendidas pela ação criminosa.",
  "O suspeito foi identificado e preso dentro da própria residência, perto do local do fato. No imóvel também estava um adolescente de 17 anos, irmão dele, com um mandado de apreensão ativo. Na lixeira do banheiro, os policiais encontraram dois revólveres calibre .38, cada um com seis munições deflagradas; uma das armas estava com a numeração suprimida.",
  "Os dois foram conduzidos à central de flagrantes, junto com as armas apreendidas, para os procedimentos cabíveis. O jovem responde ao caso com presunção de inocência, até eventual decisão da Justiça.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar de Santa Catarina, 19º BPM. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Polícia Militar de Santa Catarina — 19º BPM (14/12/2026)",
 "fonte_url": "https://pm.sc.gov.br/19bpm/noticias/jovem-e-preso-por-dupla-tentativa-de-homicidio-e-posse-ilegal-de-arma-de-fogo-em-ararangua",
 "destaque": False, "secao": "grid", "ordem": 130,
 "img_alt": "Dois revólveres apreendidos sobre mesa, com munições deflagradas alinhadas e faixa da Polícia Militar de Santa Catarina ao fundo",
 "cidades_keys": ["ararangua"],
 "label": "Polícia · Araranguá · 14/12, 22:00", "data_cat": "", "data_city": ""}

r2 = {"slug": "torres-mediacao-trt-ibsaude-passivo-5-milhoes-medicos-hospital",
 "titulo": "Mediação no TRT: IBSaúde aponta passivo de cerca de R$ 5 milhões com médicos do Hospital de Torres",
 "subtitulo": "Primeira audiência pedida pelo Simers ocorreu nesta segunda-feira (14); empresas e instituto têm até 18 de dezembro para apresentar a lista de médicos e valores, e nova conciliação ficou para fevereiro",
 "cidade": "Torres", "cidade_key": "torres",
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-14", "hora": "22:00",
 "resumo": "IBSaúde reconheceu dívida de cerca de R$ 5 milhões com empresas de escalas e médicos do Hospital Nossa Senhora dos Navegantes, em Torres"[:160],
 "imagem": "torres-hospital-navegantes-mediacao-ibsaude-medicos-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "O Instituto Brasileiro de Saúde, o IBSaúde, apontou um passivo de cerca de R$ 5 milhões devido às empresas responsáveis pelas escalas e aos médicos contratados como pessoa jurídica que atuaram no Hospital Nossa Senhora dos Navegantes, em Torres. O valor foi apresentado nesta segunda-feira (14), na primeira mediação no Tribunal Regional do Trabalho, pedida pelo Sindicato Médico do Rio Grande do Sul, o Simers.",
  "A conselheira Lúcia Osório representou o Simers na audiência, acompanhada das assessorias jurídica e de relações governamentais. Também participaram as empresas terceirizadas contratadas pelo IBSaúde para administrar os serviços médicos e um representante do Instituto Maria Schmitt, o IMAS, atual gestor do hospital.",
  "A representante da Secretaria Estadual da Saúde afirmou que o governo não tem pendência de repasse ao IBSaúde nem ao IMAS. O hospital está sob intervenção judicial desde outubro, determinada a pedido do Ministério Público. Segundo o Simers, a atuação do sindicato em Torres começou no início de 2025, diante dos atrasos nos pagamentos aos médicos, e ajudou a embasar a ação do Ministério Público.",
  "Ficou acordado que as empresas e o IBSaúde apresentam, até 18 de dezembro, a relação individualizada dos médicos e dos respectivos valores pendentes. Uma nova conciliação foi marcada para fevereiro, após o recesso forense; até lá, o instituto deve apresentar uma proposta concreta de quitação dos valores em aberto.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Simers. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Simers — Sindicato Médico do Rio Grande do Sul (14/12/2026)",
 "fonte_url": "https://www.simers.org.br/noticia/torres--simers-participa-de-mediacao-no-trt-sobre-dividas-do-ibsaude-e-terceirizadas-do-hnsn-com-medicos",
 "destaque": False, "secao": "grid", "ordem": 129,
 "img_alt": "Profissionais de saúde de jaleco de costas chegando à entrada de hospital geral em cidade litorânea, com van branca estacionada e rua molhada",
 "cidades_keys": ["torres"],
 "label": "Saúde · Torres · 14/12, 22:00", "data_cat": "", "data_city": ""}

slugs = {a["slug"] for a in artigos}
assert r1["slug"] not in slugs and r2["slug"] not in slugs
artigos = [alpha, r1, r2] + artigos[1:]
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

for r, voz in [(r1, "avocado_v2:vdc_5723_pt_br_2324b424"),  # Polícia
               (r2, "avocado_v2:qvd_03311")]:               # Saúde
    dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
              voz, BASE / "audios" / f"{r['slug']}.mp3")
    home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
    html = gp.render_artigo(r, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
    (BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
import re
antes = (BASE / "sitemap.xml").read_text(encoding="utf-8")
bm = re.findall(r"  <url>\n    <loc>https://portal\.livresom\.com/brasil-e-mundo/[^<]+</loc>.*?\n  </url>\n", antes, re.S)
novo = gp.render_sitemap(artigos)
faltam = [b for b in bm if b.split("<loc>")[1].split("</loc>")[0] not in novo]
if faltam:
    novo = novo.replace("</urlset>", "".join(faltam) + "</urlset>")
    print("sitemap: preservadas", len(faltam), "entradas brasil-e-mundo")
(BASE / "sitemap.xml").write_text(novo, encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 22h")
