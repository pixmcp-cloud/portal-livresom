#!/usr/bin/env python3
"""Edição 22h 13/12/2026: IMA recolhe 5.801 pneus inservíveis na AMESC em 2026
(Araranguá 3.190, Santa Rosa do Sul 2.611) — item 166 da coleta, fonte oficial IMA SC
conferida na página. Voz Saúde: Peculiar Root."""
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

slug = "ima-recolhe-5801-pneus-inserviveis-amesc-ararangua-santa-rosa-do-sul-2026"
titulo = ("IMA recolhe 5.801 pneus inservíveis na AMESC em 2026; "
          "Araranguá lidera com 3.190 unidades")
sub = ("Balanço do Programa Penso, Logo Destino: Santa Rosa do Sul somou 2.611 pneus "
       "e, nas regiões AMREC e AMESC, foram 17.455 unidades retiradas de circulação")
rec = {"slug": slug, "titulo": titulo, "subtitulo": sub,
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-13", "hora": "22:00", "resumo": sub[:160],
 "imagem": "ima-pneus-inserviveis-amesc-ararangua-santa-rosa.webp", "img_w": 1024, "img_h": 768,
 "imagem_credito": "Foto: IMA SC / Divulgação", "imagem_tipo": "real",
 "corpo": [
  "O Instituto do Meio Ambiente de Santa Catarina (IMA) recolheu 5.801 pneus inservíveis em 2026 nos municípios da AMESC atendidos pela Regional Araranguá, segundo balanço divulgado pelo órgão. Foram 118.620 quilos de material retirado de circulação: Araranguá lidera, com 3.190 pneus (81.920 quilos) em quatro coletas, seguida por Santa Rosa do Sul, com 2.611 unidades (36.700 quilos) em três coletas.",
  "Somando as regiões da AMREC e da AMESC, a Coordenadoria Regional do Meio Ambiente (CODAM) de Criciúma registrou 17.455 pneus recolhidos ao longo de 2026, o equivalente a 332,08 toneladas, em 18 operações de coleta. Na Regional Criciúma foram 11.654 unidades, das quais 6.994 só no município de Criciúma. As coletas abrangeram pneus de bicicletas, motocicletas, carros, caminhonetes, caminhões, ônibus e máquinas.",
  "A ação faz parte do Programa Penso, Logo Destino, executado pelo IMA em parceria com a Secretaria de Estado da Saúde, por meio da Diretoria de Vigilância Epidemiológica (DIVE). Além de dar destinação ambientalmente adequada ao resíduo, o recolhimento elimina possíveis criadouros do mosquito Aedes aegypti, transmissor da dengue, da zika e da chikungunya: pneus descartados em terrenos baldios, rios e encostas acumulam água parada e viram foco do mosquito.",
  "“Esse resultado também é fruto da articulação do Governo do Estado, que integra ações das áreas de Defesa Civil, Saúde e Meio Ambiente. Essa atuação conjunta fortalece as iniciativas nos municípios, amplia os resultados da logística reversa e contribui para a proteção ambiental e da saúde pública”, destacou Ibanez Anibal Zanette, coordenador da CODAM de Criciúma, no balanço do IMA.",
  "Em todo o estado, o programa recolheu 136.820 pneus em 2026, correspondentes a 1.980,6 toneladas, em 80 municípios catarinenses. Para o morador, a orientação continua a mesma: pneu sem uso não vai para o terreno baldio nem para o rio — deve ser entregue nos pontos de coleta do município, que encaminham o material para a destinação correta.",
  "Por Maikon Cristian — Portal LivreSom, com informações do IMA SC. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "IMA SC",
 "fonte_url": "https://www.ima.sc.gov.br/ima-recolhe-mais-de-174-mil-pneus-inserviveis-nas-regioes-da-amrec-e-amesc-por-meio-do-programa-penso-logo-destino/",
 "destaque": False, "secao": "grid", "ordem": 95,
 "img_alt": "Pilha de pneus inservíveis recolhidos em galpão, com trabalhadores carregando caminhão ao fundo",
 "cidades_keys": ["ararangua", "santa-rosa-do-sul", "criciuma"],
 "label": "Saúde · Araranguá · 13/12, 22:00",
 "data_cat": "", "data_city": ""}

assert slug not in by
artigos = [alpha, rec] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos))
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def narrar(rec_, voz, trocas):
    slug_ = rec_["slug"]
    texto = (rec_["titulo"] + ". " + " ".join(rec_["corpo"])).replace("Maikon", "Máikon")
    for k, v in trocas: texto = texto.replace(k, v)
    bruto = BASE / "audios" / f".bruto-{slug_}.mp3"
    destino = BASE / "audios" / f"{slug_}.mp3"
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=600)
    print("TTS", slug_, x.returncode, x.stderr[:200], flush=True)
    assert x.returncode == 0 and bruto.exists()
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    print(y.stdout.strip(), y.stderr[:200], flush=True); assert y.returncode == 0
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    home[slug_] = {"seconds": round(dur, 2), "src": f"/audios/{slug_}.mp3"}
    html = gp.render_artigo(rec_, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{slug_}.mp3" in html
    (BASE / "noticias" / f"{slug_}.html").write_text(html, encoding="utf-8")
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)

narrar(rec, "avocado_v2:qvd_03311",
       [("(IMA)", ""), ("IMA SC", "Instituto do Meio Ambiente de Santa Catarina"),
        ("AMESC", "Amesc"), ("AMREC", "Amrec"), ("(CODAM)", ""), ("CODAM", "coordenadoria regional"),
        ("(DIVE)", ""), ("Aedes aegypti", "aédes egípti"), ("Ibanez Anibal Zanette", "Ibanez Aníbal Zanete")])

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("CONCLUIDO")
