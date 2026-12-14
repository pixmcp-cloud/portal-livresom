#!/usr/bin/env python3
"""Edição 12h 14/12/2026: (1) nova — SC-447 bloqueio total na terça (15)
na ponte sobre o Rio Sangradouro (item 188, Santa Catarina em Pauta
conferido); (2) atualização sem duplicar — INMET eleva terça (15) a
aviso laranja em Sombrio/Gaivota + Defesa Civil 10:10 (item 189),
atualizando a matéria das 06h preservando slug/data. Vozes: Trânsito e
Clima."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 232, len(artigos)
for a in artigos: a["destaque"] = False
alpha["destaque"] = True

def processar(raw, img_nome):
    im = Image.open(raw).convert("RGB")
    w, h = im.size; alvo = 3/2
    if w/h > alvo:
        nw = int(h*alvo); im = im.crop(((w-nw)//2, 0, (w-nw)//2+nw, h))
    else:
        nh = int(w/alvo); im = im.crop((0, (h-nh)//2, w, (h-nh)//2+nh))
    im = im.resize((1200, 800))
    for q in (82, 76, 70, 64, 58, 52):
        im.save(BASE / "images" / img_nome, "WEBP", quality=q)
        if (BASE / "images" / img_nome).stat().st_size <= 120_000: break
    print("imagem", img_nome, (BASE / "images" / img_nome).stat().st_size, "q", q, flush=True)

img1 = "sc-447-bloqueio-ponte-rio-sangradouro-passarela.webp"
processar(BASE / "images/media-generation-raw-sc447-passarela-12h-0-d73a3fab-59c5-43a2-a69b-98b60a28526b.webp", img1)

slug1 = "sc-447-bloqueio-total-terca-15-dezembro-ponte-rio-sangradouro"
titulo1 = ("SC-447 terá bloqueio total na terça-feira (15) na ponte sobre o "
           "Rio Sangradouro, entre Arroio do Silva e Araranguá")
sub1 = ("Interdição nos dois sentidos das 9h30 às 10h30 e das 14h30 às 15h30 "
        "para a instalação da passarela metálica; fora desses horários, "
        "trânsito em Pare e Siga")
rec1 = {"slug": slug1, "titulo": titulo1, "subtitulo": sub1,
 "cidade": "Balneário Arroio do Silva", "cidade_key": "arroio-do-silva",
 "categoria": "Trânsito", "categoria_key": "transito",
 "data": "2026-12-14", "hora": "12:00", "resumo": sub1[:160],
 "imagem": img1, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "⏳ Validade deste aviso: terça-feira, 15/12/2026, com bloqueios das 9h30 às 10h30 e das 14h30 às 15h30 (empresa responsável pelos serviços, via Santa Catarina em Pauta). Depois disso, considere encerrado e confira a atualização mais recente.",
  "Quem usa a SC-447 entre Balneário Arroio do Silva e Araranguá precisa programar a viagem nesta terça-feira (15). A rodovia terá interrupção total do tráfego nos dois sentidos na altura da ponte sobre o Rio Sangradouro, para a instalação de uma passarela metálica destinada à travessia de pedestres e ciclistas.",
  "O bloqueio total ocorrerá em dois períodos: das 9h30 às 10h30, pela manhã, e das 14h30 às 15h30, à tarde. Durante esses intervalos, nenhuma das pistas estará liberada para a circulação de veículos no trecho da ponte.",
  "Nos demais horários do dia, o trânsito funcionará no sistema Pare e Siga, com bandeirinhas orientando a passagem dos veículos nos dois sentidos. A recomendação é programar os deslocamentos com antecedência e, se possível, evitar o trecho nos horários de interdição, segundo a empresa responsável pelos serviços.",
  "A passarela vai dar travessia própria a quem cruza a ponte a pé ou de bicicleta, separando pedestres e ciclistas do fluxo de veículos na ligação entre os dois municípios.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Santa Catarina em Pauta. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Santa Catarina em Pauta (14/12/2026), com informações da empresa responsável pelos serviços",
 "fonte_url": "https://www.santacatarinaempauta.com.br/2026/12/14/trecho-da-sc-447-entre-ararangua-e-arroio-do-silva-sera-totalmente-bloqueado-nesta-terca-feira/",
 "destaque": False, "secao": "grid", "ordem": 111,
 "img_alt": "Guindaste instala passarela metálica ao lado de ponte sobre rio no litoral sul catarinense, com cones e bandeirinha organizando o trânsito",
 "cidades_keys": ["arroio-do-silva", "ararangua"],
 "label": "Trânsito · Balneário Arroio do Silva · 14/12, 12:00",
 "data_cat": "", "data_city": ""}

# --- atualização INMET terça: laranja (item 189), sem duplicar ---
slug2 = "inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota"
rec2 = next(a for a in artigos if a["slug"] == slug2)
rec2["titulo"] = ("INMET eleva para laranja o aviso de tempestade de terça-feira "
                  "(15) em Sombrio, Balneário Gaivota e toda Santa Catarina")
rec2["subtitulo"] = ("Aviso de perigo vale até as 23h59 de terça, com chuva de até "
                     "100 mm no dia, ventos de 60 a 100 km/h e granizo; Defesa "
                     "Civil mantém temporais até a madrugada de terça")
rec2["resumo"] = rec2["subtitulo"][:160]
rec2["corpo"] = [
 "⏳ Validade deste alerta: terça-feira, 15/12/2026, até as 23h59 (INMET). Depois disso, considere encerrado e confira a atualização mais recente.",
 "Atualização — 14/12/2026 hr12:00: o Instituto Nacional de Meteorologia (INMET) elevou para laranja, o grau de perigo, o aviso de tempestade desta terça-feira (15) para Sombrio, Balneário Gaivota e os demais municípios da região. O aviso, publicado na noite de domingo (13), vale até as 23h59 de terça e cobre 872 municípios do Paraná, de Santa Catarina, de São Paulo e de Mato Grosso do Sul, com Sombrio e Balneário Gaivota na área de abrangência.",
 "No aviso laranja, a previsão é de chuva entre 30 e 60 milímetros por hora ou de 50 a 100 milímetros ao longo do dia, ventos intensos de 60 a 100 quilômetros por hora e queda de granizo. Segundo o INMET, há risco de corte de energia elétrica, estragos em plantações, queda de árvores e alagamentos. O aviso substitui, para a terça-feira, o grau amarelo divulgado anteriormente para o mesmo dia.",
 "A Defesa Civil de Santa Catarina também atualizou, nesta segunda-feira (14) às 10h10, a Atenção Meteorológica nº 221/2026, elaborada pelos meteorologistas Fernando Rafael e Pedro Souza. Entre esta segunda e a madrugada de terça, o tempo segue instável no estado, com temporais acompanhados de raios, chuva pontualmente intensa, fortes rajadas de vento e eventual queda de granizo, avançando ao Litoral ao longo do dia. Nas áreas em laranja do mapa oficial, o risco é alto para destelhamentos, danos na rede elétrica, queda de galhos e árvores, alagamentos e enxurradas pontuais; nas áreas em amarelo, o risco é moderado.",
 "A recomendação oficial em caso de rajadas de vento é não se abrigar debaixo de árvores, por causa do risco de queda e de descargas elétricas, e não estacionar veículos perto de torres de transmissão e placas de propaganda. Durante os temporais, busque um local abrigado, longe de janelas e de objetos que possam ser arremessados, e nunca atravesse ruas alagadas. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
 "Por Maikon Cristian — Portal LivreSom, com informações do INMET e da Defesa Civil de Santa Catarina. Narração: repórter do Portal LivreSom."]
rec2["fonte_nome"] = ("INMET (aviso laranja de 15/12/2026, publicado em 13/12/2026 às 21h, "
                      "via RadarAlerta) e Defesa Civil de Santa Catarina "
                      "(Atenção Meteorológica nº 221/2026, atualizada em 14/12/2026 às 10h10)")
rec2["fonte_url"] = "https://www.defesacivil.sc.gov.br/2026/12/14/atualizacao-atencao-meteorologica-sdc-sc-14-12-1020-temporais-e-chuva-pontualmente-intensa-entre-a-segunda-14-e-a-madrugada-de-terca-feira-15/"

assert slug1 not in {a["slug"] for a in artigos}
artigos = [alpha, rec1] + artigos[1:]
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

# nova (Trânsito) + atualização (Clima, áudio -v2)
dur = tts((rec1["titulo"] + ". " + " ".join(rec1["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:melody", BASE / "audios" / f"{slug1}.mp3")
home[slug1] = {"seconds": round(dur, 2), "src": f"/audios/{slug1}.mp3"}
html = gp.render_artigo(rec1, artigos)
assert html.count('name="portal:audio"') == 1 and f"{slug1}.mp3" in html
(BASE / "noticias" / f"{slug1}.html").write_text(html, encoding="utf-8")

dur = tts((rec2["titulo"] + ". " + " ".join(rec2["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723", BASE / "audios" / f"{slug2}-v2.mp3")
home[slug2] = {"seconds": round(dur, 2), "src": f"/audios/{slug2}-v2.mp3"}
html = gp.render_artigo(rec2, artigos)
html = html.replace(f"/audios/{slug2}.mp3", f"/audios/{slug2}-v2.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slug2}-v2.mp3" in html
(BASE / "noticias" / f"{slug2}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# sitemaps (render_* retornam a string)
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 12h")
