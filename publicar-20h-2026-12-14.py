#!/usr/bin/env python3
"""Edição 20h 14/12/2026: homicídio Balneário Arroio do Silva (item 203,
Vitrine do Sul/PM 14/12 18h50) + mudanças de paróquias da Diocese de
Criciúma com Passo de Torres, Jacinto Machado e Morro Grande
(Vitrine do Sul 14/12 15h56)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 247, len(artigos)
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
    for q in (82, 76, 70, 64, 58, 52, 46):
        im.save(destino, "WEBP", quality=q)
        if destino.stat().st_size <= 120_000: break
    print(nome, destino.stat().st_size, "q", q, flush=True)

capa("/tmp/portal-20h/media-generation-capa-arroio-homicidio-20h-0-d343abee-7e8b-4337-a138-c68c3524b045.jpg",
     "arroio-do-silva-homicidio-policia-militar-2026.webp")
capa("/tmp/portal-20h/media-generation-capa-diocese-paroquias-20h-0-f70be40d-af43-4116-a1c1-7be39b69273e.jpg",
     "diocese-criciuma-paroquias-2027-igreja.webp")

r1 = {"slug": "homem-morto-tiros-arroio-do-silva-outro-ferido-segunda",
 "titulo": "Homem de 25 anos é morto a tiros em Balneário Arroio do Silva; outro, de 35, fica ferido",
 "subtitulo": "Ocorrência foi registrada por volta das 16h20 desta segunda-feira (14); ferido foi encaminhado ao hospital e o homicídio está sob investigação, segundo a Polícia Militar",
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-14", "hora": "20:00",
 "resumo": "Ocorrência foi registrada por volta das 16h20 desta segunda-feira (14); ferido foi levado ao hospital e o homicídio está sob investigação"[:160],
 "imagem": "arroio-do-silva-homicidio-policia-militar-2026.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "Um homem de 25 anos foi morto a tiros na tarde desta segunda-feira (14) em Balneário Arroio do Silva. A ocorrência foi registrada por volta das 16h20 e deixou outro homem, de 35 anos, ferido.",
  "Segundo a Polícia Militar, o ferido foi encaminhado ao hospital. O homicídio está sob investigação, e as equipes da PM ainda realizavam diligências no momento da divulgação das informações, no início da noite desta segunda.",
  "O Portal LivreSom atualizará esta matéria assim que a Polícia Militar ou a Polícia Civil divulgarem novas informações sobre o caso.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Militar, via Vitrine do Sul. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Vitrine do Sul, com informações da Polícia Militar (14/12/2026)",
 "fonte_url": "https://www.vitrinedosul.com.br/noticia/6465/homem-e-morto-a-tiros-e-outro-fica-ferido-em-balneario-arroio-do-silva-cn-66830",
 "destaque": False, "secao": "grid", "ordem": 127,
 "img_alt": "Viatura da Polícia Militar com giroflex ligado em rua isolada por fita amarela em cidade litorânea, no fim da tarde",
 "cidades_keys": ["arroio-do-silva"],
 "label": "Polícia · Balneário Arroio do Silva · 14/12, 20:00", "data_cat": "", "data_city": ""}

r2 = {"slug": "diocese-criciuma-mudancas-paroquias-2027-passo-jacinto-morro-grande",
 "titulo": "Diocese de Criciúma anuncia mudanças em paróquias para 2027, com trocas em Passo de Torres, Jacinto Machado e Morro Grande",
 "subtitulo": "Bispo Dom Jacinto Inacio Flach anunciou as transferências nesta segunda-feira (14); datas das posses e apresentações ainda serão divulgadas",
 "cidade": "Passo de Torres", "cidade_key": "passo-de-torres",
 "categoria": "Comunidade", "categoria_key": "comunidade",
 "data": "2026-12-14", "hora": "20:00",
 "resumo": "Transferências anunciadas pelo bispo Dom Jacinto Inacio Flach alcançam Passo de Torres, Jacinto Machado e Morro Grande; posses ainda sem data"[:160],
 "imagem": "diocese-criciuma-paroquias-2027-igreja.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "A Diocese de Criciúma anunciou nesta segunda-feira (14) mudanças nas paróquias para 2027. Segundo o comunicado do bispo Dom Jacinto Inacio Flach, as transferências buscam atender às necessidades pastorais e espirituais das comunidades. As datas das posses e das apresentações ainda serão divulgadas.",
  "Em Passo de Torres, o padre Thiago De Moliner Eufrásio assumirá a Paróquia Nossa Senhora dos Navegantes. O atual pároco, Anderson Cardoso Costa, seguirá em missão para Nova Jersey, nos Estados Unidos.",
  "Também haverá troca entre Jacinto Machado e Morro Grande: Eduardo da Silva Martins sairá de Jacinto Machado para assumir a Paróquia Santa Cruz, em Morro Grande, enquanto Matheus Spézia de Oliveira fará o caminho inverso e será vigário da Paróquia Santa Terezinha, em Jacinto Machado.",
  "O comunicado prevê ainda transferências em Cocal do Sul, Içara, Urussanga e Lauro Müller, e confirma como párocos dois sacerdotes que já administram suas comunidades: Guilherme Menegazzi Barbosa, na Paróquia São Paulo Apóstolo, em Criciúma, e Daniel Zilli Da Rolt, na Paróquia São Roque, em Morro da Fumaça.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Diocese de Criciúma, via Vitrine do Sul. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Vitrine do Sul, com informações da Diocese de Criciúma (14/12/2026)",
 "fonte_url": "https://www.vitrinedosul.com.br/noticia/6438/diocese-de-criciuma-anuncia-mudancas-em-paroquias-do-sul-de-sc-para-2027-cn-66274",
 "destaque": False, "secao": "grid", "ordem": 126,
 "img_alt": "Fiéis em frente a igreja católica branca com torre sineira em praça de cidade pequena, no fim da tarde",
 "cidades_keys": ["passo-de-torres", "jacinto-machado", "morro-grande"],
 "label": "Comunidade · Passo de Torres · 14/12, 20:00", "data_cat": "", "data_city": ""}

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

for r in (r1, r2):
    dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
              "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{r['slug']}.mp3")
    home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
    html = gp.render_artigo(r, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
    (BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 20h")
