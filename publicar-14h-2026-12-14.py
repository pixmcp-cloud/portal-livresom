#!/usr/bin/env python3
"""Edição 14h 14/12/2026: (1) atualização tempo Defesa Civil 13:11 (item 192)
na matéria INMET de segunda, sem duplicar; (2) Turvo sindicância CIASS
(item 183, Portaria 519/2026 DOM/SC); (3) Passo de Torres Projeto Orla
(item 176, Decreto 1045/2026); (4) Passo skate Bellatorres (item 177,
Concorrência 100/2026, propostas até 17/12, R$ 65.053,36 PNCP)."""
import importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
assert len(artigos) == 234, len(artigos)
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

processar(BASE/"images/media-generation-raw-turvo-ciass-14h-0-5358d1bf-15df-4eba-b0b3-181a215168ec.webp",
          "turvo-sindicancia-ciass-acolhimento.webp")
processar(BASE/"images/media-generation-raw-orla-passo-14h-0-94803453-e61c-49e4-92a7-6840188da21b.webp",
          "passo-de-torres-projeto-orla-avenida-beira-mar.webp")
processar(BASE/"images/media-generation-raw-skate-bellatorres-14h-0-18edc9f9-3f12-4e1f-a4e7-24d94e5e3244.webp",
          "passo-de-torres-pista-skate-bellatorres-reforma.webp")

def rec(slug, titulo, sub, cidade, ckey, cat, catkey, img, corpo, fonte, furl, ordem, alt, ckeys):
    return {"slug": slug, "titulo": titulo, "subtitulo": sub,
     "cidade": cidade, "cidade_key": ckey, "categoria": cat, "categoria_key": catkey,
     "data": "2026-12-14", "hora": "14:00", "resumo": sub[:160],
     "imagem": img, "img_w": 1200, "img_h": 800,
     "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
     "corpo": corpo, "fonte_nome": fonte, "fonte_url": furl,
     "destaque": False, "secao": "grid", "ordem": ordem, "img_alt": alt,
     "cidades_keys": ckeys, "label": f"{cat} · {cidade} · 14/12, 14:00",
     "data_cat": "", "data_city": ""}

