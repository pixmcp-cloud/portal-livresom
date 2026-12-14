#!/usr/bin/env python3
"""Edição 18h 14/12/2026: Energia do Natal CERSUL em Ermo + formatura
Bombeiro Mirim em Torres (item 201 da coleta)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 242, len(artigos)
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

processar(Path("/tmp/ermo-cersul.jpg"), "ermo-energia-do-natal-cersul-2026.webp")
processar(BASE/"images/media-generation-raw-bombeiro-mirim-torres-2026-0-9137a19a-b2a2-4890-95a7-7d36fe715b96.webp",
          "torres-bombeiro-mirim-formatura-2026.webp")

def rec(slug, titulo, subtitulo, cidade, ckey, cat, catkey, ordem, img, alt, corpo, fonte, url, credito, tipo):
    return {"slug": slug, "titulo": titulo, "subtitulo": subtitulo,
     "cidade": cidade, "cidade_key": ckey, "categoria": cat, "categoria_key": catkey,
     "data": "2026-12-14", "hora": "18:00", "resumo": subtitulo[:160],
     "imagem": img, "img_w": 1200, "img_h": 800,
     "imagem_credito": credito, "imagem_tipo": tipo,
     "corpo": corpo, "fonte_nome": fonte, "fonte_url": url,
     "destaque": False, "secao": "grid", "ordem": ordem, "img_alt": alt,
     "cidades_keys": [ckey],
     "label": f"{cat} · {cidade} · 14/12, 18:00", "data_cat": "", "data_city": ""}

r1 = rec("ermo-energia-do-natal-cersul-familias-sabado",
 "Energia do Natal da CERSUL reúne famílias em Ermo com caravana, brinquedos e presente para as crianças",
 "Quarta das cinco edições de 2026 foi realizada na tarde de sábado (12) e reuniu mais famílias do que no ano passado; encerramento será em Morro Grande, no dia 19",
 "Ermo", "ermo", "Eventos", "eventos", 122,
 "ermo-energia-do-natal-cersul-2026.webp",
 "Famílias e colaboradoras da CERSUL em ginásio de Ermo segurando faixas da Energia do Natal, com brinquedo inflável ao fundo",
 ["Ermo recebeu na tarde de sábado (12) mais uma edição do CERSUL e a Energia do Natal. A ação foi a quarta das cinco programadas pela cooperativa para 2026 e reuniu mais famílias do que a edição de 2025, em uma tarde de confraternização com a comunidade.",
  "A programação contou com a chegada da Caravana Cooperativista, com o Eletricista Noel, o Incrível Atom, o Vigilante CERSUL, a Banda de Natal e duendes circenses, além dos colaboradores da cooperativa no atendimento ao público.",
  "Para as crianças, a estrutura teve brinquedos gratuitos, algodão-doce, pipoca, refrigerante, água, pintura facial e esculturas de balões. Também foi entregue um kit de presente para as crianças de até 12 anos.",
  "O presidente da CERSUL, Andrei Magagnin, destacou que a iniciativa representa o compromisso da cooperativa com as comunidades onde está presente, promovendo convivência, integração e alegria entre as famílias.",
  "A programação de 2026 será encerrada no próximo sábado, 19 de dezembro, em Morro Grande, no Ginásio Hilário Crepaldi, concluindo o roteiro de cinco encontros nos municípios da área de atuação da cooperativa. O tema deste ano é “A energia que conecta pessoas”.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Assessoria de Comunicação da CERSUL, via Revista Cooperativa. Narração: repórter do Portal LivreSom."],
 "Revista Cooperativa / Assessoria de Comunicação da CERSUL (14/12/2026)",
 "https://www.revistacooperativa.com/post/cersul-e-a-energia-do-natal-reúne-famílias-em-ermo",
 "Foto: CERSUL / Divulgação", "real")

r2 = rec("torres-formatura-bombeiro-mirim-santa-rita-manoel-oliveira-carneiro",
 "Formatura do Projeto Bombeiro Mirim reúne alunos de duas escolas municipais de Torres",
 "Cerimônia na sede da 3ª Companhia do 9º Batalhão de Bombeiro Militar contou com o prefeito Delci Dimer, o vice André Pozzi e o novo comandante da companhia, Capitão Sanhudo",
 "Torres", "torres", "Educação", "educacao", 121,
 "torres-bombeiro-mirim-formatura-2026.webp",
 "Alunos de camiseta e boné vermelhos recebendo certificado de bombeiro militar em formatura dentro do quartel",
 ["A formatura de mais uma turma do Projeto Bombeiro Mirim reuniu estudantes das escolas municipais Santa Rita e Manoel Oliveira Carneiro, em Torres. A solenidade foi realizada na sede da 3ª Companhia do 9º Batalhão de Bombeiro Militar e contou com a presença do prefeito Delci Dimer, do vice-prefeito André Pozzi e do vereador Gimi.",
  "Também participaram o novo comandante da companhia, Capitão Sanhudo, representantes da rede municipal de ensino, familiares dos alunos e lideranças da comunidade.",
  "O Projeto Bombeiro Mirim é desenvolvido pelo Corpo de Bombeiros Militar do Rio Grande do Sul e é voltado a crianças e adolescentes de 11 a 14 anos. Em Torres, a iniciativa é conduzida pelo sargento Marcelo França.",
  "Ao longo do projeto, os estudantes aprendem noções de primeiros socorros, prevenção de acidentes, disciplina, respeito ao próximo e trabalho em equipe, aproximando-se da rotina da corporação.",
  "A Prefeitura de Torres destacou o trabalho integrado entre o poder público, as escolas e o Corpo de Bombeiros na formação dos jovens e reafirmou o apoio a parcerias voltadas à educação preventiva e à cidadania.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."],
 "Prefeitura de Torres (14/12/2026)",
 "https://torres.rs.gov.br/2026/12/14/educacao-e-cidadania-prefeito-e-vice-prestigiam-formatura-do-projeto-bombeiro-mirim-das-escolas-emf-santa-rita-e-emf-manoel-oliveira-carneiro/",
 "Imagem ilustrativa", "ilustrativa")

novos = [r1, r2]
assert not ({r["slug"] for r in novos} & {a["slug"] for a in artigos})
artigos = [alpha] + novos + artigos[1:]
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

for r in novos:
    dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
              "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{r['slug']}.mp3")
    home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
    html = gp.render_artigo(r, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
    (BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 18h")
