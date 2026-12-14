#!/usr/bin/env python3
"""Edição 17h 14/12/2026: Núcleo de Mulheres CERSUL (item 199) + atualização
tempo semana Defesa Civil (item 197) + atualização Alalunga V transferência
dos 4 internados (item 198)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 241, len(artigos)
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

processar(BASE/"images/media-generation-media-generation-raw-cersul-mu-0-49e1f471-18c5-49ac-bbed-1740e03161d0.webp",
          "cersul-nucleo-mulheres-encerramento-2026.webp")

def rec(slug, titulo, subtitulo, cidade, ckey, cat, catkey, ordem, img, alt, corpo, fonte, url):
    return {"slug": slug, "titulo": titulo, "subtitulo": subtitulo,
     "cidade": cidade, "cidade_key": ckey, "categoria": cat, "categoria_key": catkey,
     "data": "2026-12-14", "hora": "17:00", "resumo": subtitulo[:160],
     "imagem": img, "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "corpo": corpo, "fonte_nome": fonte, "fonte_url": url,
     "destaque": False, "secao": "grid", "ordem": ordem, "img_alt": alt,
     "cidades_keys": [ckey],
     "label": f"{cat} · {cidade} · 14/12, 17:00", "data_cat": "", "data_city": ""}

r1 = rec("cersul-nucleo-mulheres-encerramento-2026-voluntarias-natal",
 "Núcleo de Mulheres da CERSUL encerra as atividades de 2026 e segue como voluntário na programação de Natal",
 "Confraternização na noite de 9 de dezembro teve dinâmica de amigo-elogio e homenagem às integrantes; grupo realizou o 1º Workshop Feminino ao longo do ano",
 "Morro Grande", "morro-grande", "Cidades", "cidades", 120,
 "cersul-nucleo-mulheres-encerramento-2026.webp",
 "Mulheres de idades variadas abraçadas e sorrindo em salão comunitário com decoração de Natal",
 ["O Núcleo de Mulheres da CERSUL realizou na noite de 9 de dezembro o encontro de encerramento das atividades de 2026, em clima de confraternização, integração e valorização dos vínculos construídos ao longo do ano. A noite contou com uma dinâmica de amigo-elogio, em que cada participante reconheceu qualidades das colegas, e terminou com uma homenagem da cooperativa a cada integrante.",
  "A coordenadora do Programa Mulheres Cooperativistas, Elisangela Manenti, destacou o espírito de união do grupo: mais do que participar de atividades, a proposta é construir relações e fortalecer amizades, para que cada mulher se sinta valorizada. O gerente da CERSUL, Alexandre Manenti, também participou do encontro e acompanhou a confraternização.",
  "Ao longo de 2026, o núcleo desenvolveu atividades de integração, aprendizado e fortalecimento do cooperativismo, além de iniciativas junto à comunidade. Um dos destaques foi a realização do 1º Workshop Feminino, que registrou expressiva participação e se consolidou como um espaço de troca de conhecimentos e aproximação entre as mulheres da região.",
  "Mesmo com o calendário regular encerrado, as integrantes seguem mobilizadas até o próximo fim de semana como voluntárias da programação CERSUL e a Energia do Natal, colaborando na organização e no atendimento às famílias nos municípios atendidos pela cooperativa.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Portal Litoral Sul. Narração: repórter do Portal LivreSom."],
 "Portal Litoral Sul (14/12/2026)",
 "https://portallitoralsul.com.br/noticia/59964/nucleo-de-mulheres-encerra-atividades-2026-com-fortalecimento-dos-lacos")

# --- atualização tempo: Nota Meteorológica da semana (item 197) ---
slug2 = "inmet-amarelo-tempestade-terca-15-dezembro-sombrio-gaivota"
rec2 = next(a for a in artigos if a["slug"] == slug2)
bloco2 = ("Atualização — 14/12/2026 hr17:00: na Nota Meteorológica elaborada nesta "
 "segunda-feira (14) pela meteorologista Nicolle Reis, a Defesa Civil de Santa "
 "Catarina prevê que os temporais seguem até a madrugada de terça-feira (15), pela "
 "formação de um ciclone extratropical no mar entre o Rio Grande do Sul e o Uruguai, "
 "e que ainda na terça o sistema se afasta e o tempo volta a ficar firme em boa parte "
 "do estado. Na quarta-feira (16), uma frente fria pelo litoral mantém o tempo "
 "instável no leste catarinense, principalmente na Grande Florianópolis, no Vale do "
 "Itajaí, no Planalto Norte e no Litoral Norte. Entre quinta-feira (17) e "
 "sexta-feira (18), uma massa de ar seco deixa o tempo estável, com apenas variação "
 "de nebulosidade e chance de chuva fraca no Litoral no amanhecer e no fim do dia; "
 "as máximas ficam entre 23 e 27 graus no Litoral na quinta e passam dos 32 graus no "
 "Litoral na sexta. Previsão válida de 14 a 18 de dezembro de 2026.")
assert bloco2 not in rec2["corpo"]
rec2["corpo"] = rec2["corpo"][:-1] + [bloco2, rec2["corpo"][-1]]
rec2["fonte_nome"] = ("INMET (aviso de 15/12/2026, via RadarAlerta), Defesa Civil de "
 "Santa Catarina (Atenção Meteorológica nº 221/2026 e Nota Meteorológica de "
 "14/12/2026, meteorologista Nicolle Reis) e Epagri/Ciram (previsão para "
 "terça-feira, 15/12/2026, via Notícias SC)")

# --- atualização Alalunga V: transferência dos 4 internados (item 198) ---
slug3 = "alalunga-v-sobreviventes-relatam-jangada-improvisada-buscas-15"
rec3 = next(a for a in artigos if a["slug"] == slug3)
bloco3 = ("Atualização — 14/12/2026 hr17:00: os quatro pescadores sobreviventes do "
 "Alalunga V que seguem internados em Tramandaí, no Rio Grande do Sul, serão "
 "transferidos para o Hospital e Maternidade Marieta Konder Bornhausen, em Itajaí, "
 "segundo informou nesta segunda-feira (14) a Secretaria de Estado da Saúde de Santa "
 "Catarina. As vagas já foram disponibilizadas pelo hospital catarinense e os "
 "deslocamentos serão feitos conforme as condições clínicas de cada paciente e a "
 "segurança do transporte, ainda sem data definida. Os quatro apresentam melhora, "
 "incluindo um que está na Unidade de Terapia Intensiva, e nenhum corre risco de "
 "morte, segundo o último boletim médico. O balanço segue o mesmo: 25 tripulantes a "
 "bordo, 10 resgatados com vida, 1 morto, 5 já de volta a Santa Catarina, 4 "
 "hospitalizados e 15 desaparecidos, com as buscas ininterruptas de cerca de 70 "
 "militares no quarto dia de operação. Além do bote e da roupa de pesca recolhidos "
 "no domingo pelo Navio Rebocador de Alto-Mar Tritão, também foram encontrados um "
 "colete salva-vidas, uma caixa de madeira, um tapete e destroços de madeira.")
assert bloco3 not in rec3["corpo"]
rec3["corpo"] = rec3["corpo"][:-1] + [bloco3, rec3["corpo"][-1]]
rec3["fonte_nome"] = rec3.get("fonte_nome","") + "; atualização: Secretaria de Estado da Saúde de SC, via Jornal de Canoas (14/12/2026)"

novos = [r1]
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

dur = tts((r1["titulo"] + ". " + " ".join(r1["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723_pt_br_2324b424", BASE / "audios" / f"{r1['slug']}.mp3")
home[r1["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r1['slug']}.mp3"}
html = gp.render_artigo(r1, artigos)
assert html.count('name="portal:audio"') == 1 and f"{r1['slug']}.mp3" in html
(BASE / "noticias" / f"{r1['slug']}.html").write_text(html, encoding="utf-8")

for recx, slugx, voz in [(rec2, slug2, "avocado_v2:vdc_5723"),
                         (rec3, slug3, "avocado_v2:vdc_5723_pt_br_2324b424")]:
    dur = tts((recx["titulo"] + ". " + " ".join(recx["corpo"])).replace("Maikon", "Máikon"),
              voz, BASE / "audios" / f"{slugx}-v4.mp3")
    home[slugx] = {"seconds": round(dur, 2), "src": f"/audios/{slugx}-v4.mp3"}
    html = gp.render_artigo(recx, artigos)
    # render aponta para o mp3 base; trocar pela versão nova (cache)
    html = html.replace(f"/audios/{slugx}.mp3", f"/audios/{slugx}-v4.mp3")
    assert html.count('name="portal:audio"') == 1 and f"{slugx}-v4.mp3" in html
    (BASE / "noticias" / f"{slugx}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 17h")