r1 = rec("turvo-sindicancia-ciass-instituicao-acolhimento-portaria-519",
 "Turvo instaura sindicância para apurar possível irregularidade em recursos da instituição de acolhimento do CIASS",
 "Portaria nº 519/2026 atende a ofício da Câmara de Vereadores; consórcio reúne Turvo, Ermo, Jacinto Machado, Timbé do Sul, Morro Grande e Meleiro",
 "Turvo", "turvo", "Política", "politica", "turvo-sindicancia-ciass-acolhimento.webp",
 ["A Prefeitura de Turvo determinou a instauração de uma sindicância administrativa para apurar uma possível irregularidade na destinação de recursos públicos no âmbito da instituição de acolhimento mantida pelo Consórcio Intermunicipal de Assistência Social e Saúde, o CIASS. A medida consta da Portaria nº 519/2026, de 7 de dezembro, publicada no Diário Oficial dos Municípios de Santa Catarina no dia 8.",
  "Segundo o ato, a apuração foi aberta a partir do item 2 do Ofício nº 99/2026, encaminhado pela Câmara Municipal de Vereadores de Turvo, que noticia a possível irregularidade. O município integra o CIASS juntamente com Ermo, Jacinto Machado, Timbé do Sul, Morro Grande e Meleiro, consórcio responsável por ações conjuntas de assistência social e saúde na região.",
  "A sindicância é uma apuração administrativa em curso e, até aqui, não há conclusão nem responsabilização de qualquer pessoa. O Portal LivreSom atualizará esta matéria assim que a prefeitura divulgar o resultado da apuração.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "Diário Oficial dos Municípios de Santa Catarina (Portaria nº 519/2026 da Prefeitura de Turvo, publicada em 08/12/2026)",
 "https://staticdom.consorciociga.gov.br/?r=pesquisa/entidade&id=281&data=2026-12-08",
 115, "Fachada de prédio público municipal com rampa de acessibilidade em rua tranquila de cidade do interior catarinense",
 ["turvo","ermo","jacinto-machado","timbe-do-sul","morro-grande","meleiro"])

r2 = rec("passo-de-torres-projeto-orla-avenida-beira-mar-desapropriacao-decreto-1045",
 "Passo de Torres declara de utilidade pública áreas do Projeto Orla da Avenida Beira Mar, para fins de desapropriação",
 "Decreto nº 1.045/2026, do prefeito Valmir Augusto Rodrigues, busca viabilizar a abertura e o melhoramento da via e dos espaços de circulação pública",
 "Passo de Torres", "passo-de-torres", "Cidades", "cidades", "passo-de-torres-projeto-orla-avenida-beira-mar.webp",
 ["As parcelas de imóveis necessárias à implantação do Projeto Orla da Avenida Beira Mar, em Passo de Torres, foram declaradas de utilidade pública, para fins de desapropriação. A medida consta do Decreto nº 1.045/2026, de 30 de novembro, assinado pelo prefeito Valmir Augusto Rodrigues e publicado no Diário Oficial dos Municípios de Santa Catarina no dia 1º de dezembro, onde segue vigente.",
  "De acordo com o decreto, a declaração busca viabilizar a implantação do projeto por meio da abertura e do melhoramento da Avenida Beira Mar e dos espaços de circulação pública na orla do município, um dos pontos mais movimentados de Passo de Torres na temporada de verão.",
  "A declaração de utilidade pública é a etapa que autoriza o município a conduzir os processos de desapropriação das áreas atingidas pelo traçado do projeto. O Portal LivreSom atualizará esta matéria assim que a prefeitura divulgar o cronograma das próximas etapas da obra.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."],
 "Diário Oficial dos Municípios de Santa Catarina (Decreto nº 1.045/2026 da Prefeitura de Passo de Torres, publicado em 01/12/2026)",
 "https://static.dom.sc.gov.br/?r=site/atoView&id=9010442",
 114, "Avenida beira-mar com calçadão, ciclovia, cones de obra e faixa de areia em dia nublado",
 ["passo-de-torres"])

r3 = rec("passo-de-torres-reforma-pista-skate-bellatorres-propostas-17-dezembro",
 "Passo de Torres licita reforma da Pista de Skate de Bellatorres, com quatro rampas novas; propostas vão até quinta-feira (17)",
 "Concorrência Eletrônica nº 100/2026 prevê adequação de seis rampas existentes, piso elevado e novo corrimão, com valor estimado de R$ 65.053,36",
 "Passo de Torres", "passo-de-torres", "Esporte", "esporte", "passo-de-torres-pista-skate-bellatorres-reforma.webp",
 ["A Pista de Skate de Bellatorres, na Avenida Beira Mar, nº 1.218, em Passo de Torres, vai passar por uma reforma completa. A Prefeitura abriu a Concorrência Eletrônica nº 100/2026 para contratar a empresa que executará a obra, com propostas das interessadas até esta quinta-feira, 17 de dezembro, e valor estimado de R$ 65.053,36, pelo critério de menor preço global.",
  "O projeto prevê a adequação do raio de seis rampas já existentes e o reposicionamento do corrimão, a construção de quatro rampas novas e de um piso elevado, além de serviços de serralheria, instalação de copings, acabamentos e tratamento e pintura dos pisos e dos obstáculos da pista, conforme os projetos, o memorial descritivo e a planilha orçamentária do edital.",
  "O aviso da licitação foi publicado no Diário Oficial dos Municípios de Santa Catarina no dia 3 de dezembro. A reforma prepara o espaço de Bellatorres para a temporada de verão, quando a pista recebe skatistas de Passo de Torres e de toda a região.",
  "Por Maikon Cristian — Portal LivreSom, com informações do Diário Oficial dos Municípios de Santa Catarina e do Portal Nacional de Contratações Públicas. Narração: repórter do Portal LivreSom."],
 "Diário Oficial dos Municípios de Santa Catarina (Concorrência Eletrônica nº 100/2026, aviso publicado em 03/12/2026) e Portal Nacional de Contratações Públicas",
 "https://staticdom.consorciociga.gov.br/?r=pesquisa/entidade&id=191&data=2026-12-03",
 113, "Pista de skate pública de concreto com rampas e corrimão metálico perto da praia, em dia nublado",
 ["passo-de-torres"])

# atualização tempo (item 192) sem duplicar
slugw = "inmet-aviso-laranja-tempestade-segunda-14-litoral-sul"
rw = next(a for a in artigos if a["slug"] == slugw)
bloco = ("Atualização — 14/12/2026 hr14:00: a Defesa Civil de Santa Catarina "
 "emitiu, às 13h11 desta segunda-feira (14), uma observação de temporais "
 "isolados com rajadas de vento, granizo, raios, alagamentos pontuais e "
 "risco de enxurradas para áreas do Planalto Sul, do Litoral Sul — região "
 "de Sombrio e Balneário Gaivota —, da Grande Florianópolis e do Alto Vale "
 "do Itajaí, válida pelas próximas 6 horas, até cerca das 19h11. A "
 "secretaria segue monitorando as condições meteorológicas e orienta "
 "acionar a Defesa Civil pelo 199 ou o Corpo de Bombeiros pelo 193 em caso "
 "de emergência.")
assert not any("hr14:00" in p for p in rw["corpo"])
rw["corpo"] = rw["corpo"][:-1] + [bloco, rw["corpo"][-1]]
rw["fonte_nome"] = ("INMET (aviso laranja de 14/12/2026) e Defesa Civil de Santa "
 "Catarina (Atenção Meteorológica nº 221/2026 e observação de 14/12/2026 às 13h11)")

novos = [r1, r2, r3]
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

vozes = {r1["slug"]: "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
         r2["slug"]: "avocado_v2:vdc_5723_pt_br_2324b424",
         r3["slug"]: "avocado_v2:vdc_13210_pt_br"}
for r in novos:
    dur = tts((r["titulo"] + ". " + " ".join(r["corpo"])).replace("Maikon", "Máikon"),
              vozes[r["slug"]], BASE / "audios" / f"{r['slug']}.mp3")
    home[r["slug"]] = {"seconds": round(dur, 2), "src": f"/audios/{r['slug']}.mp3"}
    html = gp.render_artigo(r, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{r['slug']}.mp3" in html
    (BASE / "noticias" / f"{r['slug']}.html").write_text(html, encoding="utf-8")

dur = tts((rw["titulo"] + ". " + " ".join(rw["corpo"])).replace("Maikon", "Máikon"),
          "avocado_v2:vdc_5723", BASE / "audios" / f"{slugw}-v3.mp3")
home[slugw] = {"seconds": round(dur, 2), "src": f"/audios/{slugw}-v3.mp3"}
html = gp.render_artigo(rw, artigos)
html = html.replace(f"/audios/{slugw}.mp3", f"/audios/{slugw}-v3.mp3").replace(f"/audios/{slugw}-v2.mp3", f"/audios/{slugw}-v3.mp3")
assert html.count('name="portal:audio"') == 1 and f"{slugw}-v3.mp3" in html
(BASE / "noticias" / f"{slugw}.html").write_text(html, encoding="utf-8")

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")
print("OK edicao 14h")
